# DentalSelfie | Hướng dẫn toàn bộ tính năng ứng dụng

**Phạm vi** · Bản Android trong kho mã nguồn, giao diện tiếng Anh. Tài liệu dùng tên nút đúng như trên màn hình để người đọc có thể cầm máy và thao tác.

DentalSelfie giúp người dùng chụp ảnh răng miệng, xem những vùng AI đánh dấu, đặt câu hỏi và trao đổi với nha sĩ. Nhóm phòng khám có thể xem lại ảnh, sắp lịch, ghi nhận buổi khám và theo dõi phản hồi. **Bốn vai trò dùng chung dữ liệu trên một thiết bị.** Khi trình diễn, mở menu góc trên bên phải → **Switch role** để đổi người thao tác.

| Tôi muốn… | Mở ở đâu? | Điều kiện |
|---|---|---|
| Chụp hoặc chọn ảnh, xem vùng nghi ngờ | Patient → Home → Start photo check | Android, chạy ngoại tuyến |
| Xem lại lần chụp | Patient → My cases → Photo history | Đã phân tích ảnh thành công |
| Hỏi AI về một vùng | Kết quả ảnh → chọn vùng → Ask AI | Android, Internet và khóa API |
| Đọc tài liệu, kiểm tra nguồn trích dẫn | Ask AI → Evidence | Đọc PDF tóm tắt ngoại tuyến |
| Gửi câu hỏi kèm ảnh | Kết quả ảnh → Share with dentist | Xác nhận chia sẻ trên máy |
| Xem điểm, phóng to, thử ngưỡng khác | Dentist → Shared for review hoặc On-device scans → mở ảnh → AI review | Ảnh thật đã lưu trong APK |
| Trả lời bệnh nhân, ghi chú nội bộ | Dentist → Shared for review → mở ca → Patient reply hoặc Dentist note | Trả lời cần có yêu cầu đã gửi |
| Đặt lịch, đổi lịch, xem đề xuất sau khám | Patient → Appointments hoặc My cases | Hồ sơ phòng khám trên máy |
| Đề xuất giờ, ghi nhận đến khám, hẹn gọi lại | Reception → chọn hồ sơ | Thao tác tùy trạng thái |
| Xem lịch tuần | Dentist, Reception hoặc Manager → Calendar | Lịch chung trên máy |
| Xem chỉ số, phân công và đóng/mở giờ | Manager → Clinic overview | Số liệu từ hồ sơ phòng khám |

**Mục lục** · [1. Hai luồng hồ sơ](#luong) · [2. Bệnh nhân](#patient) · [3. Hỏi AI và tài liệu](#ai) · [4. Bác sĩ](#dentist) · [5. Lễ tân và lịch](#calendar) · [6. Quản lý](#manager) · [7. Lưu trữ](#data) · [8. Kịch bản demo](#demo) · [9. Mã nguồn](#source)

<a id="luong"></a>
## 1. Hai luồng hồ sơ trong cùng ứng dụng

```mermaid
flowchart TD
    H["Patient · Home"] --> A["Start photo check"]
    A --> B["Chạy 3 hoặc 2 model trên máy"]
    B --> C["Ảnh và khung đã lưu"]
    C --> D["Ask AI và Evidence"]
    C --> E["Share with dentist và xác nhận"]
    E --> F["LC · Câu hỏi kèm ảnh"]
    F --> G["Dentist · Shared for review"]
    C -->|Chưa gửi câu hỏi| I["Dentist · On-device scans"]
    G --> J["Saved và AI review"]
    I --> J
    G --> K["Lưu trả lời cho bệnh nhân"]
    K --> L["My cases · Shared with clinic"]
    H --> M["Ask a dentist hoặc Book a visit"]
    C -->|Book a visit| N["Tạo yêu cầu đặt lịch riêng"]
    M --> O["DS · Hồ sơ phòng khám"]
    N --> O
    O --> P["Tư vấn, xếp lịch, ghi nhận buổi khám"]
    P --> Q["Đề xuất và tái khám"]
```

| Đặc điểm | Ảnh trên máy và yêu cầu `LC-…` | Hồ sơ phòng khám `DS-…` |
|---|---|---|
| Cách tạo | Phân tích ảnh tạo mã ảnh riêng. Chỉ khi gửi câu hỏi kèm ảnh mới tạo mã LC | Hỏi nha sĩ bằng văn bản, yêu cầu đặt lịch hoặc gửi tình huống ảnh mẫu |
| Bác sĩ tìm ở đâu? | **On-device scans** khi chưa gửi, **Shared for review** khi đã gửi | **Other cases** |
| Việc làm được | Đọc kết quả thật, chạy lại từng model, ghi chú, trả lời yêu cầu | Phân công, đặt lịch, cập nhật buổi khám, đề xuất và theo dõi |
| Giới hạn | Chưa tự chuyển toàn bộ ảnh, ghi chú và kết quả sang lịch hẹn | Công cụ sửa khung và ảnh bổ sung thuộc tình huống có ảnh mẫu |

**Ví dụ dễ nhầm khi demo.** Bệnh nhân đã gửi một ảnh và bác sĩ đã trả lời. Lễ tân vẫn chưa có lịch để xếp. Bệnh nhân cần chọn **Book a visit** và gửi yêu cầu riêng. Nút này trên trang kết quả cũng mở biểu mẫu đặt lịch mới.

> **Quyền xem ảnh.** Bước đồng ý tạo yêu cầu có câu hỏi cho bác sĩ. Ngay cả khi chưa gửi, người chuyển sang vai trò Dentist trên cùng máy vẫn xem được ảnh trong On-device scans. Switch role là công cụ mô phỏng vai trò, chưa có đăng nhập hay kiểm soát quyền theo danh tính. Khi demo nên dùng ảnh mẫu được phép sử dụng.

<a id="patient"></a>
## 2. Patient · Bệnh nhân

### 2.1. Chụp và chọn ảnh

1. Từ **Home**, chọn **Start photo check**. Ứng dụng mở camera và xin quyền nếu cần. Nếu thiết bị từ chối quyền, có thể dùng nút thư viện.
2. Chọn **Dental health** hoặc **Smile alignment**. Người dùng chỉ chọn mục đích kiểm tra. App tự chạy tất cả model trong nhóm.
3. Dùng nút bên trái để chọn ảnh, nút giữa để chụp hoặc nút bên phải để đổi camera trước/sau. Khi đổi camera, app giữ khung hình trước trong lúc chuyển luồng.
4. Khi chụp, app cố định khung hình và dừng camera. Ảnh camera trước giữ chiều gương như lúc xem trước. Vị trí trái/phải trên ảnh vì vậy cần được hiểu theo hướng đang hiển thị.
5. Khi phân tích thành công, app mở **On-device analysis complete** và tự lưu lần chụp. Không cần nhấn lưu thêm.

### 2.2. Năm nhãn và ngưỡng đang dùng

| Chế độ | Nhãn trên giao diện bác sĩ | Vùng model tìm kiếm | Đầu vào | Ngưỡng mặc định |
|---|---|---|---:|---:|
| Dental health | Caries | Vùng nghi sâu răng | 640 × 640 | 25% |
| Dental health | Calculus | Vùng nghi có cao răng | 640 × 640 | 60% |
| Dental health | Gums | Vùng nướu cần xem lại | 640 × 640 | 30% |
| Smile alignment | Crowding | Biểu hiện răng chen chúc | 576 × 576 | 25% |
| Smile alignment | Spacing | Khe thưa giữa các răng | 640 × 640 | 25% |

Android dùng **ONNX Runtime** với năm model FP32. Mỗi model nhận ảnh đã thu phóng giữ tỷ lệ và đệm biên. Sau khi model lọc bớt các khung trùng nhau, ứng dụng quy đổi tọa độ về ảnh hiển thị và ghép kết quả các model trong nhóm. Zoom của bác sĩ chỉ thay đổi cách xem. Bản APK này chưa dùng model INT8.

### 2.3. Đọc kết quả và chọn hành động

| Thành phần | Cách sử dụng |
|---|---|
| Khung màu và số vùng | Chạm một khung để chọn vùng tương ứng. Một ảnh có thể có nhiều vùng cùng nhãn hoặc nhiều nhãn khác nhau. |
| **Ask about** | Chọn **Whole photo** để xem tổng quan hoặc chọn thẻ vùng để xem nhãn và điểm. Danh sách nhiều thẻ giới hạn hai hàng và cuộn ngang. |
| **Ask AI** | Hỏi về ảnh hoặc vùng đang chọn, xem nguồn và hỏi tiếp trong cùng cuộc trò chuyện. |
| **Share with dentist** | Xem lại ảnh, nhập câu hỏi tối đa 500 ký tự, đồng ý chia sẻ rồi bấm **Send for local dentist review**. |
| **View photo history** | Mở danh sách ảnh đã phân tích trên thiết bị. |
| **Book a visit** | Chọn dịch vụ và thời gian mong muốn để gửi yêu cầu đặt lịch. |

**Cách đọc điểm.** Một khung có điểm 87% cho biết mức điểm model gán cho vùng ảnh đó. Chưa có phép hiệu chuẩn để diễn giải thành xác suất người chụp mắc bệnh. Nếu không có khung nào, app chỉ cho biết không có vùng được đánh dấu ở lần phân tích đó. Số vùng không phải số răng mắc bệnh.

### 2.4. Hồ sơ, tư vấn và thông tin phòng khám

| Màn hình | Tính năng |
|---|---|
| **Home** | Mở nhanh ca đang chờ bổ sung ảnh hoặc xác nhận giờ nếu có, bắt đầu chụp, hỏi nha sĩ, đặt lịch và xem hướng dẫn. |
| **My cases → Photo history** | Xem ngày giờ, nhóm kiểm tra, số vùng và trạng thái chia sẻ. Mở lại ảnh, điểm, lịch sử chat hoặc gửi yêu cầu. Có thể xóa ảnh chưa gắn với yêu cầu. Ảnh mẫu đã lưu nằm riêng khi có. |
| **My cases → Shared with clinic** | Xem ca đang chờ, câu hỏi và phản hồi kèm thời gian. Mở hồ sơ phòng khám để đọc tin nhắn, theo dõi lịch sử và các bước tiếp theo. |
| **Ask a dentist** | Gửi câu hỏi không cần ảnh, chọn thời gian liên hệ và xác nhận đồng ý. Trong **Demo options** có thể mô phỏng gửi lỗi, giữ câu hỏi và thử lại. |
| **Appointments** | Xem yêu cầu đang xếp lịch, xác nhận, xin giờ khác, hủy khi được phép và đọc hướng dẫn chuẩn bị. |
| **Clinic** | Xem địa chỉ, thời gian mở cửa, bác sĩ và bảng dịch vụ mẫu. Chạm một dịch vụ để điền trước vào biểu mẫu đặt lịch. |
| **Clinic guide** | Mở câu hỏi thường gặp về giờ làm, phí, vật dụng cần mang. Có lối tắt sang hỏi nha sĩ hoặc đặt lịch. |

<a id="ai"></a>
## 3. Ask AI · Trò chuyện và tra cứu tài liệu

### 3.1. Cách bắt đầu và duy trì hội thoại

**Switch role → AI chat settings** cho phép lưu, thay hoặc xóa khóa API trên Android. Các vai trò dùng chung khóa trên thiết bị. Nếu chưa có khóa, lúc gửi câu hỏi ứng dụng mở phần cài đặt. Có thể xem thư viện trước khi đặt câu hỏi.

| Thao tác | Ứng dụng làm gì? |
|---|---|
| Mở **Ask AI** | Hiện ảnh hoặc ngữ cảnh vùng đang chọn, gợi ý câu hỏi và hội thoại đã lưu nếu có. Chỉ mở cửa sổ chưa gửi ảnh. |
| Nhập câu hỏi hoặc chạm một câu gợi ý | Khi chưa có bộ nhớ ảnh, app gửi JPEG có cạnh dài tối đa 1.280 px, câu hỏi, kết quả detector và ngữ cảnh liên quan đến Gemini 3.5 Flash Lite qua Internet. Chạm câu gợi ý cũng gửi ngay. |
| Hỏi tiếp sau lượt đầu thành công | Dùng lại mô tả ảnh, nhận xét từng vùng, vùng đang hỏi, tóm tắt hội thoại, bằng chứng truy xuất và tối đa 10 lượt gần nhất. Các lượt này gửi dữ liệu văn bản, không tải lại ảnh. |
| Hỏi vị trí | Dùng các khung đã đánh số và sơ đồ vị trí trên ảnh. Khi đủ thông tin, trợ lý có thể mô tả nhóm răng hoặc hàm. **Area 2** là khung số 2, không phải mã răng theo hệ FDI. |
| Đổi ngôn ngữ | Có thể yêu cầu trả lời bằng tiếng Việt hoặc ngôn ngữ khác. App nhớ lựa chọn trong phiên. Giao diện vẫn dùng tiếng Anh. |
| **Take a question to a dentist** | Từ chat trên trang kết quả, chuyển nội dung đang nhập hoặc câu hỏi gần nhất sang biểu mẫu. Bệnh nhân kiểm tra lại và tự xác nhận gửi. |
| **Clear chat** | Xác nhận xóa cuộc trò chuyện hiện tại. Lần hỏi tiếp theo cần phân tích ảnh lại. Lượt đầu bị lỗi và được thử lại cũng có thể gửi lại ảnh. |

Bộ nhớ được tách theo **mã ảnh và vai trò**. Vì vậy bệnh nhân và bác sĩ có thể hỏi về cùng một ảnh trong hai cuộc trò chuyện riêng. Lần hỏi đầu của mỗi vai trò có thể gửi ảnh riêng. Nếu thiếu mạng hoặc gặp lỗi dịch vụ, người dùng vẫn xem được ảnh, khung đã lưu và thư viện trong APK.

### 3.2. Evidence · Kiểm tra căn cứ của câu trả lời

| Thành phần | Nội dung và cách đọc |
|---|---|
| **Chat** | Đoạn lấy từ kho có gạch chân và số nguồn. Nhiều đoạn cùng tài liệu có thể dùng chung một số. Phần do mô hình tự diễn đạt có thể không gắn nguồn. |
| **View evidence** | Mở kết quả truy xuất của đúng câu trả lời. Trong tab **Evidence**, dùng danh sách **Question** để đổi lượt. |
| **On-device retrieval** | Hiển thị thời gian tìm kiếm cục bộ, số đoạn đã quét, đủ điều kiện, được giữ lại và số nguồn khác nhau. Thời gian này chỉ đo bước tìm kiếm. |
| **Source ranking** | Xem thanh điểm tương đối, từ khóa khớp, các đoạn liên quan và trạng thái **Cited**. Tài liệu xếp đầu có thanh đầy vì được lấy làm mốc. |
| **Offline library** | Lọc theo cả kho hoặc một trong năm nhãn. Kho có **33 đoạn Anh–Việt từ 14 nguồn**, đóng gói thành **14 PDF tóm tắt**. |
| **PDF reader** | Chạm câu trích dẫn, số nguồn hoặc đoạn trong bảng xếp hạng để mở trang liên quan. Khi dùng chuột, rê lên trích dẫn để xem tên và năm, giữ khoảng 1,1 giây để mở trang. Có nút lùi, tiến trang, phóng to đến 250% và quay về. Liên kết đến bản gốc bên ngoài cần mạng. |

Bộ tìm kiếm so khớp từ khóa Anh–Việt với câu hỏi, chủ đề trước đó và vùng đang chọn. App giữ tối đa **6 đoạn** để mô hình chọn tối đa **3 mã đoạn** làm bằng chứng. Điểm tài liệu lấy theo đoạn có điểm cao nhất. Thứ tự số trích dẫn phụ thuộc vào thứ tự sử dụng trong câu trả lời.

| Xếp hạng tài liệu | Đọc bản tóm tắt |
|---|---|
| ![Tab Evidence với điểm truy xuất](rag/ranking.png) | ![Trình đọc PDF ngoại tuyến](rag/reader.png) |

**Ba con số dễ nhầm.** Confidence thể hiện điểm detector cho một vùng ảnh. Điểm Evidence thể hiện mức khớp truy vấn với tài liệu. Tỷ lệ ảnh có cùng nhãn mô tả lịch sử trên máy. Không dùng các số này để kết luận độ hiếm, mức độ nặng hoặc tính đúng đắn của chẩn đoán.

Xem thêm [Báo cáo RAG chi tiết và ví dụ tính điểm](07_RAG_DENTALSELFIE_VI.md).

<a id="dentist"></a>
## 4. Dentist · Bác sĩ

### 4.1. Mở đúng hàng đợi

| Khu vực trong **Review queue** | Bác sĩ có thể làm gì? |
|---|---|
| **Shared for review** | Mở yêu cầu LC, xem nội dung bệnh nhân hỏi, trạng thái **New** hoặc **Replied**, ảnh, số vùng và thời điểm. Lưu câu trả lời để bệnh nhân xem lại. |
| **On-device scans** | Mở ảnh đã phân tích nhưng chưa gắn với yêu cầu LC. Có thể xem lại model và ghi chú riêng, chưa có người nhận để lưu phản hồi. |
| **Other cases** | Lọc hồ sơ DS theo tất cả, chờ duyệt hoặc đã đến khám. Xem câu hỏi, lịch, phân công, ưu tiên và xử lý từng hồ sơ. |
| **Weekly calendar** | Xem lịch tuần, chuyển ngày và mở hồ sơ có lịch. Từ hồ sơ có lịch có thể quay lại đúng ngày đó. |

Trên máy mới, nhóm chưa có dữ liệu có thể không xuất hiện. Nếu cần thử **AI review**, hãy tạo một lần chụp bằng APK trước khi chuyển sang Dentist.

### 4.2. Ảnh thật · Saved và AI review

| Tác vụ | **Saved** | **AI review** |
|---|---|---|
| Nguồn khung | Các khung đã lưu lúc bệnh nhân phân tích | Kết quả chạy lại một model trên ảnh JPEG lưu trong máy |
| Nhãn hiển thị | Các nhãn đã phát hiện trong nhóm | Bác sĩ chọn một nhãn trong nhóm đã chụp, kể cả nhãn trước đó không có khung |
| Số vùng | Số thứ tự ban đầu, ví dụ **1**, **2** | Số riêng theo thứ tự điểm giảm dần, ví dụ **R1**, **R2** |
| Điều chỉnh | Giữ nguyên kết quả và điểm đã lưu | Kéo **Minimum confidence** từ 5% đến 100% theo bước 1 điểm phần trăm, nút **− / +** đổi 5 điểm, **Default** về ngưỡng của model |
| Hỏi AI | Chọn vùng rồi dùng **Ask AI** với ngữ cảnh gốc | Quay lại Saved để hỏi. Khung thử nghiệm chưa được chuyển vào chat |
| Lưu kết quả | Có trong lịch sử bệnh nhân | Chỉ giữ tạm trong màn hình đang mở, không ghi đè hồ sơ bệnh nhân |

Khi có vùng phát hiện, cả hai chế độ đều cho phép chạm vào khung hoặc hàng điểm, đổi **Boxes / Original** để ẩn hiện khung và dùng **Zoom / Reset** để phóng tới vùng chọn rồi trở lại toàn ảnh. **Model details** cho biết mã detector, điểm chi tiết, kích thước ảnh, tọa độ góc trên trái và kích thước khung theo pixel.

```mermaid
flowchart LR
    A["Ảnh JPEG đã lưu"] --> B["Chọn một model"]
    B --> C["Chạy lại trên máy với ngưỡng thấp"]
    C --> D["Giữ tạm các vùng theo thứ tự điểm"]
    D --> E["Lọc theo thanh trượt"]
    E --> F["Cập nhật khung và số vùng"]
    F -->|Đổi ngưỡng| E
    F -->|Chọn Saved| G["Đọc lại kết quả gốc"]
```

**Ví dụ đã kiểm tra trên giả lập Android 15.** Với cùng một ảnh, model sâu răng trả về hai vùng trong lần chạy lại. Thanh kéo chỉ lọc danh sách này, không huấn luyện lại model và không sửa điểm từng vùng.

| Ngưỡng | Vùng hiển thị | Điều cần quan sát |
|---:|---|---|
| 25% | R1 đạt 87,3% | Một vùng vượt ngưỡng |
| 5% | R1 đạt 87,3% và R2 đạt 11,8% | R2 xuất hiện để bác sĩ kiểm tra thêm. Điểm của R1 giữ nguyên |
| Trở về **Saved** | Hai khung gốc thuộc hai nhãn khác nhau | Một khung sâu răng và một khung cao răng. Số thứ tự ở đây độc lập với R1 và R2 |

Đây là ví dụ thao tác trên một ảnh. Hạ ngưỡng có thể tăng số cảnh báo nhầm. **Default** áp dụng ngưỡng hiện hành cho ảnh đã nén lại, nên kết quả có thể khác lần chụp ban đầu. Muốn đối chiếu chính xác hồ sơ gốc, chọn **Saved**.

### 4.3. So sánh, ghi chú và phản hồi

- **Other saved photos** đếm các ảnh khác cùng chế độ từng có ít nhất một khung của nhãn đang chọn. Mỗi ảnh chỉ tính một lần, loại ảnh đang xem. Ví dụ 3/8 nghĩa là ba trong tám ảnh khác từng có nhãn này. Số đếm không đổi khi kéo ngưỡng và có thể bao gồm nhiều ảnh của cùng một người.
- **Flag for second opinion** bật hoặc bỏ cờ cần hội chẩn. Cờ xuất hiện trong hàng đợi bác sĩ và được lưu trên máy. Thao tác này chưa gửi tin hay chuyển ca sang bác sĩ khác.
- **Patient reply → Save reply** lưu phản hồi cho yêu cầu LC. Bệnh nhân xem lại trong **My cases → Shared with clinic**. Lưu lại sẽ cập nhật phản hồi hiện tại.
- **Dentist note → Save note** lưu ghi chú theo mã ảnh, tách khỏi phần bệnh nhân đọc. Có bộ đếm ký tự và trạng thái lưu. Đây là phân tách theo giao diện trên máy dùng chung.

### 4.4. Công cụ duyệt ảnh mẫu và hồ sơ phòng khám

Các thao tác dưới đây thuộc **Other cases**. Bộ công cụ ảnh chỉ xuất hiện với hồ sơ có tình huống ảnh mẫu. Bản cài mới có thể chưa có các ca này.

| Công cụ | Tính năng |
|---|---|
| **Findings** | Xem ảnh gốc, các khung và ảnh bổ sung nếu có. Chọn vùng, đọc điểm và thông tin mẫu. **Keep** giữ, **Dismiss** loại, **Adjust box** chỉnh vị trí và kích thước theo phần trăm, **Restore original box** phục hồi. **Add observation** thêm quan sát minh họa. |
| **Attribution** | Với vùng có dữ liệu minh họa, bật lớp phủ và thay đổi độ trong suốt. Đây là hình minh họa có sẵn, chưa tính bản đồ giải thích từ model trên ảnh thật. |
| **Assistant** | Xem bản tóm tắt mẫu, mở câu hỏi của bệnh nhân và chuyển đến từng vùng. **Ask AI** ở mục chi tiết vùng hỗ trợ hỏi về vùng đang chọn. |
| **Reply and next step** | Tạo câu trả lời theo mẫu, chỉnh sửa, lưu nháp, xem trước rồi xác nhận gửi. Có thể yêu cầu ảnh chính diện, ảnh giảm lóa hoặc ảnh rõ hơn. Bệnh nhân xem hướng dẫn và thêm ảnh mẫu bổ sung. |
| **History** | Xem các sự kiện và mở những lần duyệt đã xác nhận. Bệnh nhân có thể xem khung đã công bố và nhắn về một vùng cụ thể. |
| Hồ sơ hỏi bằng chữ | Bác sĩ đọc câu hỏi, nhập phản hồi và chọn **Sign and send reply**. |
| **Assignment** | Bác sĩ hoặc quản lý chọn người phụ trách, đánh dấu ưu tiên hoặc để chưa phân công. |
| **Treatment options and estimate** | Sau khi lễ tân đánh dấu đã khám, nhập phương án, chi phí dự kiến và hướng dẫn sau khám. Có thể lưu nháp, gửi đề xuất và xem quyết định của bệnh nhân. |

Các nút **Sign and send** xác nhận một bước trong quy trình nội bộ trên máy. Bản hiện tại chưa cung cấp chữ ký số hay tự đưa phần bác sĩ sửa vào tập huấn luyện.

<a id="calendar"></a>
## 5. Reception · Lễ tân, lịch hẹn và tái khám

### 5.1. Yêu cầu và dịch vụ

Bệnh nhân có thể chọn **Book a visit** mà không cần ảnh. Chọn dịch vụ và thời điểm mong muốn, gồm buổi chiều, sau 18 giờ hoặc cuối tuần. Đây là nguyện vọng để lễ tân tham khảo. Lịch mẫu hiện không sinh khung sau 18 giờ.

| Dịch vụ mẫu | Thời lượng | Phí hiển thị từ |
|---|---:|---:|
| General examination · Khám tổng quát | 30 phút | 200.000 đồng |
| Dental cleaning · Lấy cao răng | 35 phút | 300.000 đồng |
| Orthodontic consultation · Tư vấn chỉnh nha | 45 phút | 250.000 đồng |

### 5.2. Quy trình liên vai trò

```mermaid
flowchart TD
    A["Patient · Request an appointment"] --> B["Reception · Chờ đề xuất giờ"]
    B --> C["Offer · Đề xuất giờ"]
    C --> D["Patient · Xác nhận"]
    C -->|Xin giờ khác| B
    D -->|Xin giờ khác| B
    C -->|Hủy| X["Đã hủy"]
    D -->|Hủy| X
    D --> E{"Reception · Kết quả buổi hẹn"}
    E -->|Vắng mặt| F["Missed"]
    F -->|Xin giờ mới| B
    E -->|Đã khám| G["Dentist · Gửi phương án và chi phí"]
    G --> H["Patient · Đồng ý, cân nhắc hoặc từ chối"]
    H --> I["Xem hướng dẫn và gửi câu hỏi"]
    I -->|Yêu cầu tái khám| B
```

| Màn hình | Cách thao tác |
|---|---|
| **Reception → Appointments and follow-up** | Lọc tất cả ca, ca chờ giờ, ca đến hạn liên hệ lại hoặc ca đã hoàn tất. Mở hồ sơ để xem dịch vụ và nguyện vọng liên hệ. |
| **Schedule a visit** | Chọn tuần, ngày, khung còn trống rồi bấm **Offer**. Khi đang chờ bệnh nhân xác nhận, lễ tân có thể đề xuất lại giờ. |
| **Patient → Appointments** | Dùng **Confirm appointment**, **Request a new time** hoặc **Cancel appointment** tùy trạng thái. Sau khi xác nhận có thể đọc hướng dẫn chuẩn bị. |
| **Reception → hồ sơ đã xác nhận** | Chọn **Mark visit completed** hoặc **Mark missed visit**. Trường hợp vắng mặt có thể xin giờ mới. |
| **Follow-up** | Xem gợi ý liên hệ và giờ còn trống theo quy tắc. Lưu hoặc xóa ngày gọi lại, xem lịch sử thao tác. Ứng dụng chưa tự gọi điện, gửi SMS hay thông báo đẩy. |
| **Patient → Treatment proposal** | Xem nội dung và dự toán, chọn đồng ý, cân nhắc hoặc từ chối. Khi chọn cân nhắc vẫn có thể quyết định sau. Khi từ chối, nhắc gọi lại của đề xuất được xóa. |
| **After your visit** | Xem lời dặn, nhắn thêm câu hỏi cho phòng khám và yêu cầu tái khám. Yêu cầu tái khám đưa hồ sơ trở về hàng đợi xếp lịch. |

### 5.3. Calendar · Lịch dùng chung

- Chuyển tuần trước/sau, chọn ngày và mở hồ sơ từ lịch. Ngày không có khung giờ sẽ hiện thông báo.
- Lịch mẫu tạo trong 60 ngày kể từ ngày khởi tạo. Thứ Hai đến thứ Sáu có các giờ 09:00, 10:30, 14:00, 16:30. Thứ Bảy có 09:00 và 10:30. Chủ nhật nghỉ.
- Giờ đang được đề xuất chưa khóa chỗ. App kiểm tra lại khi xác nhận để tránh xác nhận trùng. Giờ đã đóng, đã có hẹn xác nhận hoặc đã hoàn thành sẽ bị chặn cho hồ sơ khác.
- Lịch dùng chung trong dữ liệu cục bộ. Chưa có đồng bộ lịch bên ngoài, lịch riêng từng ghế hoặc chống đặt trùng giữa nhiều máy.

<a id="manager"></a>
## 6. Manager · Quản lý phòng khám

| Khu vực | Cách đọc và thao tác |
|---|---|
| **Clinic overview** | Xem số ca ảnh mẫu từng hoàn tất buổi khám trên tổng ca ảnh mẫu, thời gian trung bình đến phản hồi đầu tiên của ca ảnh đã được duyệt và số hồ sơ từng có lần vắng mặt. |
| **Photo review quality** | Xem số ca ảnh mẫu từng cần chụp thêm và số khung detector có điều chỉnh trong bản duyệt đã công bố. |
| **Queues** | Lọc tất cả, chờ duyệt, chờ đề xuất giờ, đến hạn liên hệ, chưa phân công, đã khám hoặc chờ duyệt quá 24 giờ. Ca ưu tiên hiện trước, sau đó theo thời điểm tiếp nhận. |
| **Assignment** | Chọn người xử lý và cờ ưu tiên. Mở hồ sơ để xem dịch vụ, các câu hỏi và lịch sử sự kiện. |
| **Appointment availability** | Đóng khung trống hoặc mở lại khung đã đóng. Giờ đã được xác nhận hoặc hoàn tất được bảo vệ khỏi thao tác đóng như một giờ trống. |
| **Calendar** | Xem lịch tuần và mở hồ sơ gắn với một giờ cụ thể. |

**Vì sao có thể thấy 0/0 dù đã chụp ảnh?** Chỉ số ca ảnh ở Manager lấy từ hồ sơ phòng khám có trường tình huống mẫu. Thư viện ảnh Android và yêu cầu LC là nguồn riêng. Các chỉ số trên không đo độ chính xác của model.

<a id="data"></a>
## 7. Lưu trữ, kết nối và xóa dữ liệu

| Dữ liệu | Nơi lưu và giới hạn | Cách quản lý |
|---|---|---|
| Ảnh thật và kết quả | Tệp JPEG trong thư mục riêng của ứng dụng. Chỉ mục Android chứa mã ảnh, thời điểm, nhóm, model, điểm và tọa độ tương đối. Giữ **20 ảnh gần nhất**. | Mở **Photo history** để xóa ảnh chưa gắn với yêu cầu. Khi thêm ảnh thứ 21, ảnh cũ nhất có thể bị loại kể cả khi đã chia sẻ. Hồ sơ liên quan khi đó có thể báo thiếu ảnh. |
| Hội thoại theo ảnh | Bộ nhớ Android mã hóa theo vai trò và mã ảnh. Giữ tối đa 40 lượt trao đổi, tóm tắt, mô tả ảnh và dấu vết truy xuất của các lượt mới. | Dùng **Clear chat** cho cuộc trò chuyện đang mở. Khi ảnh bị xóa hoặc bị loại khỏi lịch sử, app xóa chat của cả hai vai trò gắn với ảnh. |
| Khóa API | Android lưu khóa đã mã hóa bằng khóa do Android Keystore quản lý. | **AI chat settings** cho phép thay khóa hoặc **Remove key**. Không dán khóa vào câu hỏi hoặc báo cáo. |
| Hồ sơ DS, lịch, phiếu LC, ghi chú và cờ | Lưu cục bộ bằng localStorage trong WebView, theo từng nhóm dữ liệu. | Dùng các màn hình tương ứng để sửa, lưu hoặc bỏ cờ. Không nên hiểu cơ chế mã hóa chat là mã hóa toàn bộ các nhóm dữ liệu này. |
| Model, giao diện, thư viện | Năm tệp ONNX, giao diện, font, hình minh họa, 33 đoạn và các PDF nằm trong APK. | Không cần tải lại khi mở ứng dụng. Muốn cập nhật tài sản đóng gói cần phát hành bản build mới. |

**Clear local data** trong menu đặt lại hồ sơ phòng khám, lịch, ví dụ đã lưu, danh sách yêu cầu LC và cờ trên các ảnh hiện có. Thao tác này không xóa toàn bộ ảnh Android, hội thoại đã lưu, khóa API hay kho ghi chú riêng. Muốn dọn dữ liệu sau demo cần kiểm tra từng nhóm ở bảng trên.

| Có thể làm ngoại tuyến trong APK | Cần kết nối |
|---|---|
| Chụp, chọn ảnh, suy luận, xem lịch sử, AI review, ghi chú, chuyển vai trò, xử lý lịch trên máy, mở thư viện và PDF tóm tắt | Gửi câu hỏi để mô hình ngôn ngữ tạo câu trả lời mới, mở trang tài liệu gốc bên ngoài |

**Phạm vi triển khai.** Bản Android chạy giao diện React trong WebView, kết nối Kotlin để đọc ảnh, chạy model và lưu kết quả. Bản web mở độc lập dùng tình huống mẫu khi thiếu cầu nối Android. Nếu chỉ có khung đã lưu mà thiếu khả năng chạy lại model, thanh lọc chỉ ẩn hoặc hiện các khung có sẵn. Hệ thống phòng khám trong APK chưa đồng bộ với máy chủ hay cổng phòng khám bên ngoài.

<a id="demo"></a>
## 8. Ba kịch bản demo trước hội đồng

### A. Chứng minh model chạy trên máy

1. Dùng APK, tắt mạng, chọn **Patient → Start photo check → Dental health**. Chọn ảnh được phép trình diễn, ưu tiên ảnh đã kiểm tra trước có khung rõ.
2. Chạm một vùng, mở **Photo history** để chứng minh kết quả đã lưu. Chọn **Share with dentist**, ghi rõ số vùng trong câu hỏi và xác nhận.
3. Chuyển **Dentist → Shared for review**. Mở **Saved**, chọn khung và phóng to. Chuyển **AI review**, chọn một nhãn, thử hạ ngưỡng rồi bấm **Default**.
4. Trở về **Saved** để đối chiếu. Lưu ghi chú riêng và phản hồi cho bệnh nhân. Chuyển **Patient → My cases → Shared with clinic** để kiểm tra nội dung bệnh nhân đọc được.
5. Nếu cần minh họa đủ năm model, tạo thêm một ảnh với **Smile alignment**. Số khung có thể giữ nguyên khi hạ ngưỡng nếu model không có thêm ứng viên.

### B. Chứng minh trợ lý có truy xuất và nhớ ngữ cảnh

1. Mở **Ask AI → Evidence** khi chưa có mạng, chọn một nhãn và mở PDF tóm tắt.
2. Bật mạng, dùng ảnh cho phép gửi ra ngoài và khóa đã cấu hình. Hỏi “Vùng nào được đánh dấu trên ảnh này?” rồi hỏi tiếp “Giải thích bằng tiếng Việt cách phòng ngừa vấn đề vừa nêu.”
3. Chọn **View evidence** ở lượt có trích dẫn. Đối chiếu đoạn được dùng với trang PDF. Phân biệt tài liệu được tìm thấy và tài liệu thực sự được trích.
4. Mở lại ảnh bằng cùng vai trò để xem hội thoại. Câu hỏi chỉ về vị trí hoặc điểm có thể không có trích dẫn. Nếu thiếu khóa hoặc mất mạng, chỉ trình diễn thư viện và hội thoại đã lưu.

### C. Chứng minh quy trình phòng khám

1. **Patient** gửi **Book a visit**. Ghi nhớ mã hồ sơ DS.
2. **Reception** mở đúng mã, chọn lịch trống và đề xuất giờ. **Patient** xác nhận trong **Appointments**.
3. **Dentist** mở **Calendar** và chọn hồ sơ. **Reception** đánh dấu hoàn tất buổi khám.
4. **Dentist** mở lại hồ sơ, lưu nháp rồi gửi phương án và dự toán. **Patient** xem hướng dẫn và phản hồi.
5. **Manager** kiểm tra hàng đợi, người phụ trách và lịch. Dùng một giờ trống khác để trình diễn đóng, mở giờ.

<a id="source"></a>
## 9. Đối chiếu với mã nguồn

| Phần cần kiểm tra | Tệp liên quan |
|---|---|
| Vai trò, lưu trạng thái và đặt lại | [main.tsx](../web-demo/src/main.tsx) · [model.ts](../web-demo/src/model.ts) |
| Chụp, chọn ảnh, kết quả, hồ sơ bệnh nhân | [patient.tsx](../web-demo/src/patient.tsx) · [photo-chat.tsx](../web-demo/src/photo-chat.tsx) |
| Cầu nối Android, ngưỡng và lịch sử | [ClinicActivity.kt](../clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/ClinicActivity.kt) · [DentalDetector.kt](../clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/DentalDetector.kt) · [LocalHistoryStore.kt](../clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/LocalHistoryStore.kt) |
| Bác sĩ đọc ảnh thật và chạy lại model | [local-review.tsx](../web-demo/src/local-review.tsx) · [threshold-review.tsx](../web-demo/src/threshold-review.tsx) · [Kiểm tra ngưỡng của năm model](../clinic-system/android-app/build_review_manifest.py) |
| Duyệt ảnh mẫu, lễ tân, quản lý và lịch | [review.tsx](../web-demo/src/review.tsx) · [staff.tsx](../web-demo/src/staff.tsx) · [schedule.tsx](../web-demo/src/schedule.tsx) |
| Chat, khóa và bộ nhớ | [chat-sheet.tsx](../web-demo/src/chat-sheet.tsx) · [GeminiChat.kt](../clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/GeminiChat.kt) |
| Truy xuất, xếp hạng, đọc tài liệu | [chat-evidence.ts](../web-demo/src/chat-evidence.ts) · [dental-library.ts](../web-demo/src/dental-library.ts) · [evidence-panel.tsx](../web-demo/src/evidence-panel.tsx) · [evidence-reader.tsx](../web-demo/src/evidence-reader.tsx) |
| Cài đặt và kiểm thử | [Hướng dẫn Android](../clinic-system/android-app/README.md) · [Kiểm thử luồng phòng khám](../web-demo/tests/demo.test.ts) · [Kiểm thử hội thoại và nguồn](../web-demo/tests/chat.test.ts) · [Trạng thái kiểm thử](../docs/STATUS.md) |

Tài liệu mô tả chức năng theo mã nguồn hiện tại. Các thao tác kiểm tra ngưỡng đã được thử trên giả lập Android 15. Chưa có kết quả xác minh toàn bộ các luồng trên cùng một điện thoại thật. Không dùng số liệu từ hồ sơ mẫu để báo cáo hiệu quả lâm sàng.
