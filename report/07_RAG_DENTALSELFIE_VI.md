# DentalSelfie | Báo cáo kỹ thuật hệ thống hỏi đáp RAG

**Phạm vi:** phiên bản Android có tab Evidence và trình đọc PDF. Báo cáo mô tả mã hiện hành, gồm cả những giới hạn cần trình bày khi bảo vệ đồ án.

> **Kết luận chính.** DentalSelfie dùng RAG dựa trên đối sánh cụm từ có trọng số và lọc theo chủ đề. Điện thoại chọn tối đa 6 đoạn kiến thức từ 33 đoạn, sau đó gửi nội dung đã chọn cùng ngữ cảnh ca chụp cho Gemini. Ứng dụng kiểm tra mã nguồn được mô hình trả về và chèn tối đa 3 đoạn có trích dẫn. Có thể kiểm tra câu nào lấy từ kho và vì sao tài liệu được truy xuất. Cơ chế này chưa xác minh tính đúng đắn lâm sàng của toàn bộ câu trả lời.

## 1. Ba câu hỏi cần phân biệt khi xem demo

| Câu hỏi | Thành phần xử lý | Dữ liệu dùng để trả lời |
|---|---|---|
| “Vùng nào trên ảnh được đánh dấu?” | Bộ phát hiện trên máy và hàm định vị | Nhãn, khung, điểm detector, số vùng và mô tả ảnh lần đầu |
| “Vì sao nha sĩ cần kiểm tra thêm?” | Bộ truy xuất và mô hình ngôn ngữ | Câu hỏi, ngữ cảnh, đoạn kiến thức từ tài liệu |
| “Ý này lấy ở đâu?” | Bộ kiểm tra trích dẫn và trình đọc | Mã đoạn, câu song ngữ, tên tài liệu, năm, URL và trang PDF tóm tắt |

**Ví dụ.** Nếu màn hình bác sĩ hiện Area 2, confidence 68% và Evidence hiện nguồn số 1 đạt 4 điểm, đó là ba đại lượng riêng biệt. Area 2 là khung thứ hai trên ảnh. 68% là điểm mô hình phát hiện cho khung đó. 4 điểm là mức khớp truy vấn theo quy tắc tìm kiếm. Không nhân hay cộng các giá trị này để suy ra xác suất mắc bệnh.

## 2. Kiến trúc và nơi thực thi

RAG viết tắt của *Retrieval-Augmented Generation*, tức sinh câu trả lời có bổ sung thông tin truy xuất. Trong dự án, phần truy xuất chạy bằng TypeScript trong WebView. Phần sinh văn bản chạy qua API. Không có bước huấn luyện lại LLM trên 14 tài liệu.

```mermaid
flowchart TD
  A["Ảnh đã chụp"] --> B["Detector ONNX trên Android"]
  B --> C["Danh sách vùng, nhãn và điểm"]
  Q["Câu hỏi mới"] --> R["Chuẩn hóa và chọn chủ đề"]
  C --> R
  H["Bộ nhớ của ca và vai trò"] --> R
  K["33 đoạn trong APK"] --> S["Chấm điểm từng đoạn"]
  R --> S
  S --> T["Chọn tối đa 6 đoạn"]
  T --> E["Lưu dấu vết truy xuất"]
  T --> P["Gói câu hỏi và bằng chứng"]
  C --> P
  H --> P
  A -. "Lượt đầu của phiên" .-> P
  P --> G["Gemini API qua HTTPS"]
  G --> V["Kiểm tra JSON và mã đoạn"]
  K --> V
  V --> U["Chat và trích dẫn"]
  E --> D["Tab Evidence"]
  V --> D
  U --> F["PDF song ngữ cục bộ"]
  D --> F
  V --> H
```

| Thành phần | Vị trí | Có cần mạng? |
|---|---|---|
| Phát hiện trên ảnh, chuẩn hóa, chấm điểm và gom nguồn | Android và WebView | Không |
| Sinh câu trả lời mới, phân tích ảnh lần đầu | API `gemini-3.5-flash-lite` | Có |
| Xem lại các lượt đã lưu và PDF tóm tắt | Bộ nhớ thiết bị và APK | Không |
| Mở URL của nhà xuất bản, PubMed hoặc bản toàn văn | Trình duyệt ngoài | Có |

Bản xem thử trên web khi không có cầu nối Android dùng câu trả lời theo quy tắc và có thể đính kèm đoạn đầu tiên. Trên Android, khi chưa cấu hình khóa API, ứng dụng mở cài đặt. Không dùng ảnh chụp bản web để chứng minh Gemini đã trả lời.

## 3. Chuẩn bị dữ liệu và lập kho kiến thức

### 3.1. Đơn vị lưu trữ

Dữ liệu gốc của bộ truy xuất nằm trong [dental-library.ts](../web-demo/src/dental-library.ts). Tài liệu chuyên môn và trang giáo dục sức khỏe được chọn, đọc và biên soạn thành các ý ngắn song ngữ. Mỗi ý thường giải thích một khía cạnh như nguyên nhân, dấu hiệu, cách đánh giá hoặc lựa chọn xử trí. Đây là phân đoạn theo nội dung do người xây dựng kho quyết định. Không có bộ cắt PDF tự động theo số token, OCR, embedding, FAISS, BM25 hay reranker học máy trong phiên bản này.

| Cấu trúc | Trường | Vai trò |
|---|---|---|
| `sources` | Khóa nguồn, `title`, `year`, `url` | Danh mục thư mục cố định. Năm là năm công bố hoặc năm cập nhật trang |
| `vocabulary` | Mã chủ đề và các cụm cách nhau bằng ký tự `\|` | Nhận biết nhãn được hỏi bằng tiếng Anh hoặc Việt |
| `library` | `id`, `topics`, `source`, `tags`, `en`, `vi` | Nội dung truy xuất, từ khóa ý định và liên kết đến nguồn |
| PDF | Một tệp cho một nguồn, một trang cho một đoạn | Bản đọc được tạo từ chính thẻ kiến thức |

Ví dụ rút gọn từ một thẻ. Các trường văn bản dài được lược đi ở đây.

```json
{
  "id": "decay_fill",
  "topics": ["caries"],
  "source": "delphi",
  "tags": "fill|filling|treat|serious|depth|tram|han|tri|nang|muc do|can thiep"
}
```

Từ “sâu răng” giúp chọn chủ đề `caries`. Từ “trám” giúp chọn đúng ý trong chủ đề. Hai danh sách từ khóa phục vụ hai công việc khác nhau. Hàm tìm kiếm không quét câu văn toàn bài hoặc nội dung trường `en` và `vi` để tính điểm.

### 3.2. Thống kê và cách đếm

| Chủ đề | Mã nguồn | Số nguồn | Số đoạn |
|---|---|---:|---:|
| Sâu răng | decay, ada, delphi | 3 | 7 |
| Cao răng | mineral, tartar, polish | 3 | 5 |
| Nướu | gum, probe | 2 | 7 |
| Chen chúc | crowded, braces | 2 | 7 |
| Khe thưa | middle, frenum, gap, braces | 4 | 9 |
| Dấu hiệu khẩn cấp | abscess | 1 | 1 |
| **Sau khi loại trùng** | | **14** | **33** |

Nguồn `braces` có ba đoạn dùng chung cho hai chủ đề chỉnh nha. Vì vậy 15 lượt gán nguồn tương ứng 14 nguồn riêng biệt, 36 lượt gán đoạn tương ứng 33 đoạn. Hai ngôn ngữ là hai trường của cùng một đoạn. Kho có 8 bản ghi dẫn tới PubMed và 6 trang thông tin sức khỏe. Không gọi toàn bộ 14 nguồn là 14 bài báo khoa học.

### 3.3. Đóng gói

```mermaid
flowchart LR
  A["Nguồn chuyên môn"] --> B["Biên soạn và gán mã đoạn"]
  B --> C["dental-library.ts"]
  C --> D["Vite đóng gói JavaScript"]
  C --> E["Node đọc dữ liệu và Python ReportLab tạo PDF"]
  E --> F["public/readings"]
  D --> G["Gradle bundleClinic"]
  F --> G
  G --> H["APK chứa thư viện và trình đọc"]
```

[build_readings.py](../web-demo/scripts/build_readings.py) tạo PDF theo thứ tự các thẻ cùng nguồn. [Gradle](../clinic-system/android-app/app/build.gradle) đóng gói tài nguyên web. Phần PDF trong APK nằm tại `assets/clinic/readings/<source>.pdf`. Khi cập nhật kho phải chạy lại script trước khi build. Gradle không tự biên soạn lại PDF từ TypeScript.

**Lý do chọn cách này.** Với 33 đoạn, có thể duyệt toàn bộ trên máy và giải thích mỗi điểm tới từng cụm từ. Chi phí bảo trì là phải bổ sung từ đồng nghĩa và rà lại thẻ thủ công. Chưa có thực nghiệm đối đầu để kết luận hiệu quả cao hơn truy xuất ngữ nghĩa.

## 4. Thuật toán truy xuất từng bước

Mã đối chiếu chính là [chat-evidence.ts](../web-demo/src/chat-evidence.ts), các hàm `fold`, `matched`, `namedTopics`, `retrieve` và `rankDocuments`.

### Bước 1. Chuẩn hóa

Với câu **“Sâu răng có cần trám?”**, hệ thống thực hiện lần lượt như sau.

| Thao tác | Kết quả hoặc mục đích |
|---|---|
| Chuyển chữ thường | sâu răng có cần trám? |
| Unicode NFD và bỏ dấu kết hợp U+0300 đến U+036F | sau rang co can tram? |
| Đổi đ thành d, thay chuỗi ngoài a–z và 0–9 bằng khoảng trắng | sau rang co can tram |
| Bỏ khoảng trắng dư hai đầu rồi thêm một khoảng trắng ở mỗi đầu | Cho phép tìm toàn cụm có ranh giới từ |

Ví dụ `tram` khớp từ “trám”, nhưng không khớp một phần từ “trampoline”. Mỗi mục trong danh sách từ khóa được kiểm tra bằng `includes`. Lặp “trám” ba lần vẫn khớp một mục `tram` một lần. Các cụm khác nhau có thể chồng lấn.

### Bước 2. Chọn chủ đề theo thứ tự ưu tiên

Hệ thống lấy điều kiện phù hợp đầu tiên trong bảng, không cộng dồn mọi tín hiệu.

| Ưu tiên | Điều kiện | Chủ đề được dùng |
|---:|---|---|
| 1 | Câu hỏi gọi tên một hoặc nhiều nhãn | Các nhãn nhận ra từ câu hỏi |
| 2 | Có số vùng hợp lệ như “vùng 2”, “Area 2”, “box 2” hoặc “khung 2” | Chủ đề từ mã detector của vùng đó |
| 3 | Câu chứa “which teeth were marked” hoặc “what was marked” và có detector | Toàn bộ chủ đề detector trên ảnh |
| 4 | Còn chủ đề hợp lệ từ lượt trước | Dùng lại chủ đề trước |
| 5 | Phần mô tả vùng đang chọn nhận ra được chủ đề | Dùng chủ đề của phần mô tả |
| 6 | Các trường hợp còn lại | Nhãn detector hiện có, có thể rỗng |

Có quy tắc riêng cho “sâu” có dấu, tránh một số trường hợp “túi sâu” và “độ sâu”, cùng quy tắc cho “lợi”. Quy tắc này không bao phủ mọi cách diễn đạt. Khi đổi khung nhưng chỉ hỏi “còn chỗ này?”, chủ đề cũ có thể được ưu tiên trước mô tả vùng mới. Gọi rõ số vùng sẽ giúp kiểm tra đúng nhánh xử lý.

### Bước 3. Tính điểm từng đoạn

Gọi $M_i$ là danh sách các cụm trong `tags` của đoạn $i$ xuất hiện trong câu đã chuẩn hóa. Gọi $L(t)$ là số từ trong cụm $t$, phân tách bằng khoảng trắng.

$$
W_i = \sum_{t \in M_i} L(t)
$$

$$
S_i =
\begin{cases}
100 & \text{urgent matched} \\
-1 & \text{urgent unmatched} \\
1 + 3W_i & \text{active topic} \\
-1 & \text{otherwise}
\end{cases}
$$

- **1 điểm nền** cho đoạn đúng chủ đề, kể cả khi không khớp ý định.
- **3 điểm cho mỗi từ trong cụm đã khớp**. Một cụm hai từ đóng góp 6 điểm. Không tính tần suất lặp của cùng từ khóa trong câu.
- **100 điểm ưu tiên** cho thẻ `urgent` nếu có cụm cảnh báo. Điểm này được ấn định thủ công.
- **−1 điểm** để loại bỏ. Chỉ những đoạn có điểm dương đi tiếp.

Các hằng số 1, 3, 100 là quy tắc thiết kế, chưa được học từ dữ liệu hay hiệu chuẩn trên tập câu hỏi chuyên gia. Trong nhóm đoạn thường, cùng cộng 1 và nhân 3 giữ nguyên thứ tự theo $W_i$. Các hằng số làm thay đổi tỷ lệ trên thanh hiển thị, không tự tăng khả năng nhận biết đồng nghĩa.

### Bước 4. Xếp hạng và chọn tối đa 6 đoạn

1. Duyệt tất cả thẻ, loại điểm không dương, sắp giảm dần theo $S_i$. Khi bằng điểm, giữ thứ tự ban đầu trong mảng.
2. Đưa các mục đạt 100 điểm vào tập chọn. Với kho hiện tại đây là thẻ khẩn cấp khi có tín hiệu.
3. Với mỗi chủ đề đang hoạt động, giữ đoạn đứng đầu của chủ đề đó. Dùng `Set` để một đoạn chung không chiếm hai chỗ.
4. Bổ sung theo thứ tự điểm tới khi đủ sáu hoặc hết ứng viên. Lọc lại theo danh sách đã xếp để giữ thứ tự.
5. Tạo `evidence` gồm các cặp `id` và `fact` tiếng Anh. Điểm và thời gian được giữ riêng trong `trace`.

Đây là lựa chọn có ưu tiên độ phủ chủ đề. Một câu hỏi nhiều nhãn có thể giữ một đoạn điểm thấp để tránh bỏ sót cả chủ đề. Trường hợp không khớp nhãn, không có ngữ cảnh và không có tín hiệu khẩn cấp thì danh sách rỗng.

### Bước 5. Từ điểm đoạn sang điểm tài liệu

Các đoạn đã giữ được gom theo URL. Với tài liệu $d$ và tập đoạn đã chọn $K$ trong lượt hỏi, ứng dụng dùng

$$
S(d)=\max_{i\in K,\ source(i)=d} S_i
$$

$$
B(d)=100\times\frac{S(d)}{\max_j S(j)}
$$

$B(d)$ là phần trăm chiều dài thanh. Giao diện đặt giá trị thực của thẻ HTML `progress` bằng $S(d)$ và mức tối đa bằng điểm nguồn đứng đầu. Lấy giá trị lớn nhất giúp nguồn có nhiều đoạn không tự thắng chỉ vì được chia nhỏ hơn. Nếu tất cả nguồn đều đạt 1 điểm, mọi thanh đều đầy. Khi không có nguồn thì không tạo thanh.

**Hạng và số trích dẫn độc lập.** Hạng #1 là tài liệu truy xuất điểm cao nhất. Ký hiệu [1] là nguồn hợp lệ xuất hiện đầu tiên trong phần được dẫn của câu trả lời. Hai thứ tự có thể khác nhau.

## 5. Tính tay và đối chiếu với mã chạy thật

Các ví dụ sau chạy trực tiếp bằng Node trên hàm `retrieve`, không kèm ảnh, lịch sử hoặc vùng chọn. Đây là kết quả truy xuất cục bộ. Không suy ra Gemini sẽ chọn trích dẫn nào khi chưa gọi API.

### 5.1. “Sâu răng có cần trám?”

Chủ đề là `caries`. Có 7 đoạn đủ điều kiện trong 33 đoạn.

| Thứ tự | Mã đoạn | Cụm khớp | Phép tính | Nguồn | Kết quả |
|---:|---|---|---|---|---|
| 1 | decay_fill | tram | 1 + 3 × 1 = 4 | delphi | Giữ |
| 2 | decay_acid | — | 1 + 3 × 0 = 1 | decay | Giữ |
| 3 | decay_sign | — | 1 | decay | Giữ |
| 4 | decay_check | — | 1 | decay | Giữ |
| 5 | decay_prevent | — | 1 | decay | Giữ |
| 6 | decay_options | — | 1 | ada | Giữ |
| 7 | decay_activity | — | 1 | delphi | Hết chỗ |

| Nguồn ở tab Evidence | Điểm các đoạn được giữ | Điểm nguồn | Chiều dài thanh |
|---|---|---:|---:|
| delphi | 4 | 4 | 100% |
| decay | 1, 1, 1, 1 | 1 | 25% |
| ada | 1 | 1 | 25% |

Kết quả hiển thị là **33 Scanned → 7 Eligible → 6 Retrieved → 3 Sources**. Dù có bốn đoạn từ NIDCR, nguồn này vẫn chỉ có 1 điểm vì hệ thống lấy giá trị lớn nhất. Nếu LLM chọn `decay_check` đầu tiên, nguồn `decay` sẽ có ký hiệu [1] dù đứng thứ hai.

### 5.2. “Lấy cao răng bao lâu một lần?”

| Đoạn | Khớp | Điểm |
|---|---|---:|
| tartar_interval | bao lau | 1 + 3 × 2 = 7 |
| tartar_remove | lay | 1 + 3 × 1 = 4 |
| tartar_origin, tartar_prevent, tartar_depth | Chỉ đúng chủ đề | 1 mỗi đoạn |

Giữ toàn bộ 5 đoạn. Nguồn `polish` đạt 7, `tartar` đạt 4, `mineral` đạt 1. Các thanh tương ứng 100%, 57,14% và 14,29%. Ví dụ cho thấy cụm hai từ về tần suất được ưu tiên hơn từ đơn mô tả hành động.

### 5.3. “Răng thưa có cần cắt thắng môi?”

| Đoạn | Khớp | Điểm |
|---|---|---:|
| gap_timing | cat thang, cat thang moi | 1 + 3 × (2 + 3) = 16 |
| gap_frenum | thang moi | 7 |
| gap_change | moi | 4 |
| ortho_reason, ortho_exam, ortho_retain | Chỉ đúng chủ đề | 1 mỗi đoạn |

Hai đoạn đầu cùng thuộc `frenum` nên điểm nguồn là 16, không cộng thành 23. Có hai hạn chế quan sát được. Cụm ngắn nằm trong cụm dài vẫn được tính hai lần. Ngoài ra “môi” và “mới” cùng thành `moi`, khiến đoạn về khe thưa mới xuất hiện nhận 4 điểm dù người dùng hỏi về thắng môi. Đây là ví dụ thực tế để giải thích giới hạn của bỏ dấu.

### 5.4. Hai tình huống biên

| Câu thử | Kết quả chạy |
|---|---|
| “Tôi bị sâu răng và khó thở” | 8 ứng viên, giữ 6. Thẻ urgent khớp `kho tho` và đứng đầu với 100 điểm |
| “Xin chào” khi không có ảnh, lịch sử hoặc vùng chọn | 33 đoạn được xét, không có ứng viên, không có nguồn |

Ưu tiên khẩn cấp chỉ đưa thẻ vào ngữ cảnh. Nó không bảo đảm mô hình diễn giải đúng phủ định, chẳng hạn “tôi không khó thở”, và không phải cơ chế phân loại cấp cứu đã được kiểm định.

## 6. Ghép thông tin ảnh và sinh câu trả lời

### 6.1. Trả lời câu hỏi nối tiếp “Sâu ở răng nào?”

[photo-chat.tsx](../web-demo/src/photo-chat.tsx) chuyển từng khung sang cấu trúc chuẩn. Số vùng bằng chỉ số mảng cộng 1. Khung có tọa độ chuẩn hóa `[x, y, w, h]` theo ảnh hiển thị, gốc ở trên trái.

$$
c_x=x+w/2,\qquad c_y=y+h/2
$$

Mỗi trục chia ba khoảng theo mốc 1/3 và 2/3. Trục ngang cho trái, giữa, phải. Trục dọc cho trên, giữa, dưới. Ví dụ minh họa với khung `[0.72, 0.34, 0.12, 0.16]` cho tâm `(0.78, 0.42)`, tức giữa bên phải ảnh.

1. Lượt đầu có ảnh, mô hình được yêu cầu ghi lại quan sát chung và từng vùng, ưu tiên vùng sâu răng. Các trường gồm `area`, `arch`, `toothGroup`, `observation`.
2. Khi người dùng hỏi “răng nào”, hàm tìm vùng lọc detector theo chủ đề đang hỏi. Nếu chỉ rõ số vùng, hàm kiểm tra số vùng có tồn tại và có phù hợp nhãn được nêu hay không.
3. Lượt sau gửi lại kết quả detector, vùng phù hợp và bộ nhớ. App dùng khung đã lưu để vẽ ảnh nhỏ dưới câu trả lời. Mô hình không được xem lại ảnh gốc trên lượt này.
4. Nếu không đủ thông tin về cung hàm hay nhóm răng, dữ liệu dự phòng là `unknown`. Số Area chỉ là số khung, không phải định danh răng FDI. Trái phải theo ảnh có thể bị đảo gương.

Phần truy xuất tài liệu giải thích kiến thức chung. Vị trí cụ thể đến từ khung và bộ nhớ ảnh. Không dùng bài báo để chứng minh người trong ảnh có bệnh.

### 6.2. Dữ liệu thực sự gửi qua mạng

[chat-sheet.tsx](../web-demo/src/chat-sheet.tsx) dựng JSON. [GeminiChat.kt](../clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/GeminiChat.kt) ghép lệnh hệ thống và gọi HTTPS với khóa trong header. Ví dụ dưới đây minh họa cấu trúc rút gọn, chỉ hiển thị một đoạn thay cho sáu đoạn của ví dụ 5.1.

```json
{
  "focus": "Area 2 selected",
  "detectorResults": [
    {"area":2,"model":"caries","label":"Possible caries","score":0.71,
     "normalizedXYWH":[0.72,0.34,0.12,0.16],"photoPosition":"middle right"}
  ],
  "context": null,
  "locationAreas": [],
  "evidence": [
    {"id":"decay_fill","fact":"Treatment decisions depend on lesion activity, whether a cavity has formed and whether the surface can be cleaned."}
  ],
  "history": [],
  "question": "Sâu răng có cần trám?"
}
```

| Tham số | Giá trị hiện hành |
|---|---|
| LLM và phương thức | `gemini-3.5-flash-lite:generateContent`, JSON theo schema |
| Câu hỏi và lịch sử | Tối đa 500 ký tự nhập, 10 cặp hỏi đáp gần nhất và tóm tắt tích lũy |
| Ảnh lượt đầu | Canvas giảm cạnh dài tối đa 1.280 px, JPEG chất lượng 0,88, gửi Base64 trong phần `inlineData` riêng |
| Giới hạn cầu nối | JSON tối đa 120.000 ký tự, Base64 tối đa 4.000.000 ký tự. Đây là giới hạn độ dài chuỗi |
| Giới hạn đầu ra | 6.144 token cho phản hồi có cấu trúc. Phần lời dẫn được cắt còn tối đa 2.000 ký tự khi lưu |
| Thời gian | Kết nối 10 giây, đọc 30 giây, giao diện chờ tối đa 55 giây |

Ảnh được gửi khi có ảnh và chưa có bộ nhớ thành công. Nếu lượt đầu lỗi, bấm thử lại có thể gửi ảnh lần nữa. Xóa chat, mở bằng vai trò khác hoặc mất dữ liệu phiên cũng có thể tạo lượt đầu mới. Đóng gói tài liệu cục bộ không đồng nghĩa chat hoàn toàn ngoại tuyến.

### 6.3. Kiểm tra trích dẫn

[Lệnh hệ thống](../clinic-system/android-app/app/src/main/assets/dental-chat.txt) hướng dẫn mô hình tạo `answer`, `language`, `evidenceIds`, `context`. Mô hình được yêu cầu trả lời theo ngôn ngữ người dùng và không tự viết số tài liệu vào lời dẫn.

```mermaid
flowchart TD
  J["JSON từ API"] --> A["Kiểm tra answer và context"]
  A --> B["Loại số trích dẫn dạng ngoặc vuông khỏi lời dẫn"]
  B --> C{"ID có trong kho và tập đã gửi?"}
  C -->|Không| D["Bỏ ID"]
  C -->|Có| E["Loại trùng và giữ tối đa 3 ID"]
  E --> F["Lấy nguyên câu en hoặc vi trong kho"]
  F --> G["Đối chiếu ID và văn bản khi hiển thị"]
  G --> H["Đánh số theo URL và thứ tự xuất hiện"]
```

Ví dụ giả lập khi hỏi về sâu răng, mô hình trả `["invented","gum_probe","decay_check","decay_check"]`. Mã đầu không tồn tại. Mã thứ hai có trong kho nhưng không thuộc tập đã gửi. Mã cuối lặp. Kết quả chỉ còn một lần `decay_check`.

- Mỗi câu gạch chân lấy nguyên nội dung **bản tóm tắt đã biên soạn**. Đó không phải trích dẫn nguyên văn bài báo.
- Nếu `language = vi` thì dùng tiếng Việt. Các trường hợp khác dùng đoạn tiếng Anh. Phần lời dẫn có thể dùng ngôn ngữ khác.
- Nhiều đoạn cùng URL dùng chung một số trong một câu trả lời. Lượt mới đánh số lại.
- Có thể có tài liệu đã truy xuất nhưng không được trích. Nếu không có ID hợp lệ, giao diện không gắn huy hiệu cho lời dẫn.
- Việc kiểm tra xác nhận được nguồn và nội dung đã chèn. Nó không kiểm tra suy luận của LLM, mức phù hợp của lời dẫn hay độ chính xác của bản dịch.

## 7. Lưu trữ và bộ nhớ hội thoại

```mermaid
flowchart LR
  subgraph APK["Tài nguyên phiên bản ứng dụng"]
    A["JavaScript chứa thẻ và từ khóa"]
    B["14 PDF tóm tắt"]
    C["Lệnh hệ thống"]
  end
  subgraph DEVICE["Bộ nhớ riêng của Android"]
    D["cases/UUID.jpg"]
    E["dentalselfie_history"]
    F["scan_chats_v1"]
    G["chat_credentials"]
    K["Android Keystore"]
    K --> F
    K --> G
  end
  E -->|UUID| D
  E -->|Vai trò và UUID| F
  A --> R["WebView"]
  B --> R
  F -->|Giải mã khi mở chat| R
  R -->|Phiên sau mỗi lượt thành công| F
```

| Dữ liệu | Cách lưu | Vòng đời |
|---|---|---|
| Ảnh và kết quả detector | JPEG trong `filesDir/cases/<UUID>.jpg`. SharedPreferences `dentalselfie_history` giữ danh sách ca, mã mô hình, điểm và tọa độ góc chuẩn hóa | Tối đa 20 ảnh gần nhất. Thêm ảnh thứ 21 đẩy ảnh cũ nhất ra |
| Chat của ảnh thật | SharedPreferences `scan_chats_v1`, khóa `patient:<UUID>` hoặc `dentist:<UUID>` | Lưu sau khi xử lý phản hồi thành công. Xóa ảnh hoặc loại ảnh cũ sẽ xóa chat cả hai vai trò |
| Khóa truy cập API | SharedPreferences `chat_credentials` chứa bản mã. Khóa AES nằm trong Android Keystore | Độc lập với chat, các vai trò dùng chung cấu hình API |
| Ca mẫu web | Trạng thái React của thành phần chat | Không có cơ chế khôi phục theo UUID như ảnh thật |
| Ghi chú và yêu cầu phòng khám | WebView localStorage, ví dụ `dentalselfie.dentist-notes.v1` và `dentalselfie.local.cases.v1` | Tách khỏi phiên RAG. Không tự động đưa vào ngữ cảnh LLM |

### 7.1. Cấu trúc một phiên

| Trường | Nội dung và giới hạn |
|---|---|
| `memory.imageAnalysis` | Quan sát ảnh lần đầu, tối đa 1.800 ký tự |
| `memory.modelAnalysis` | Tóm tắt detector lần đầu, tối đa 1.800 ký tự |
| `memory.regions` | Bản ghi theo từng Area, mô tả tối đa 180 ký tự mỗi vùng. Thiếu dữ liệu thì dùng giá trị dự phòng |
| `memory.conversation` | Tóm tắt tích lũy được cập nhật mỗi lượt. Prompt yêu cầu dưới 180 từ, mã cắt tối đa 2.400 ký tự |
| `memory.requestedLanguage` | Ngôn ngữ ưu tiên, tối đa 60 ký tự |
| `topics` | Các chủ đề của lần truy xuất gần nhất |
| `turns` | Giữ 40 lượt cuối. Mỗi lượt có câu hỏi, các phần trả lời, danh sách vùng và dấu vết truy xuất |
| `turns[].trace` | `elapsedMs`, `scanned`, `eligible` và `hits[]` chứa mã đoạn, điểm, cụm khớp |

**40 lượt lưu khác 10 lượt gửi.** Sau 45 lượt thành công, máy còn lượt 6–45. Để hỏi lượt 46, ứng dụng gửi lịch sử 36–45 cùng tóm tắt và bộ nhớ ảnh. Chi tiết cũ có thể bị mất nếu bản tóm tắt bỏ sót. Thông tin ảnh lần đầu được giữ cố định nên lỗi nhận dạng ban đầu có thể kéo dài.

### 7.2. Mã hóa và xóa dữ liệu

[LocalHistoryStore.kt](../clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/LocalHistoryStore.kt) kiểm tra vai trò, UUID và sự tồn tại của ảnh. Cầu nối từ chối JSON phiên dài quá 240.000 ký tự. Khóa mã hóa hội thoại dùng alias `DentalSelfie.ScanChat.v1`, tách khỏi khóa mã hóa API.

1. Tuần tự hóa phiên thành JSON, mã hóa UTF-8.
2. Mã hóa bằng AES-GCM với IV mới. Dùng chuỗi vai trò và UUID làm dữ liệu xác thực bổ sung (AAD).
3. Ghép IV với kết quả mã hóa gồm bản mã và thẻ xác thực, mã hóa Base64 để lưu chuỗi.
4. Khi đọc, tách IV 12 byte, kiểm tra thẻ 128 bit với đúng AAD rồi mới giải mã. Base64 chỉ dùng biểu diễn dữ liệu.
5. Nút thùng rác của chat xóa phiên hiện tại, giữ ảnh. Nếu lưu thất bại, giao diện báo lỗi và phiên có thể chỉ còn trong bộ nhớ tạm.

Không suy rộng AES-GCM của chat sang ảnh JPEG, chỉ mục detector hay ghi chú localStorage. Chế độ đổi vai trong demo không xác thực danh tính. Dấu vết lưu cục bộ hỗ trợ giải thích kết quả nhưng chưa có phiên bản kho và hàm băm nội dung từng lượt để kiểm toán độc lập sau khi cập nhật ứng dụng.

## 8. Đọc tab Evidence và đối chiếu PDF

| Xếp hạng theo câu hỏi | Trang tóm tắt tương ứng |
|---|---|
| ![Điểm truy xuất trên bản web thử nghiệm](rag/ranking.png) | ![Trang song ngữ trong trình đọc PDF](rag/reader.png) |

*Ảnh giao diện bản web với câu hỏi “Do cavities always need a filling?”. Thời gian trên ảnh là một lần chạy, không đại diện cho hiệu năng điện thoại.*

| Chỉ số | Cách hiểu |
|---|---|
| Scanned | Tổng số đoạn được duyệt |
| Eligible | Số đoạn còn lại sau lọc điểm dương |
| Retrieved | Số đoạn được chọn sau bước bảo đảm độ phủ |
| Sources | Số URL riêng biệt của các đoạn được chọn |
| Cited | Số nguồn có ít nhất một đoạn được dẫn hợp lệ |
| ms | Hiệu hai lần gọi `performance.now()` từ đầu truy xuất đến khi đã dựng danh sách bằng chứng. Không bao gồm API, dựng PDF hay suy luận detector |

Trong [EvidencePanel](../web-demo/src/evidence-panel.tsx), chọn câu hỏi cũ để xem dấu vết đã lưu. Mở rộng từng nguồn để xem cụm khớp, điểm và đoạn đã lấy. Hội thoại cũ thiếu `trace` sẽ báo chưa có nhật ký, không tự tạo lại thời gian.

[ChatAnswer](../web-demo/src/chat-answer.tsx) mở trang tương ứng khi chạm câu gạch chân hoặc giữ chuột trên đó khoảng 1,1 giây. [EvidenceReader](../web-demo/src/evidence-reader.tsx) tìm các thẻ cùng nguồn, lấy vị trí thẻ trong danh sách cộng 1 để xác định trang. PDF.js hiển thị trang trên canvas. Nếu lỗi tải, giao diện dự phòng hiện văn bản. Số trang này thuộc PDF tóm tắt của dự án, không ánh xạ tới số trang của bài báo gốc.

## 9. Tái lập và kiểm thử

Tại thư mục gốc, dùng Node.js 24. Đoạn sau chạy bộ truy xuất thực, không yêu cầu khóa API, không gửi ảnh hoặc nội dung ra ngoài.

```powershell
@'
import { retrieve, rankDocuments } from './web-demo/src/chat-evidence.ts';
for (const question of [
  'Sâu răng có cần trám?',
  'Lấy cao răng bao lâu một lần?',
  'Răng thưa có cần cắt thắng môi?',
  'Tôi bị sâu răng và khó thở',
  'Xin chào'
]) {
  const { topics, trace, evidence } = retrieve(question, []);
  console.log(question, topics, trace.scanned, trace.eligible, evidence.length);
  console.table(trace.hits);
  const docs = rankDocuments({ question, parts: [], areas: [], trace });
  console.table(docs.map(d => ({
    title: d.doc.title, points: d.score,
    bar: (100 * d.score / docs[0].score).toFixed(2) + '%'
  })));
}
'@ | node --input-type=module
node --test --test-reporter=spec web-demo/tests/chat.test.ts
```

Ví dụ dùng `parts: []` vì không gọi LLM. Muốn kiểm tra trích dẫn thực, mở ứng dụng, vào ảnh đã lưu → Ask AI → hỏi một câu → View evidence → xem mục Cited → chạm câu gạch chân → đối chiếu PDF. Đóng và mở lại đúng ảnh, đúng vai trò để kiểm tra lịch sử.

**Kết quả kiểm tra khi viết báo cáo.** Chạy [chat.test.ts](../web-demo/tests/chat.test.ts) đạt 5/5 bài kiểm thử. Các bài kiểm tra bao gồm gom nguồn và điểm, tính đầy đủ của thẻ, định tuyến các chủ đề và ưu tiên khẩn cấp, lọc mã sai, khôi phục phiên qua nhiều lượt giả lập. Đây là kiểm thử phần mềm. Không được báo cáo thành độ chính xác RAG 100%.

### Cập nhật kho và dựng lại APK

1. Bổ sung tài liệu và URL đúng ấn bản. Đặt mã mới khi thay đổi ý nghĩa thẻ để tránh gắn nhầm trích dẫn lịch sử.
2. Viết hai bản diễn giải, gán chủ đề, từ khóa và bổ sung câu kiểm thử. Kiểm tra cụm chồng lấn, từ không dấu, phủ định và câu hỏi nhiều chủ đề.
3. Sinh lại PDF, kiểm tra số trang, câu tiếng Việt và liên kết nguồn. Môi trường cần Python có ReportLab, font Arial, Node 24 và bộ công cụ Android theo [README Android](../clinic-system/android-app/README.md).
4. Chạy các lệnh sau từ gốc dự án.

```powershell
python web-demo/scripts/build_readings.py
npm test --prefix web-demo
npm run build --prefix web-demo
& ./clinic-system/android-app/build-local.ps1
```

## 10. Giới hạn và cách đánh giá học thuật

| Vấn đề quan sát được | Phép đánh giá đề xuất |
|---|---|
| Bỏ dấu tạo từ đồng âm, cụm chồng lấn tăng điểm | So sánh với phiên bản ưu tiên cụm dài nhất và giữ dấu khi có thể |
| Thẻ chỉ đúng chủ đề vẫn được 1 điểm | Đo tỷ lệ lấy nhầm tài liệu trên câu ngoài phạm vi và câu ngắn |
| Chỉ một số cụm có từ đồng nghĩa | So sánh với BM25 và embedding đa ngôn ngữ trên cùng tập câu hỏi và cùng kho |
| ID đúng nhưng nội dung có thể không trả lời câu hỏi | Chấm riêng mức liên quan của đoạn, mức hỗ trợ phát biểu và phần lời dẫn không có nguồn |
| PDF là bản tổng hợp | Người có chuyên môn đối chiếu thẻ với đúng bài gốc, quần thể nghiên cứu, điều kiện áp dụng và năm |

**Đề xuất thực nghiệm tiếp theo, chưa có kết quả đo.** Chuẩn bị bộ câu hỏi Anh–Việt theo năm nhãn, thêm câu nối tiếp và câu ngoài phạm vi. Với mỗi câu, người đánh giá độc lập xác định trước tập mã đoạn phù hợp. Chia theo nhóm ý định để các biến thể của cùng một câu không rơi vào cả tập tinh chỉnh lẫn tập đánh giá.

- **Recall@6** bằng số đoạn phù hợp lấy được trong tối đa sáu đoạn chia cho tổng số đoạn phù hợp đã gán cho câu đó. Lấy trung bình trên các câu có nguồn đúng.
- **MRR@6** lấy nghịch đảo hạng của đoạn phù hợp đầu tiên, bằng 0 nếu không tìm thấy trong sáu đoạn. Sau đó tính trung bình.
- **Tỷ lệ từ chối đúng** đo riêng trên các câu được gán không có tài liệu hỗ trợ.
- **Độ chính xác trích dẫn** đo tỷ lệ cặp phát biểu–nguồn được người thẩm định xác nhận là có căn cứ. Phải đọc cả ngữ cảnh, không chỉ kiểm tra mã ID.
- **Độ trễ** báo cáo trung vị và phân vị 95 trên cùng thiết bị, tách thời gian truy xuất với thời gian phản hồi đầu cuối.

### Cách trình bày ngắn trước hội đồng

> Chúng em tách bài toán thành ba phần. Bộ phát hiện xác định vùng trên ảnh. Bộ truy xuất trên điện thoại chọn các đoạn kiến thức liên quan theo nhãn và cụm từ. Gemini nhận các đoạn này cùng ngữ cảnh hội thoại để soạn lời đáp và chọn mã bằng chứng. Ứng dụng đối chiếu mã, lấy đúng câu đã lưu và mở được trang tóm tắt tương ứng. Điểm nổi bật là có thể xem lại quyết định truy xuất ở từng lượt. Hạn chế hiện tại là phụ thuộc từ khóa và chưa có đánh giá lâm sàng độc lập.

## Phụ lục. Danh mục 14 nguồn

Cột đầu mở PDF tóm tắt cục bộ. Cột thứ hai mở bản ghi thư mục hoặc trang của tổ chức. Các năm dưới đây lấy từ metadata trong kho.

| PDF | Tài liệu tham chiếu | Năm | Đoạn |
|---|---|---:|---:|
| [decay](../web-demo/public/readings/decay.pdf) | [NIDCR · Tooth Decay](https://www.nidcr.nih.gov/health-info/tooth-decay) | 2025 | 4 |
| [ada](../web-demo/public/readings/ada.pdf) | [Evidence-based clinical practice guideline on nonrestorative treatments for carious lesions: A report from the American Dental Association](https://pubmed.ncbi.nlm.nih.gov/30261951/) | 2018 | 1 |
| [delphi](../web-demo/public/readings/delphi.pdf) | [When to intervene in the caries process? An expert Delphi consensus statement](https://pubmed.ncbi.nlm.nih.gov/31444695/) | 2019 | 2 |
| [tartar](../web-demo/public/readings/tartar.pdf) | [Cleveland Clinic · Tartar](https://my.clevelandclinic.org/health/diseases/25102-tartar) | 2023 | 3 |
| [mineral](../web-demo/public/readings/mineral.pdf) | [Dental calculus: the calcified biofilm and its role in disease development](https://pubmed.ncbi.nlm.nih.gov/29194797/) | 2018 | 1 |
| [polish](../web-demo/public/readings/polish.pdf) | [Routine scale and polish for periodontal health in adults](https://pubmed.ncbi.nlm.nih.gov/30590875/) | 2018 | 1 |
| [gum](../web-demo/public/readings/gum.pdf) | [NIDCR · Periodontal (Gum) Disease](https://www.nidcr.nih.gov/health-info/gum-disease) | 2026 | 5 |
| [probe](../web-demo/public/readings/probe.pdf) | [Periodontal health and gingival diseases and conditions on an intact and a reduced periodontium: Consensus report of workgroup 1 of the 2017 World Workshop on the Classification of Periodontal and Peri-Implant Diseases and Conditions](https://pubmed.ncbi.nlm.nih.gov/29926944/) | 2018 | 2 |
| [crowded](../web-demo/public/readings/crowded.pdf) | [Orthodontic treatment for crowded teeth in children](https://pubmed.ncbi.nlm.nih.gov/34970995/) | 2021 | 4 |
| [braces](../web-demo/public/readings/braces.pdf) | [NHS · Braces](https://www.nhs.uk/conditions/orthodontics/) | 2026 | 3 |
| [middle](../web-demo/public/readings/middle.pdf) | [The midline diastema: a review of its etiology and treatment](https://pubmed.ncbi.nlm.nih.gov/7617490/) | 1995 | 1 |
| [frenum](../web-demo/public/readings/frenum.pdf) | [Association between superior labial frenum and maxillary midline diastema - a systematic review](https://pubmed.ncbi.nlm.nih.gov/35248905/) | 2022 | 2 |
| [gap](../web-demo/public/readings/gap.pdf) | [Cleveland Clinic · Diastema](https://my.clevelandclinic.org/health/diseases/23477-diastema) | 2026 | 3 |
| [abscess](../web-demo/public/readings/abscess.pdf) | [NHS · Dental abscess](https://www.nhs.uk/conditions/dental-abscess/) | 2026 | 1 |
