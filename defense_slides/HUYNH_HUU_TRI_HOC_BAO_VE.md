# Huỳnh Hữu Trí · Sổ tay bảo vệ DentalSelfie

**Nhóm E11 · Bản tiếng Việt 90 slide · Demo ở slide 17**

[Mở PowerPoint](output/E11_Intro_IC2IT_2027.pptx) · [Demo](#demo) · [Chen chúc](#crowding) · [Khe thưa](#spacing) · [Phản biện](#qa) · [Tự kiểm tra](#quiz)

## Nếu chỉ còn 5 phút trước khi lên trình bày

Đọc thành tiếng đoạn này, sau đó tự vẽ lại hai nhánh M1 và M2.

> Em phụ trách hai vấn đề về cách sắp xếp răng. Với chen chúc, điều cần nhìn là quan hệ giữa nhiều răng. Em giữ cả cụm răng và thay đổi kích thước ảnh giữa các lô huấn luyện. Mô hình nhóm chọn đạt 70,53% AP50 trên 1.357 ảnh GigiKita.
>
> Với khe thưa, khó khăn lại nằm ở vài pixel giữa hai răng. Em cho mạng học đường viền răng trước, rồi chuyển phần đã học sang mô hình tìm khe. Bước này giúp các dự đoán chính xác hơn nhưng bỏ sót nhiều khe hơn. Nhóm tiếp tục thay cách tính lỗi vị trí khi huấn luyện. Ở các bộ trọng số được chọn, Recall tăng từ 53,02% lên 59,53%, còn AP50 đạt 60,68%. Khi đưa lên điện thoại, nhóm vẫn chỉ cần một mô hình để tìm khe thưa.
>
> Các kết quả này đến từ tập đánh giá dùng trong quá trình phát triển. Mục đích của ứng dụng là chỉ ra vùng để người dùng trao đổi với nha sĩ.

| Khi quên số | Nhớ câu trả lời này |
|---|---|
| Chen chúc | **67,26 → 70,53** là cả quá trình. Riêng đa tỉ lệ ở cùng 640 px là **68,31 → 69,80**. |
| Khe thưa | **52,64 → 57,09 → 60,68** lần lượt là COCO, chuyển giao từ phân đoạn, thêm NWD. |
| Đóng góp của phần loss | So **M2 với M1**. AP50 **+3,59**, AP50–95 **+1,87**, Recall **+6,51** điểm phần trăm. |
| Vì sao bỏ bản 62,29? | Recall giảm **1,86** điểm, vượt mức nhóm chấp nhận **1,50** điểm. |
| Vì sao chưa kết luận là dùng tốt ngoài đời? | Validation đã dùng để chọn mô hình. Chưa có đánh giá độc lập trên ảnh từ người dùng mới. |

## Đường đi của bài nói

| Slide | Ai nói | Việc cần làm |
|---|---|---|
| 1–16 | Trí dẫn mở đầu theo phương án gợi ý | Đặt vấn đề, cho thấy hai chế độ và luồng phòng khám. Dành thao tác thật cho slide 17. |
| 17 | **Trí** | Demo ngay sau màn hình quản lý. |
| 18–29 | Trí dẫn phần chung theo phương án gợi ý | Giới thiệu bản thảo, nguồn ảnh, quy tắc gán nhãn rồi chuyển cho Việt Anh. |
| 30–46 | Việt Anh | YOLO, sâu răng và cao răng. |
| 47–53 | Trí Tài | Nướu. Đợi Tài kết thúc ở kết quả MIO để nhận lời. |
| 54–65 | **Trí** | Trình bày hai nhãn chỉnh nha. Đây là phần cần học kỹ nhất. |
| 66–71 và 72–81 | Việt Anh rồi Trí Tài | Android, tối ưu mô hình và RAG. |
| 82–90 | **Trí** | Nối các phần, tổng hợp kết quả, giới hạn và kết luận. |

Các trang phân cách chỉ cần một câu nối. Nếu nhóm đã phân công người khác nói phần chung, Trí có thể bắt đầu thẳng ở slide 17 và trở lại ở slide 54.

## 1. Mở đầu và giới thiệu ứng dụng · Slide 1–16

**Slide 1–3.** Chỉ vào nút *Start photo check*.

> Kính thưa quý thầy cô, em là Huỳnh Hữu Trí, đại diện nhóm E11 gồm em, Nguyễn Việt Anh và Đinh Trí Tài. Đồ án DentalSelfie do thầy TS. Nguyễn Minh Tuấn hướng dẫn. Nhóm em bắt đầu từ một tình huống rất đơn giản. Khi tự chụp răng và thấy một vùng bất thường, người dùng thường khó mô tả chính xác chỗ mình muốn hỏi. Nhóm em muốn người dùng và bác sĩ có thể cùng nhìn và trao đổi trên chính vùng đó.

| Slide | Chỉ vào đâu | Lời nói gợi ý |
|---|---|---|
| 4 | Dental health | “Một lần chụp, ứng dụng kiểm tra ba nhóm dấu hiệu gồm sâu răng, cao răng và vùng nướu cần xem lại. Người dùng chưa cần biết tên vấn đề mình gặp.” |
| 5 | Smile alignment | “Nếu quan tâm đến vị trí răng, người dùng chuyển sang thẩm mỹ. Ứng dụng tìm vùng chen chúc và khe thưa nhìn thấy trong ảnh.” |
| 6–7 | Khung đang chọn và ô hỏi | “Khi đã chọn một vùng, người dùng có thể hỏi về vùng đó. Điểm trên khung là điểm của mô hình phát hiện.” |
| 8–10 | Evidence và PDF | “Nhóm biên soạn 33 đoạn Anh–Việt từ 14 nguồn. Với câu hỏi ‘Sâu răng có cần trám?’, hệ thống tìm đoạn liên quan và cho phép mở nguồn để đối chiếu. Bạn Tài sẽ giải thích thuật toán ở phần sau.” |
| 11–13 | Saved và AI review | “Saved giữ kết quả gốc. AI review cho phép bác sĩ chạy lại một nhãn và xem thêm các vùng có điểm thấp. Thay ngưỡng hiển thị không thay đổi trọng số.” |
| 14–16 | Lịch hẹn và hàng đợi | “Chia sẻ một ảnh để xin ý kiến và đặt lịch là hai thao tác riêng. Lễ tân đề xuất giờ, bệnh nhân xác nhận, bác sĩ xem lịch, quản lý theo dõi hàng đợi. Em xin chuyển sang thao tác thật.” |

<a id="demo"></a>
## 2. Demo trực tiếp · Slide 17

**Tập trước một lượt với đúng APK và ảnh được phép trình diễn.** Mở sẵn ảnh trong thư viện. Kiểm tra quyền camera, khả năng chuyển vai và một khung giờ trống. Dùng ảnh mẫu không chứa thông tin cá nhân nếu định hỏi LLM. Lượt đầu có thể gửi ảnh ra ngoài thiết bị.

| Thứ tự | Thao tác | Lời nói trong lúc bấm |
|---|---|---|
| 1 | Tắt mạng → Patient → Start photo check → Dental health → chọn ảnh | “Em tắt mạng trước để thầy cô thấy phần phát hiện vùng chạy trên thiết bị.” |
| 2 | Chạm khung → Photo history | “Em có thể chọn riêng một vùng. Ứng dụng tự lưu ảnh và kết quả để mở lại.” |
| 3 | Share with dentist → nhập câu hỏi có số vùng → xác nhận | “Em muốn bác sĩ xem đúng vùng này. Bước chia sẻ chưa tạo lịch khám.” |
| 4 | Đổi sang Dentist → Shared for review → Saved | “Đây là kết quả mà bệnh nhân đã xem. Em đang đổi vai trên cùng một máy.” |
| 5 | AI review → Caries → hạ ngưỡng → Default → Saved | “Thanh này lọc các ứng viên của lần chạy lại. Hạ ngưỡng có thể làm hiện thêm khung, kể cả khung báo nhầm.” |
| 6 | Nếu còn thời gian, mở Smile alignment với ảnh chính diện | “Bây giờ máy chỉ chạy hai mô hình về vị trí răng.” |
| 7 | Bật mạng khi được phép → hỏi về vùng → View evidence → mở PDF | “Khâu truy xuất chạy cục bộ. LLM cần mạng để soạn câu trả lời mới. Em mở đúng đoạn được trích để kiểm tra.” |
| 8 | Patient → Book a visit → nhớ mã DS → Reception đề xuất giờ → Patient xác nhận trong Appointments | “Bệnh nhân và lễ tân cùng theo dõi một lịch hẹn. Bản demo hiện dùng chung dữ liệu cục bộ.” |

**Nếu chỉ có một phút**, làm bước 1–5. Đừng chờ mạng để hoàn tất phần quan trọng nhất.

- **Không thấy khung mới khi giảm ngưỡng.** Nói “Ảnh này không có thêm ứng viên trong khoảng điểm vừa mở.” Chuyển sang tình huống đã ghi nhận trên slide 87 nếu cần.
- **Không có mạng hoặc LLM không trả lời.** Mở thư viện PDF ngoại tuyến và nói rõ đây là tài liệu đã đóng gói. Không gọi nội dung lưu sẵn là câu trả lời vừa sinh.
- **Không tìm thấy ảnh ở vai bác sĩ.** Kiểm tra đã xác nhận chia sẻ và đang ở *Shared for review*. Ảnh lưu riêng chưa tự chuyển thành yêu cầu tư vấn.

**Câu chuyển từ demo sang nghiên cứu**

> Vừa rồi thầy cô thấy mỗi vùng trên ảnh chỉ là một khung chữ nhật. Với một vùng lớn, lệch vài pixel có thể khó nhận ra. Nhưng với khoảng rất hẹp giữa hai răng thì sao? Đây là câu hỏi nhóm em chọn để nghiên cứu sâu hơn.

## 3. Giới thiệu bản thảo · Slide 18–20

**Slide 19.** Vẽ hai khung bằng tay hoặc chỉ vào hình. Giả sử hai khung có cùng chiều cao, cùng kích thước và chỉ lệch ngang 4 pixel.

| Chiều rộng | Phần giao | Phần hợp | IoU | Với ngưỡng 0,50 |
|---|---:|---:|---:|---|
| 16 px | 12 | 20 | 12 / 20 = 0,60 | Đạt về vị trí |
| 8 px | 4 | 12 | 4 / 12 ≈ 0,33 | Trượt về vị trí |

> Hai ví dụ sai cùng một khoảng theo pixel, nhưng khung hẹp mất một nửa phần chồng lấp. Vì vậy nhóm giữ cách đo độ khớp khung và bổ sung một thành phần đo khoảng cách tâm cùng kích thước. Nhóm xác định thang đo từ chính các khung huấn luyện.

**Slide 20.** Chỉ vào Recall trước, rồi chỉ sơ đồ trên điện thoại.

> Khi giữ nguyên mô hình và khởi tạo, thay đổi cách tính lỗi giúp Recall của hai bộ trọng số được chọn tăng từ 53,02% lên 59,53%. Precision gần như giữ nguyên. Phép tính mới chỉ dùng lúc huấn luyện, nên trên điện thoại em vẫn chạy cùng kiến trúc YOLO26s. Em sẽ giải thích cách nhóm làm đối chứng ở phần khe thưa.

Đây là **bản thảo nghiên cứu**. Hình IC2IT 2027 là thông báo mời gửi bài. Chỉ nói về tình trạng tiếp nhận nếu nhóm có xác nhận. Giữ phần này ngắn để tránh kể lại toàn bộ slide 60–65.

## 4. Dữ liệu · Slide 21–29

> Nhóm em dùng nhiều nguồn vì mỗi nguồn định nghĩa một vùng cần tìm khác nhau. Trước khi huấn luyện, nhóm kiểm tra nhãn, đưa khung về cùng định dạng và kiểm tra ảnh trùng giữa các tập.

| Slide | Nguồn | Train, ảnh / khung | Validation, ảnh / khung | Một ý cần giải thích |
|---|---|---:|---:|---|
| 22 | Sâu răng · Zenodo D1 | 1.522 / 4.651 | 327 / 1.054 | Đổi vùng LabelMe thành hình chữ nhật. Một ảnh có thể có nhiều tổn thương. |
| 23 | Nướu · Mendeley D2 | 747 / 8.759 | 160 / 1.871 | Đây là số khung sau khi bỏ mức không biểu hiện theo bảng chuẩn bị dữ liệu. MIO bổ sung ảnh khỏe, tính riêng. |
| 24 | Cao răng · Oral Hygiene, Singh868, Dental App, GigiKita | 287 / 1.344 | Cận 127 / 127, toàn khung 26 / 291 | 127 ảnh cận chỉ tương ứng 12 nhóm ảnh. Hai tập đánh giá có thể chồng lấn nên báo cáo riêng. |
| 25 | Chen chúc · GigiKita và FIPDZ | 5.783 / 4.616 | 1.357 / 1.093 | FIPDZ chỉ bổ sung train. 571 ảnh validation có ít nhất một khung đích. |
| 26 | Khe thưa · Dental v1 | 15.030 / 8.223 | 477 / 215 | Chỉ 150 ảnh validation có khung. Nhãn gồm khe ở nhiều vị trí, rộng hơn khe giữa hai răng cửa. |

**Slide 27–28.** Chỉ vào hai dòng nướu và khe thưa. “D2 có khung nướu trên 160/160 ảnh, trong khi chỉ 150/477 ảnh có khung khe thưa. Vì vậy mỗi mô hình gặp một bài kiểm tra khác nhau. Ảnh không có khung đích cũng có thể có vấn đề khác.”

**Slide 29.** Một dòng YOLO có dạng `class x_center y_center width height`. Bốn tọa độ được chia cho chiều rộng hoặc chiều cao ảnh. Ví dụ `0 0.5 0.5 0.2 0.1` trên ảnh 1.000 × 600 cho tâm (500, 300), khung rộng 200 và cao 60 px. Mã 0 phụ thuộc bộ nhãn đang học.

**Chuyển cho Việt Anh.** “Đến đây, nhóm đã có ảnh và tọa độ tham chiếu. Để giải thích mô hình học được gì từ các khung đó, em xin mời bạn Nguyễn Việt Anh trình bày qua hai bài toán sâu răng và cao răng.”

<a id="crowding"></a>
## 5. Phần chuyên môn của Trí · Răng chen chúc · Slide 54–58

**Nhận lời từ Trí Tài.** “Cảm ơn Tài. Với nướu, nhóm vừa xem mô mềm dọc chân răng. Sang chỉnh nha, câu hỏi của em là một răng đang nằm như thế nào so với các răng bên cạnh.”

### Slide 55 · Vì sao nhìn cả cụm răng?

> Nếu em cắt riêng một chiếc răng, thầy cô thấy được hình dạng chiếc răng ấy nhưng rất khó biết nó chồng lên răng kế bên như thế nào. Vì vậy em giữ bối cảnh cả cụm. Em bắt đầu bằng YOLO11s trên GigiKita, sau đó đổi mô hình và bổ sung ảnh cho train.

| Thí nghiệm | Ảnh train | AP50 | AP50–95 |
|---|---:|---:|---:|
| YOLO11s | 5.516 | 67,26% | 31,24% |
| YOLO26s | 5.516 | 68,75% | 31,33% |
| YOLO26s thêm 267 ảnh FIPDZ | 5.783 | 69,76% | 32,76% |

Đổi kiến trúc tăng 1,49 điểm AP50, thêm dữ liệu tăng tiếp 1,01 điểm. Precision lại giảm từ 71,04% còn 68,46% khi thêm FIPDZ. Vì thế nhóm thử thay đổi cách học kích thước ảnh.

**Nếu hỏi ảnh trùng.** GigiKita có nhiều cảnh lặp. Nhóm dùng pHash để tìm ảnh gần giống, ORB để so các điểm đặc trưng cục bộ rồi gom cảnh trước khi chia. Đã loại 265 ảnh lặp và 5 nhóm nhãn mâu thuẫn. Tập FIPDZ có kết quả 72,57% nhưng 78/147 ảnh có nguy cơ trùng train. Nhóm giữ tập GigiKita 1.357 ảnh làm mốc. Mã nhóm ảnh chưa chứng minh độc lập theo bệnh nhân.

### Slide 56 · Tại sao lại thấy 68,31% sau 69,76%?

> Em mở một cặp thí nghiệm mới để chỉ thay đổi đúng yếu tố cần kiểm tra. Hai bản cùng nạp trọng số YOLO26s từ COCO, học 35 epoch trên 5.783 ảnh. Một bản luôn học với đầu vào 640 px. Bản kia thay đổi kích thước giữa các lô ảnh. Sau đó em đánh giá cả hai cùng ở 640 px.

COCO cung cấp trọng số khởi tạo chung. Khi đổi từ YOLO11s sang YOLO26s, nhóm nạp bộ trọng số của kiến trúc mới. Không có bước chép tham số YOLO11s sang YOLO26s. Notebook 16.54 đặt `multi_scale` lần lượt bằng 0 và 0,25.

### Slide 57 · Đọc bản đồ đặc trưng

| Ảnh ban đầu | Khi thu nhỏ còn một nửa và đệm nền |
|---|---|
| ![Ba khung ở ảnh gốc](code/intro20/assets/probes/crowding_boxes.png) | ![Một khung khi thu nhỏ cảnh](code/intro20/assets/probes/crowding_altered.png) |

> Cùng một cụm răng, khi em thu nhỏ cảnh thì số khung từ ba còn một. Ví dụ này gợi ý mô hình nhạy với kích thước và nền. Để hiểu điều đó, em nhìn vào hai tầng đặc trưng.

- **P3** có bước lưới 8 px. Đầu vào 576 tạo lưới 72 × 72. Một vùng rộng 64 px trải qua khoảng 8 bước lưới.
- **P5** có bước lưới 32 px. Lưới 18 × 18 cho cùng vùng đó khoảng 2 bước. Mỗi ô có thể nhận thông tin từ vùng ảnh rộng hơn bước lưới.
- **Neck** kết hợp thông tin nhiều mức. **Head** dự đoán vị trí và điểm. Nhóm không lập trình một tầng riêng để đo góc nghiêng. Vùng sáng trên hình là mức kích hoạt tổng hợp, chưa cho biết chắc mô hình dựa vào dấu hiệu nào.

### Slide 58 · Tách hiệu quả lúc học và lúc chạy

| Huấn luyện | Đánh giá | AP50 | AP50–95 | Cách đọc |
|---|---:|---:|---:|---|
| Cố định | 640 | 68,31% | 32,04% | Đối chứng mới |
| Đa tỉ lệ | 640 | 69,80% | 32,92% | Riêng cách học tăng 1,49 điểm AP50 |
| Cùng trọng số đa tỉ lệ | 576 | **70,53%** | 32,55% | Đổi đầu vào tăng thêm 0,73 điểm AP50 |

> Nhóm chọn 576 vì AP50 tốt hơn trên tập này và đầu vào ít hơn 19% số pixel. Đổi lại, AP50–95 giảm 0,37 điểm so với bản đa tỉ lệ ở 640. Nếu ưu tiên khung thật sát, bản 640 vẫn đáng cân nhắc.

Phép tính nhanh là `1 − (576/640)² = 19%`. Không suy ra ứng dụng nhanh hơn 19% hoặc giảm 19% tổng RAM.

<a id="spacing"></a>
## 6. Phần chuyên môn của Trí · Khe thưa · Slide 59–65

**Slide 59.** “Lúc nãy em cần nhìn cả cụm răng. Bây giờ mục tiêu lại là một dải rất hẹp nằm giữa hai răng. Em thử tách vấn đề thành hai câu hỏi. Mạng có nhận ra ranh giới răng không? Và khi dự đoán lệch vài pixel, nên phạt sai số đó thế nào?”

### Slide 60 · Học ranh giới trước khi tìm khe

![Hai hàng ảnh so sánh mặt nạ răng 11 và 21 của IOP-Compass với khung khe thưa của Dental v1](../report/figure/IOP_Dental_compare.png)

**Cách chỉ hình khi nói.** Đọc từng hàng từ trái sang phải. Cột trái là ảnh gốc đã cắt phóng to. Cột phải là cùng ảnh sau khi vẽ nhãn tham chiếu. Hai hàng dùng hai ảnh khác nhau.

| Hàng | Chỉ trên hình | Lời nói gợi ý |
|---|---|---|
| Trên · IOP-Compass | Răng 11 màu xanh ngọc, răng 21 màu vàng | “Em dùng đường viền của hai chiếc răng để dạy mạng nhận biết những pixel nào thuộc từng răng.” |
| Dưới · Dental v1 | Khung xanh lá giữa hai răng | “Sang nhiệm vụ chính, em muốn mô hình khoanh đúng khoảng trống này. Nhãn cần học bây giờ là một khung chữ nhật.” |

**Chuyển sang slide 61.** “Hai ảnh này không cần ghép thành một cặp. Thứ em chuyển từ mạng phân đoạn sang mạng phát hiện là các trọng số và trạng thái tương thích. Vậy 468 tensor đó nằm ở đâu?”

**Khi thầy hỏi đây có phải kết quả AI không**, trả lời “Đây là nhãn tham chiếu được vẽ lại bằng Python để minh họa hai nhiệm vụ huấn luyện. Kết quả của mô hình được đánh giá riêng trên 477 ảnh Dental v1.”

> Ở lần đầu, em tinh chỉnh YOLO26s từ COCO trên Dental v1 và đạt 52,64% AP50. Em đặt giả thuyết nếu mạng đã học đường viền của hai răng cửa thì nó có thể định vị khoảng trống giữa hai răng tốt hơn. Vì thế em dùng thêm IOP-Compass.

**Phân đoạn** đánh dấu những pixel thuộc từng răng. **Phát hiện** trả về khung chữ nhật quanh khe. IOP-Compass cung cấp mặt nạ hai răng cửa giữa hàm trên, ký hiệu FDI 11 và 21. Dental v1 cung cấp khung khe thưa. Nhóm không tự tạo nhãn khe bằng cách coi mọi khoảng trống giữa hai mặt nạ là khe thưa.

### Slide 61–62 · Giải thích được 468 tensor và vẽ đúng hai nhánh

```mermaid
flowchart TD
    A["YOLO26s phát hiện từ COCO"] --> B["M0 · Học trực tiếp trên Dental v1 bằng CIoU"]
    A --> E["YOLO26s nhận phần trọng số tương thích"]
    C["YOLO26s-seg từ COCO"] --> D["Học mặt nạ răng 11 và 21 trên IOP-Compass"]
    D -->|"468 tensor ở backbone và neck"| E
    E --> F["M1 · Dental v1 với CIoU"]
    E --> G["M2 · Dental v1 với CIoU và NWD"]
    G --> H["Xuất detector khe thưa sang ONNX"]
```

> Tensor là một mảng số. Chẳng hạn, một tensor có thể chứa trọng số của nhiều bộ lọc tích chập. Em tạo một mạng phát hiện, kiểm tra tên và kích thước các mảng ở phần trích xuất và kết hợp đặc trưng. Có 468 mục tương thích, gồm trọng số và trạng thái. Em nạp những mục đó vào mạng phát hiện và giữ đầu ra dành cho phát hiện. Đầu tạo mặt nạ chỉ phục vụ giai đoạn trước.

**Điểm hay bị hỏi.** 468 là số mục tương thích, không phải số lớp hoặc số tham số đơn lẻ. M1 và M2 xuất phát từ cùng bộ khởi tạo đã học hình răng. M2 không học tiếp từ kết quả M1. Khi chạy trên máy, không phải nạp thêm mạng phân đoạn.

### Slide 63 · Hai ví dụ 4 pixel có gì khác nhau?

| Slide 19 | Slide 63 |
|---|---|
| Giữ nguyên ảnh, giả lập hai khung lệch nhau để tính IoU bằng tay. | Dịch cả ảnh sang phải 4 px trước khi đổi kích thước rồi chạy lại detector. |
| Chứng minh phép đo phụ thuộc chiều rộng khung. | Một ảnh ở ngưỡng 0,25 cho 1 khung trước dịch và 3 khung sau dịch. Cần đối chiếu nhãn mới biết khung nào đúng. |

![Ba tình huống khe thưa với khung gốc, CIoU và CIoU kết hợp NWD](code/intro20/assets/tri/paired.png)

Hình dùng ở slide 65 và 88. Đọc từng hàng từ trái sang phải, lần lượt là nhãn tham chiếu, CIoU và bản kết hợp. Hàng đầu chỉ bản kết hợp tìm đúng, hàng giữa chỉ CIoU tìm đúng, hàng cuối cả hai bỏ sót. Đây là các ca minh họa, không dùng ba ảnh để tính tỷ lệ thắng.

### Slide 64 · Hiểu hàm mất mát bằng một phép tính

**Loss** là đại lượng mô hình cố giảm trong quá trình học. Khi có khung dự đoán và khung tham chiếu, nhóm muốn hướng việc điều chỉnh trọng số về vị trí phù hợp hơn.

| Thành phần | Cách hiểu bằng lời |
|---|---|
| IoU | Diện tích giao chia diện tích hợp của hai khung. |
| CIoU · Complete IoU | Xét độ chồng lấp, khoảng cách giữa hai tâm so với đường chéo khung bao và khác biệt về tỉ lệ hai cạnh. |
| NWD · Normalized Wasserstein Distance | Biểu diễn mỗi khung bằng tâm và độ trải theo hai trục. Đo chênh lệch bằng pixel rồi chuẩn hóa theo kích thước điển hình trong tập train. |

Nếu thầy yêu cầu viết công thức, dùng ba dòng sau. Ký hiệu Δ là chênh lệch giữa khung dự đoán và tham chiếu.

```text
d = √(Δx² + Δy² + Δw²/4 + Δh²/4)
L_NWD = 1 − exp(−d / C)
L_kết_hợp = 0,5 × L_CIoU + 0,5 × L_NWD
```

- Nhóm lấy căn diện tích của từng khung rồi tính trung vị trên **8.223 khung train**. Kết quả `C = median(√(w × h)) ≈ 17,79 px`. Đây là thang khoảng cách, khác độ rộng trung vị khoảng 15,6 px trên validation.
- Hai khung cùng kích thước, lệch ngang 4 px thì `d = 4`. Phần mất mát NWD bằng `1 − exp(−4 / 17,79) ≈ 0,201` cho cả hai ví dụ ở slide 19. Phần CIoU vẫn phân biệt mức chồng lấp.
- Tỉ lệ 50/50 chỉ áp dụng cho **thành phần định vị đang thử nghiệm**. Nhóm giữ nguyên cách gán mẫu, phần phân loại và thành phần L1. Khi đánh giá, nhóm vẫn dùng IoU chuẩn để so sánh hai mô hình.

| Phương án | Precision | Recall | AP50 | AP50–95 |
|---|---:|---:|---:|---:|
| M0 · COCO trực tiếp | 55,76% | 55,81% | 52,64% | 22,40% |
| M1 · Chuyển giao và CIoU | 66,14% | 53,02% | 57,09% | 22,42% |
| M2 · Cùng khởi tạo, thêm NWD | 66,34% | 59,53% | **60,68%** | **24,29%** |
| M2 trừ M1, điểm phần trăm | +0,20 | **+6,51** | **+3,59** | **+1,87** |

> Bước chuyển giao làm Precision tăng 10,38 điểm nhưng Recall giảm 2,79 điểm. Điều đó khiến em muốn giữ cách khởi tạo này và thay cách phạt sai lệch vị trí. Khi so hai bộ trọng số được chọn, Recall tăng 6,51 điểm, còn Precision gần như giữ nguyên. Toàn bộ quá trình từ M0 đến M2 tăng 8,04 điểm AP50.

**Nếu bị hỏi về tính công bằng.** Hai nhánh M1 và M2 dùng cùng dữ liệu, khởi tạo, seed 42, ảnh 640, batch 16, AdamW, tốc độ học ban đầu 0,001, ngân sách 60 epoch, dừng sớm sau 10 epoch không cải thiện. Mỗi nhánh chạy trên một T4. Hai lần chạy kết thúc sau 36 và 59 epoch. Số epoch đã chạy không nhất thiết là epoch tạo ra tệp tốt nhất.

> Khi cùng nhìn log ở epoch 36, AP50 của bản kết hợp vẫn cao hơn, 59,18% so với 56,83%. Nhưng Recall lại thấp hơn, 56,28% so với 58,85%. Vì vậy em chỉ khẳng định mức tăng Recall ở các bộ trọng số được chọn. Muốn kết luận ổn định hơn cần lặp nhiều seed và khóa ngưỡng trên tập độc lập.

### Slide 65 · Vì sao không chọn AP50 cao nhất?

> Em thử thêm 536 ảnh cắt quanh khe từ GHQWDO v2 vào train. AP50 đạt 62,29%, nhưng Recall từ 59,53% xuống 57,67%. Trước khi thử, nhóm chỉ chấp nhận giảm tối đa 1,50 điểm. Mức giảm 1,86 điểm vượt giới hạn 0,36 điểm. Vì vậy nhóm giữ bản 60,68%.

Nếu hỏi sâu, 572 ảnh ứng viên trừ 13 ảnh có mục tiêu bị cắt dở và 23 ảnh bị loại sau kiểm tra trùng còn 536. Thí nghiệm thay cả nguồn và cách đóng khung, nên chưa tách riêng tác dụng của việc crop. Bản đối chứng chạy lại cho cùng chỉ số với M2 nhưng mã băm trọng số khác. Không gọi hai tệp đó là cùng một tệp.

**Chuyển cho Việt Anh.** “Đến đây nhóm đã chọn được năm mô hình. Câu hỏi tiếp theo là cách đưa chúng lên điện thoại mà vẫn giữ được vị trí khung dự đoán. Em xin mời Việt Anh trình bày phần triển khai Android.”

## 7. Trở lại để kết luận · Slide 82–90

**Nhận lời sau phần RAG.** “Cảm ơn Tài. Em xin ghép lại những gì thầy cô đã thấy trong phần demo với các kết quả vừa trình bày.”

| Slide | Lời thoại chính |
|---|---|
| 82–83 | “Từ một ảnh, bệnh nhân chọn mục kiểm tra. Máy chạy ba hoặc hai mô hình, lưu kết quả rồi cho phép hỏi trợ lý hoặc chia sẻ với bác sĩ. Hai lựa chọn này độc lập.” |
| 84 | “Ảnh 1.280 × 960 thu còn 640 × 480. Thêm 80 px trên và dưới để đủ 640 × 640. Khi vẽ lại, em trừ đệm rồi chia cho 0,5. Điểm (400, 240) trên đầu vào ví dụ trở về (800, 320) trên ảnh gốc.” |
| 85 | “Xin thầy cô so hai cột trong từng cặp. Trong năm cặp đang hiển thị, khe thưa tăng nhiều nhất với 8,04 điểm AP50. Cặp cao răng ở đây chỉ xét ảnh cận.” |
| 86 | “Mỗi hàng dùng một tập riêng. Đáng chú ý nhất là cùng mô hình cao răng đạt 81,11% trên ảnh cận nhưng chỉ 52,26% trên ảnh toàn khung. Hai nguồn cũng khác nhau nên chưa thể quy hết cho góc chụp.” |
| 87 | “Ở ví dụ giả lập, khi ngưỡng từ 25% xuống 7%, R1 vẫn giữ 87,3%. R2 có điểm 11,8% nên mới hiện ra. Thao tác này cho bác sĩ thêm một vùng để xem lại.” |
| 88 | “Ảnh cuối cho thấy cả hai mô hình đều bỏ sót khe. Ở chiều ngược lại, bản nướu cân bằng vẫn báo trên 31/47 ảnh MIO được nguồn gán khỏe ở ngưỡng 25%. Nhóm chưa xem khung là kết luận lâm sàng.” |
| 89 | “Nhóm đã kết nối năm mô hình với ứng dụng Android, kho hỏi đáp có nguồn và quy trình xem lại ảnh. Ưu tiên tiếp theo là kiểm tra trên người dùng mới với nha sĩ, đồng thời đo độ trễ và RAM trên điện thoại thật.” |
| 90 | “Em xin kết thúc phần trình bày của nhóm E11. Chúng em cảm ơn quý thầy cô đã lắng nghe và xin nhận câu hỏi.” |

### Bảng tra nhanh khi hội đồng chỉ vào slide 86

| Nhãn | Mô hình chọn | Tập đánh giá | AP50 | AP50–95 |
|---|---|---|---:|---:|
| Sâu răng | YOLO26n | 327 ảnh D1 | 94,12% | 73,01% |
| Cao răng | YOLO26s | 127 ảnh cận | 81,11% | 33,80% |
| Cao răng | Cùng trọng số | 26 ảnh toàn khung | 52,26% | 24,93% |
| Vùng nướu | YOLOv8n cân bằng | 160 ảnh D2 | 96,00% | 56,22% |
| Chen chúc | YOLO26s đa tỉ lệ | 1.357 ảnh GigiKita | 70,53% | 32,55% |
| Khe thưa | YOLO26s với CIoU và NWD | 477 ảnh Dental v1 | 60,68% | 24,29% |

<a id="qa"></a>
## 8. Phản biện nhanh

**“70,53% nghĩa là đúng 70 trên 100 ảnh?”**  
Không. AP50 tổng hợp quan hệ giữa Precision và Recall khi quét nhiều ngưỡng điểm. Tại IoU 0,50, mỗi dự đoán hợp lệ cần ghép đúng một khung tham chiếu chưa ghép. Một ảnh có thể có nhiều khung. Vì vậy không thể đổi AP50 thành tỷ lệ ảnh đúng.

**“Giải thích Precision, Recall và F1 bằng một ví dụ.”**  
Giả sử có 10 khe thật, máy báo 8 khung, 6 khung đúng. Precision bằng 6/8 = 75%. Recall bằng 6/10 = 60%. F1 là trung bình điều hòa, bằng 2 × 0,75 × 0,60 / (0,75 + 0,60) ≈ 66,67%. Đây là ví dụ tính tay. Một điểm như vậy chưa đủ để tính AP.

**“AP50–95 có phải khoảng tin cậy?”**  
Không. Tính AP ở 10 ngưỡng IoU 0,50, 0,55, …, 0,95 rồi lấy trung bình. Khe rất hẹp khiến sai vài pixel đã làm IoU giảm nhanh. Muốn xác định nguyên nhân theo kích thước cần đánh giá tách nhóm độ rộng. Với detector một lớp, mAP theo lớp chính là AP của lớp đó.

**“Ngưỡng nào là 0,25, ngưỡng nào là 0,50?”**  
0,25 là ví dụ ngưỡng **điểm mô hình** để hiện khung. 0,50 trong AP50 là ngưỡng **IoU** để xét độ khớp giữa dự đoán và nhãn khi đánh giá. Bảng Precision và Recall của paper lấy tại ngưỡng F1 tốt nhất riêng cho từng nhánh. Không lấy các số đó làm hiệu năng ở ngưỡng cố định trong app.

**“Vì sao YOLO26s thay cho YOLO11s?”**  
Nhóm thử cả hai với bộ trọng số COCO tương ứng trên cùng dữ liệu GigiKita. Kết quả AP50 từ 67,26% lên 68,75% là lý do thực nghiệm để đi tiếp. Không có đối chứng tháo từng khối kiến trúc để gán mức tăng cho một tầng cụ thể.

**“Làm sao biết mạng học quan hệ không gian?”**  
Các khung mục tiêu, bối cảnh ảnh và kiến trúc đa tỉ lệ tạo điều kiện để mạng khai thác quan hệ đó. Bản đồ kích hoạt và phép thu nhỏ chỉ minh họa độ nhạy. Muốn chứng minh cơ chế cần thử che răng lân cận, giữ nguyên răng trung tâm và đo trên nhiều ảnh có đối chứng.

**“Điểm mới do nhóm làm là gì?”**  
Nhóm nhận ra sai lệch vài pixel có tác động mạnh với khe hẹp, chuyển đặc trưng từ mặt nạ răng, hiệu chỉnh C từ tập train và so sánh hai cách tính loss trên cùng khởi tạo. CIoU và NWD đã có trong nghiên cứu trước. Đóng góp của nhóm nằm ở cách áp dụng, đối chứng và kiểm tra giới hạn trên dữ liệu nha khoa.

**“Có lựa ảnh đẹp để báo cáo không?”**  
Nhóm dùng toàn bộ 477 ảnh của tập chính đã cố định cho khe thưa, gồm 150 ảnh có khung. Bốn ảnh gần trùng bị loại khỏi train. Tập phụ 473 ảnh nằm trong tập chính, cho AP50 56,81% và 60,33% ở M1 và M2. Đây là kiểm tra độ nhạy, chưa phải tập độc lập. Nhóm đã dùng validation nhiều lần nên có rủi ro chọn mô hình quá phù hợp tập này.

**“Vì sao dùng năm mô hình thay vì một mô hình năm lớp?”**  
Nhiều nguồn chỉ gán nhãn một vấn đề. Nếu ghép trực tiếp, một vùng có cao răng trong bộ chỉ đánh dấu sâu răng có thể bị xử lý như nền. Tách mô hình giúp giữ quy tắc nhãn, kích thước và ngưỡng riêng. Đổi lại, app phải chạy nhiều lượt. Muốn so sánh công bằng với mô hình chung cần bộ ảnh gán đủ lớp hoặc phương pháp xử lý nhãn thiếu.

**“Dùng NWD có khiến điện thoại nặng hơn không?”**  
NWD cần khung tham chiếu lúc học. Khi dự đoán, mạng chỉ nhận ảnh. Không thêm nhánh NWD hoặc mạng phân đoạn vào đồ thị suy luận. Nhóm chưa đo đối chứng điện năng và thời gian trên ARM64 nên không khẳng định hai bản tốn pin hoặc thời gian giống hệt nhau.

**“Tại sao APK vẫn dùng FP32?”**  
INT8 thu nhỏ tổng năm tệp từ 136,49 MB còn 37,39 MB, nhưng 4/5 mô hình chậm hơn trên CPU máy phát triển và 7/25 cặp mô hình–ảnh đổi số khung. Nhóm giữ FP32. Đây là dung lượng mô hình, không phải dung lượng APK. Chưa có phép đo đủ để kết luận tốc độ INT8 trên điện thoại thật.

**“Ứng dụng có hoàn toàn ngoại tuyến và đã chạy được cho cả phòng khám chưa?”**  
Phần phát hiện, đọc hồ sơ và PDF tóm tắt có thể chạy ngoại tuyến. LLM cần mạng cho câu trả lời mới. Bốn vai trò dùng chung dữ liệu tại máy. Chưa có đồng bộ hồ sơ giữa thiết bị bệnh nhân và thiết bị phòng khám.

**“Thanh Evidence 100% có nghĩa câu trả lời đúng tuyệt đối?”**  
Đó là mức khớp tương đối của tài liệu trong một lượt hỏi. Hệ thống lọc chủ đề rồi chấm từ khóa có trọng số, lấy tối đa 6 đoạn và giữ tối đa 3 trích dẫn hợp lệ. Điểm nguồn bằng điểm cao nhất trong các đoạn của nguồn, rồi chia cho điểm nguồn dẫn đầu. Kiểm tra được mã trích dẫn chưa xác minh toàn bộ lời giải thích của LLM.

<a id="quiz"></a>
## 9. Tự kiểm tra trước khi lên bục

Đóng phần trả lời phía trên, thử nói mỗi câu trong hai đến ba câu ngắn.

- [ ] Vẽ M0, M1, M2 và chỉ chỗ chuyển 468 tensor. Mô hình nào còn tồn tại khi suy luận?
- [ ] Dùng ví dụ 4 px để giải thích vì sao giữ CIoU nhưng thêm NWD. C lấy từ tập nào?
- [ ] Vì sao 69,76% và 68,31% cùng xuất hiện trong câu chuyện chen chúc?
- [ ] Phân biệt +8,04 với +3,59 và +6,51. Con số nào thay đổi chiều ở epoch 36?
- [ ] Vì sao bản 62,29% bị loại? Có thể khẳng định crop luôn có hại không?
- [ ] Nếu hội đồng yêu cầu tắt mạng, mình còn trình diễn được những gì?

### Mở đúng tài liệu khi cần đối chiếu

| Nội dung | Nguồn trong dự án |
|---|---|
| Ảnh, khung và cách đếm | [Notebook 00](../notebooks/00_dataset_atlas.ipynb) |
| Chen chúc | [16.54 · đa tỉ lệ](../notebooks/alignment/16_54_crowding_multiscale.ipynb) · [16.55 · đánh giá kích thước](../notebooks/alignment/16_55_crowding_resolution_eval.ipynb) |
| Khe thưa | [16.62 · chuyển giao](../notebooks/alignment/16_62_spacing_iop_anatomy_transfer.ipynb) · [16.64 · CIoU–NWD](../notebooks/alignment/16_64_spacing_ciou_nwd_ablation.ipynb) · [16.70 · thêm ảnh cắt](../notebooks/alignment/16_70_spacing_context_crop_ablation.ipynb) |
| Bài nghiên cứu | [Bản thảo, công thức và Bảng 2](../paper/ic2it2027/Spacing_IC2IT.pdf) · [Kết quả chuyển giao](../docs/reports/alignment/IOP_ANATOMY_TRANSFER_RESULTS_2026-11-23.md) · [Đối chứng loss](../docs/reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md) |
| Demo và RAG | [Chức năng ứng dụng, mục 8](../report/08_TINH_NANG_DENTALSELFIE_VI.md) · [Thuật toán truy xuất](../report/07_RAG_DENTALSELFIE_VI.md) · [Danh sách trọng số đưa vào app](../clinic-system/android-app/models/manifest.json) |
