# LỜI CẢM ƠN

Nhóm xin cảm ơn TS. Nguyễn Minh Tuấn đã hướng dẫn quá trình nghiên cứu và hoàn thiện nguyên mẫu DentalSelfie. Nhóm cũng cảm ơn các tác giả bộ dữ liệu và cộng đồng mã nguồn mở đã cung cấp dữ liệu, công cụ huấn luyện và môi trường triển khai.

# LỜI CAM ĐOAN

Nhóm sinh viên thực hiện đồ án DentalSelfie dưới sự hướng dẫn của TS. Nguyễn Minh Tuấn. Báo cáo ghi rõ nguồn dữ liệu, công trình tham khảo và hồ sơ thực nghiệm dùng để tổng hợp kết quả. Các chỉ số được trình bày theo bộ dữ liệu và giao thức tương ứng. Nhóm chịu trách nhiệm về nội dung báo cáo và các kết quả đã trình bày.

# DANH MỤC CÁC CHỮ VIẾT TẮT

| Viết tắt | Tên đầy đủ | Ý nghĩa trong báo cáo |
|---|---|---|
| AI | Artificial Intelligence | Trí tuệ nhân tạo |
| AP | Average Precision | Diện tích dưới đường cong precision–recall theo giao thức đánh giá |
| CIoU | Complete Intersection over Union | Hàm hồi quy khung xét độ chồng lấp, tâm và tỷ lệ cạnh |
| CNN | Convolutional Neural Network | Mạng nơ-ron tích chập |
| FP32 | 32-bit Floating Point | Số thực 32 bit |
| INT8 | 8-bit Integer | Số nguyên 8 bit |
| IoU | Intersection over Union | Tỷ số giao trên hợp của hai khung |
| mAP | Mean Average Precision | Trung bình AP theo lớp hoặc ngưỡng được chỉ định |
| NWD | Normalized Wasserstein Distance | Khoảng cách Wasserstein chuẩn hóa |
| ONNX | Open Neural Network Exchange | Định dạng biểu diễn mô hình |
| ROI | Region of Interest | Vùng ảnh quan tâm |

# DANH MỤC CÁC BẢNG

# DANH MỤC HÌNH VẼ VÀ SƠ ĐỒ

# KẾ HOẠCH THỰC HIỆN CÔNG VIỆC NHÓM

| STT | Nội dung | Phụ trách | Giai đoạn | Kết quả |
|---|---|---|---|---|
| 01 | Chia đều lô ảnh để rà nguồn, nhãn và ảnh trùng. Chuẩn hóa định dạng, khóa phân hoạch theo nhóm ảnh. | Cả ba thành viên | Dữ liệu | Bộ dữ liệu và manifest theo nhánh |
| 02 | Rà chéo nhãn, hộp lỗi và các tập đánh giá. Đối chiếu log, chỉ số và hash trọng số. | Cả ba thành viên | Kiểm chứng | Hồ sơ thí nghiệm và đối chiếu kết quả |
| 03 | Chuẩn bị ảnh minh họa, kiểm thử hai chế độ trên emulator và tổng hợp báo cáo. | Cả ba thành viên | Bàn giao | Ảnh chụp app, quyển đồ án và kịch bản demo |
| 04 | Rà ảnh chính diện và mặt nhai, chuẩn hóa nhãn **chen chúc**, **khe thưa** và sàng lọc nguồn bổ sung. | Huỳnh Hữu Trí | Dữ liệu | Tập ảnh theo góc chụp và nhãn |
| 05 | Huấn luyện YOLO cơ sở cho **chen chúc** và **khe thưa**. | Huỳnh Hữu Trí | Mô hình cơ sở | Log theo epoch và checkpoint |
| 06 | Đối chiếu bổ sung FIPDZ, học đa tỷ lệ, CIoU–NWD và crop ngữ cảnh trên các tập cố định. | Huỳnh Hữu Trí | Cải tiến và đánh giá | Bảng AP, recall và lựa chọn checkpoint |
| 07 | Phát triển chụp và nhập ảnh, đổi camera, xem trước và chọn chế độ kiểm tra. | Huỳnh Hữu Trí | Ứng dụng | Luồng đưa ảnh vào app |
| 08 | Rà hộp **sâu răng** và **cao răng**, chuẩn bị ảnh toàn khung và ảnh cận. | Nguyễn Việt Anh | Dữ liệu | Tập ảnh và manifest tương ứng |
| 09 | Huấn luyện YOLO cơ sở cho **sâu răng** và **cao răng**. | Nguyễn Việt Anh | Mô hình cơ sở | Log theo epoch và checkpoint |
| 10 | Đối chiếu YOLO26 và dữ liệu bổ sung. Rà lỗi **sâu răng** theo ngưỡng và tách kết quả **cao răng** theo dạng ảnh. | Nguyễn Việt Anh | Cải tiến và đánh giá | Bảng lỗi, AP và recall theo giao thức |
| 11 | Tích hợp suy luận ONNX ngoại tuyến, quy đổi tọa độ hộp và lưu lịch sử. | Nguyễn Việt Anh | Ứng dụng | Kết quả có khung và hồ sơ cục bộ |
| 12 | Chuẩn hóa nhãn phát hiện **vùng nướu** và tạo cặp ROI cận, ROI ngữ cảnh để phân loại. | Đinh Trí Tài | Dữ liệu | Nhãn nhị phân và tập ROI theo phân hoạch |
| 13 | Huấn luyện detector **vùng nướu**, CNN tự xây dựng và các cấu hình ResNet18. | Đinh Trí Tài | Mô hình cơ sở | Log theo epoch và checkpoint |
| 14 | Thử cân bằng lớp, hợp nhất ngữ cảnh và DINOv3. Phân tích macro-F1 và recall của lớp hiếm. | Đinh Trí Tài | Cải tiến và đánh giá | Bảng so sánh bộ phân loại ROI và detector |
| 15 | Phát triển chia sẻ ca khi có đồng ý, tiếp nhận, phản hồi và trao đổi lịch hẹn. | Đinh Trí Tài | Ứng dụng | Luồng minh họa bệnh nhân và phòng khám |

Phạm vi bàn giao hoàn thành ngày 02/12/2026. Ngày nộp 11/12/2026. Phép đo thiết bị thật và tập ảnh điện thoại độc lập thuộc phần đánh giá tiếp theo ở mục 7.3.

# MỞ ĐẦU

DentalSelfie nghiên cứu khả năng xác định vị trí các dấu hiệu răng miệng nhìn thấy trên ảnh và đưa kết quả lên ứng dụng Android chạy ngoại tuyến. Đề tài gồm năm mục tiêu phát hiện là sâu răng, vùng nướu có dấu hiệu theo nhãn nguồn, cao răng, răng chen chúc và khe thưa. Một nhánh nghiên cứu bổ sung thử phân loại ba mức biểu hiện của nướu từ các vùng ảnh đã biết vị trí.

Nhóm kiểm tra nhãn và khóa tập đánh giá trước khi so sánh mô hình. Những thí nghiệm chính thay từng thành phần như kiến trúc, dữ liệu huấn luyện, độ phân giải đầu vào hoặc hàm hồi quy khung. Nhóm giữ lại các trường hợp không cải thiện vì chúng giúp giải thích lựa chọn cuối cùng. Nguyên mẫu nhận ảnh từ camera hoặc thư viện, chạy các mô hình thích hợp trên thiết bị và hiển thị khung để người dùng xem lại. Luồng phòng khám thử nghiệm dùng dữ liệu minh họa và yêu cầu người dùng đồng ý trước khi chia sẻ ảnh.

# CHƯƠNG 1. TỔNG QUAN VÀ CƠ SỞ LÝ THUYẾT

## 1.1. Bài toán và phạm vi

Ứng dụng tiếp nhận một ảnh ở mỗi lần kiểm tra. Chế độ sức khỏe răng miệng chạy ba bộ phát hiện sâu răng, cao răng và vùng nướu. Chế độ thẩm mỹ chạy hai bộ phát hiện chen chúc và khe thưa. Các bộ phát hiện được đánh giá theo nhãn và nguồn tương ứng. Khung dự đoán chỉ ra vùng cần xem xét.

![Quy trình nghiên cứu từ ảnh và nhãn nguồn đến nguyên mẫu](vie/figures/flowcharts/research.png)

## 1.2. Phát hiện đối tượng và định vị vùng ảnh

Detector dự đoán khung và điểm của lớp mục tiêu. Khi thu nhỏ, phóng to hoặc đệm ảnh đầu vào, hệ thống lưu phép biến đổi để đưa khung dự đoán về tọa độ ảnh gốc. YOLOv8n là mô hình cơ sở gọn cho các thí nghiệm đầu tiên. YOLO26n được đối chiếu trên cùng dữ liệu đã chuẩn bị. Các thí nghiệm sau dùng thêm biến thể có năng lực cao hơn cho từng nhãn.

CIoU đưa độ chồng lấp, khoảng cách tâm và tỷ lệ cạnh vào hồi quy khung. Sai lệch vài pixel trên khung khe thưa hẹp có thể làm IoU giảm mạnh. Nhánh khe thưa thử kết hợp CIoU với NWD, dùng kích thước khung trong tập huấn luyện để xác định tham số tỷ lệ.

## 1.3. Phân loại ROI và đặc trưng học trước

Phân loại ROI nhận ảnh cắt từ vùng đã biết. Nhóm so sánh CNN tự xây dựng, ResNet18 khởi tạo ngẫu nhiên và ResNet18 khởi tạo bằng ImageNet để khảo sát ảnh hưởng của kiến trúc và trọng số học trước. Kết nối tắt trong khối residual cho phép nhánh chính học phần hiệu chỉnh trên đầu vào của khối.

![Khối residual trong thí nghiệm ResNet18](vie/figures/flowcharts/residual.png)

Thí nghiệm ngữ cảnh kết hợp phần cắt trong vùng với mô lân cận. Hàm mất mát thứ bậc khai thác quan hệ giữa các mức biểu hiện. Với DINOv3, nhóm thử giữ cố định bộ mã hóa và chỉ học đầu phân loại, sau đó thử cập nhật một phần tham số. Các phép đo ROI và phát hiện toàn ảnh có đơn vị đánh giá khác nhau.

## 1.4. Chỉ số và cách đọc kết quả

IoU là diện tích giao chia cho diện tích hợp của hai khung. Precision đo tỷ lệ dự đoán hợp lệ trong các dự đoán được chấp nhận. Recall đo tỷ lệ đối tượng tham chiếu được phát hiện. AP tổng hợp quan hệ precision–recall qua các ngưỡng điểm. mAP50 dùng IoU 0,50, còn mAP50–95 tổng hợp từ 0,50 đến 0,95 theo bước 0,05. Với phân loại ROI, macro-F1 lấy trung bình F1 của từng lớp với trọng số bằng nhau. Nhóm báo cáo kèm tập đánh giá, số ảnh và trọng số để các chỉ số có thể đối chiếu được.

# CHƯƠNG 2. THU THẬP, KHÁM PHÁ VÀ CHUẨN BỊ DỮ LIỆU

## 2.1. Nguồn và cấu trúc nhãn

**Bảng 1. Nguồn dữ liệu theo nhiệm vụ.**
| Nguồn | Nhãn dùng | Vai trò |
|---|---|---|
| Zenodo 14827784, Dataset.zip | Hộp sâu răng | Nguồn D1 cho thí nghiệm phát hiện trên ảnh đầy đủ |
| Mendeley 3253gj88rr, phiên bản 1 | Vùng nướu và mức biểu hiện | Nguồn D2 cho phát hiện vùng và phân loại ROI |
| Singh868 D3 và Oral Hygiene | Hộp cao răng | Đánh giá trên ảnh toàn vùng miệng và ảnh cận |
| GigiKita v1 và FIPDZ v1 | Vùng chen chúc | GigiKita là tập đối chiếu chính. Phần FIPDZ đã sàng lọc bổ sung vào train |
| Dental/Visible Alignment v2 và GHQWDO v2 | Hộp khe thưa | Dental là cơ sở đánh giá. GHQWDO bổ sung ảnh cắt vào train trong một thí nghiệm |

Quy ước khung và mức độ bao phủ nhãn khác nhau giữa các nguồn. Việc một nguồn không ghi nhãn một tình trạng khác chưa đủ để coi ảnh đó là mẫu âm của tình trạng ấy. Nhóm tách nhiệm vụ theo nhãn và lưu dấu vết nguồn.

## 2.2. Kiểm tra dữ liệu và khóa phân hoạch

Nhóm kiểm tra cặp ảnh–nhãn, tọa độ sai, ảnh trùng và các cụm cảnh gần giống. Hash tệp, tên gốc và dấu vân tay ảnh dùng để tìm ứng viên. Các nhóm nhãn mâu thuẫn được xử lý theo quy tắc ghi trong hồ sơ chuẩn bị. Crop dẫn xuất giữ phân hoạch của ảnh mẹ. Tập test nguồn được dành riêng. Khi thiếu mã bệnh nhân, đơn vị nhóm là ảnh hoặc cụm ảnh ghi trong manifest.

![Luồng kiểm tra dữ liệu và chia theo nhóm](vie/figures/flowcharts/data_split.png)

![Số lượng ảnh được giữ lại và các tập dữ liệu](figure/08_01_data_retention_and_splits.png)

**Bảng 2. Số lượng mẫu theo manifest đã khóa.**
| Nhiệm vụ | Phân hoạch | Ảnh | Nhóm | Hộp |
|---|---|---:|---:|---:|
| Sâu răng | Train | 1.522 | 887 | 4.651 |
| Sâu răng | Validation | 327 | 189 | 1.054 |
| Sâu răng | Test dành riêng | 326 | 188 | 952 |
| Nướu | Train | 747 | 747 | 8.969 |
| Nướu | Validation | 160 | 160 | 1.920 |
| Nướu | Test dành riêng | 160 | 160 | 1.920 |

Bảng dùng manifest của tác vụ nướu ban đầu. Sau khi chuyển từ ba mức biểu hiện sang định vị nhị phân, số hộp dương hợp lệ thay đổi. Seed 42 dùng cho phân hoạch theo nhóm. Tên thư mục của bộ dữ liệu nguồn có thể khác vai trò của ảnh trong manifest dự án.

## 2.3. Hình học khung và xử lý ảnh

Nhãn YOLO lưu tâm chuẩn hóa và kích thước chuẩn hóa. Với ảnh rộng W, cao H, giới hạn ngang của khung là W(cx − w/2) và W(cx + w/2), giới hạn dọc dùng H(cy − h/2) và H(cy + h/2). Vị trí và biên sau làm tròn được lưu để truy vết ảnh cắt. Phần ngữ cảnh có diện tích lớn hơn vùng gốc và được đệm khi vượt biên ảnh.

![Ảnh nguồn, khung chú thích và ROI](figure/10_technical_01_bbox_crop.png)

![Ảnh mẹ và hai cách lấy vùng cục bộ, vùng ngữ cảnh](figure/11_technical_02_context.png)

Kiểm tra độ phân giải phát hiện ảnh đã thu nhỏ trước khi cắt làm mất chi tiết. Notebook 08 trích lại 10.889 ROI từ ảnh gốc. Các mẫu giữ cùng định danh và phân hoạch, sau đó được đưa về kích thước đầu vào 224 × 224 trong nhánh phân loại.

![So sánh cùng một vùng từ ảnh đã chuẩn bị và ảnh gốc](figure/12_technical_03_resolution.png)

**Bảng 3. Tiền xử lý theo giai đoạn.**
| Bước | Tập huấn luyện | Tập đánh giá |
|---|---|---|
| Đổi kích thước | Theo kích thước đầu vào của mô hình | Cùng giao thức kích thước cố định |
| Lật, xoay và biến đổi màu | Dùng theo cấu hình của từng thí nghiệm | Giữ xác định. Mô phỏng suy giảm được đánh giá riêng |
| Tensor và chuẩn hóa | Giữ thứ tự RGB, dùng thông số phù hợp với mô hình học trước | Áp dụng cùng công thức |

## 2.4. Cao răng và ảnh gần trùng

Kết quả cao răng ban đầu đạt 78,03% mAP50 nhưng có cảnh lặp giữa các tập. Notebook 14.8 giữ nguyên validation và loại các mẫu train nối với validation qua nhóm trùng. Sau lọc, D3 còn 350 ảnh train với 3.022 khung và 239 ảnh validation với 1.498 khung. Tập ảnh cận có 156 ROI huấn luyện, 127 ROI validation. Thí nghiệm hai góc nhìn sau chọn thêm nhánh 97 ảnh đầy đủ dùng train và 26 ảnh đầy đủ dùng validation.

![Các cặp ảnh cao răng được đưa vào quy trình rà trùng](figure/15_candidate_pairs.png)

## 2.5. Răng chen chúc và khe thưa

Tập GigiKita đã khóa có 5.516 ảnh train và 1.357 ảnh validation. Phần bổ sung FIPDZ gồm 267 ảnh và 451 khung được đưa vào train. Nhãn chen chúc đánh dấu một vùng. Tập thử góc nhai OCCLSAL có quy ước nhãn và số mẫu khác.

![Ví dụ khung chú thích vùng chen chúc trong FIPDZ](figure/16_crowded_teeth_fipdz_v1_train_overlay.jpg)

Nguồn khe thưa có 15.034 ảnh train và 477 ảnh validation. Sau khi loại bốn ảnh train có liên hệ trùng, còn 15.030 ảnh train với 8.223 khung. Validation chính có 150 ảnh dương tính và 215 khung. Trung vị chiều rộng khung validation khoảng 16 pixel ở đầu vào 640. Nhãn gap_or_spacing bao gồm các khe nhìn thấy ngoài đường giữa. Tập 473 ảnh là góc nhìn kiểm tra độ nhạy của kết quả khi bỏ bốn ảnh liên quan.

![Ví dụ khung chú thích khe thưa theo nhãn nguồn](figure/17_dental_app_v8_spacing_train_focus.jpg)

# CHƯƠNG 3. MÔ HÌNH CƠ SỞ VÀ GIAO THỨC THỰC NGHIỆM

## 3.1. Thiết kế đối chiếu

Mỗi phép so sánh ghi nguồn, phiên bản, tập đánh giá, kích thước ảnh đầu vào, seed và cách chọn trọng số. Khi khảo sát một thay đổi, các yếu tố còn lại được giữ cố định trong phạm vi thí nghiệm. Nhóm phân biệt so sánh trên hình ảnh nguồn, thử ảnh suy giảm và đo khả năng tổng quát trên ảnh điện thoại.

![Số ảnh ở các tập của dữ liệu sâu răng và nướu](figure/18_supervisor_splits.png)

## 3.2. YOLOv8n và YOLO26n cho sâu răng

Notebook 03 và 04 thiết lập đối chiếu YOLOv8n và YOLO26n. Notebook 10.2 đánh giá lại trọng số trên 327 ảnh nguồn và các phiên bản làm tối, làm mờ và nén JPEG. YOLO26n đứng đầu theo AP trên ảnh sạch. Ở confidence cố định 0,25, YOLOv8n khớp được nhiều hộp hơn. AP và số khung khớp tại một điểm vận hành đo hai đặc tính khác nhau.

**Bảng 1. Đánh giá lại trên 327 ảnh sâu răng sạch.**
| Mô hình | mAP50 | mAP50–95 | Số hộp khớp trên 1.054 ở ngưỡng 0,25 |
|---|---:|---:|---:|
| YOLOv8n | 93,54% | 72,73% | 1.002 |
| YOLO26n | 94,12% | 73,01% | 906 |

![Độ bền với suy giảm ảnh và kết quả ở một ngưỡng vận hành](figure/19_06_caries_robustness_and_operating_point.png)

![Chú thích nguồn và dự đoán sâu răng từ hai trọng số](../progress_report_02/figure/06_caries_demo.png)

## 3.3. CNN và ResNet18 cho vùng nướu

CNN tự xây dựng dùng bốn khối tích chập 3 × 3 có BatchNorm, ReLU và max pooling. Số kênh lần lượt là 32, 64, 128, 256. Sau khối cuối, global average pooling đưa đầu ra về 256 đặc trưng. Đầu phân loại dùng dropout 0,25 và xuất ba logit. Với ResNet18, lớp đầu dùng tích chập 7 × 7 với stride 2. Bốn giai đoạn residual có số kênh 64, 128, 256 và 512. Hai bản ResNet18 dùng cùng kiến trúc để quan sát tác động của khởi tạo ImageNet.

**Bảng 2. Mô hình cơ sở trên ROI nướu.**
| Notebook | Mô hình | Cách khởi tạo | Quan sát |
|---|---|---|---|
| 6.1 | CNN tự xây dựng | Ngẫu nhiên | 48,32% macro-F1. Recall lớp không biểu hiện bằng 0 |
| 6.2 | ResNet18 tự triển khai | Ngẫu nhiên | 55,42% macro-F1 |
| 6.3 | ResNet18 | ImageNet | 55,76% macro-F1 |

CNN đạt 71,61% accuracy dù recall lớp không biểu hiện bằng 0. Chênh lệch 0,34 điểm macro-F1 giữa hai bản ResNet18 chưa đủ để kết luận cấu hình khởi tạo tốt hơn ổn định khi mới đo trên một seed và một tập validation đã dùng lại.

# CHƯƠNG 4. CẢI TIẾN MÔ HÌNH THEO NHÃN

## 4.1. Phân loại biểu hiện và định vị vùng nướu

Các thử nghiệm ngữ cảnh và hàm mất mát thứ bậc chưa tạo được cải thiện ổn định so với đối chứng. ROI lấy lại từ ảnh gốc và cross-entropy cân bằng lớp đạt 57,40% macro-F1 và 69,11% accuracy trên 1.920 crop. Bản probe giữ cố định bộ mã hóa ở notebook 09.3 v3 cho 50,08% với ResNet18 và 47,83% với DINOv3.

Notebook 05 tạo 10.889 cặp ROI, tương ứng 21.778 ảnh cục bộ và ảnh ngữ cảnh từ train và validation. Trong 8.969 mẫu train, ba lớp có 210, 3.829 và 4.930 ROI. Trong 1.920 mẫu validation, số tương ứng là 49, 932 và 939. Thành phần dữ liệu này giải thích vì sao nhóm theo dõi recall từng lớp song song với macro-F1.

![Các phép đối chiếu trong nhánh phân loại ROI nướu](vie/figures/flowcharts/roi_experiments.png)

Trên nhiệm vụ định vị nhị phân, YOLOv8n đạt 95,45% mAP50 và 55,78% mAP50–95 trên 160 ảnh chứa 1.870 hộp dương. Mọi ảnh trong tập này đều có ít nhất một vùng dương theo nhãn nguồn, khiến việc ước lượng độ đặc hiệu trên ảnh hoàn toàn âm cần thêm dữ liệu.

![Đối chiếu kết quả ROI và recall của lớp thiểu số](figure/20_03_roi_results_and_minority_recall.png)

## 4.2. Cao răng trên ảnh cận và ảnh đầy đủ

Nhóm thử thay đổi kiến trúc, độ phân giải, đầu P2, ảnh lát và nguồn dữ liệu huấn luyện. Notebook 14.47 dùng YOLO26s với khởi tạo COCO, đầu vào 640, batch 16 và seed 42. Tập train hợp nhất ảnh đầy đủ, ảnh cận, các bản lặp để tăng trọng số mẫu cận và ảnh từ nguồn bổ sung đã sàng lọc. Phiên lưu hoàn tất 80 epoch.

![Các góc nhìn dùng để đánh giá detector cao răng](vie/figures/flowcharts/calculus.png)

**Bảng 1. Kết quả cao răng theo góc nhìn.**
| Trọng số và tập đánh giá | Số ảnh | mAP50 | mAP50–95 |
|---|---:|---:|---:|
| YOLOv8n, ảnh đầy đủ D3 sau lọc trùng | 239 | 49,25% | 21,08% |
| YOLOv8s, ảnh đầy đủ D3 sau lọc trùng | 239 | 49,33% | 22,15% |
| YOLO26s extra-COCO, ảnh cận | 127 | 81,11% | 33,80% |
| YOLO26s extra-transfer, ảnh cận | 127 | 79,83% | 35,39% |
| YOLO26s extra-COCO, tập nhỏ ảnh đầy đủ | 26 | 52,26% | 24,93% |
| YOLO26s mixed-dual, tập nhỏ ảnh đầy đủ | 26 | 54,50% | 24,60% |

![Đường học của các mô hình cơ sở sau khi nhóm ảnh trùng](figure/21_grouped_learning_curves.png)

## 4.3. Chen chúc và dữ liệu bổ sung

YOLO11s đạt 67,26% mAP50 trên GigiKita. YOLO26s đạt 68,75% mAP50 và 31,33% mAP50–95. Sau khi thêm FIPDZ vào train ở notebook 16.42, kết quả trên 1.357 ảnh validation đạt 69,76% và 32,76%. Recall tăng từ 65,52% lên 65,87%, trong khi precision giảm từ 71,04% xuống 68,46%. Bản đa tỷ lệ dùng cho Android đạt 69,80% và 32,92% trên cùng góc nhìn đánh giá, theo biên bản của notebook 16.54.

Pilot OCCLSAL đạt mAP50 70,01% khi gộp hai nhãn trên 38 ảnh. Khi tách theo lớp, chen chúc đạt 57,0% AP50 và khe giữa đạt 83,0% AP50 trên sáu hộp tham chiếu. Tập FIPDZ có 78/147 ảnh đánh giá được gắn cờ có khả năng trùng train GigiKita, nên kết quả đó được xem như phép kiểm tra theo nguồn.

## 4.4. Khe thưa và hàm hồi quy khung

Trong notebook 16.64, cặp YOLO26s dùng cùng khởi tạo, quy tắc gán mẫu và lịch huấn luyện. Tỷ lệ NWD 17,79 pixel lấy từ các hộp train. Notebook 16.70 thêm 536 crop ngữ cảnh và 662 khung vào train rồi đánh giá trên cùng 477 ảnh.

**Bảng 2. Đối chiếu khe thưa trên tập validation chính.**
| Phương pháp | mAP50 | mAP50–95 | Recall |
|---|---:|---:|---:|
| Chuyển giao giải phẫu và CIoU | 57,09% | 22,42% | 53,02% |
| Chuyển giao giải phẫu và CIoU–NWD | 60,68% | 24,29% | 59,53% |
| CIoU–NWD và crop GHQWDO | 62,29% | 24,75% | 57,67% |

So với CIoU, CIoU–NWD tăng mAP50 3,59 điểm phần trăm và recall 6,51 điểm. Mô hình thêm crop tăng thêm 1,61 điểm mAP50 nhưng mất 1,86 điểm recall, vượt ngưỡng giảm tối đa 1,5 điểm đã đặt. Vì vậy, nhóm giữ CIoU–NWD làm mốc chính.

![Quy trình chọn trọng số cho chen chúc và khe thưa](vie/figures/flowcharts/alignment.png)

# CHƯƠNG 5. TRIỂN KHAI ANDROID NGOẠI TUYẾN

## 5.1. Kiến trúc và luồng sử dụng

Người dùng chọn chế độ, chụp hoặc nhập ảnh. Ứng dụng chạy tất cả detector thuộc chế độ, khôi phục tọa độ khung và hiển thị kết quả trên ảnh đã lưu. Ảnh chụp giữ chiều preview của camera trước. Phần lịch sử riêng của ứng dụng cho phép mở lại ảnh và vùng đã đánh dấu.

![Hai chế độ Android và luồng kết quả cục bộ](vie/figures/flowcharts/android.png)

## 5.2. Xuất mô hình và truy vết

Nguyên mẫu ARM64 đóng gói năm mô hình ONNX FP32. Manifest lưu định danh trọng số nguồn, hash và hình học đầu vào. Kiểm tra đối chiếu giữa trọng số gốc và ONNX dùng năm ảnh minh họa đã được chấp thuận trên năm mô hình. Bản nướu đóng gói dùng detector weak-balanced. Bản chen chúc đóng gói dùng cấu hình đa tỷ lệ. Vì vậy, bảng kết quả nghiên cứu và danh sách mô hình trong APK cần được đọc cùng định danh trọng số.

Khi dựng lại APK, dùng clinic-system/android-app/build-local.ps1. Manifest triển khai và biên bản xuất ONNX nằm trong clinic-system/android-app/models/. Trước khi đo lại, đối chiếu hash mô hình, kiểu đầu vào và ngưỡng suy luận với biên bản của lần đo.

![Quy trình xuất trọng số và kiểm tra trước khi tích hợp](vie/figures/flowcharts/export.png)

## 5.3. Thử nghiệm lượng tử hóa

Nhóm khảo sát lượng tử hóa tĩnh QDQ với INT8 đối xứng, trọng số tích chập theo kênh và MinMax trên ảnh train. Năm ảnh minh họa được dùng để so sánh đầu ra và đo thời gian trên CPU máy phát triển.

**Bảng 1. So sánh kích thước và thời gian suy luận trên máy phát triển.**
| Nhãn | FP32 | INT8 | Ảnh khác số khung | Trung vị FP32 → INT8 |
|---|---:|---:|---:|---:|
| Sâu răng | 9,84 MB | 3,07 MB | 0/5 | 16,0 → 39,2 ms |
| Vùng nướu | 12,27 MB | 3,50 MB | 0/5 | 32,9 → 51,5 ms |
| Cao răng | 38,14 MB | 10,28 MB | 4/5 | 51,1 → 89,5 ms |
| Chen chúc | 38,11 MB | 10,25 MB | 2/5 | 72,5 → 72,4 ms |
| Khe thưa | 38,14 MB | 10,28 MB | 1/5 | 68,0 → 108,0 ms |

Kích thước giảm khoảng 69–73%. Một số mô hình thay đổi số khung trên ảnh minh họa và đa số chậm hơn trên CPU máy phát triển. APK hiện dùng FP32. Việc chọn INT8 cần thêm phép đo AP và recall trên tập cố định cùng độ trễ trên thiết bị mục tiêu.

# CHƯƠNG 6. KIỂM CHỨNG HỆ THỐNG VÀ LUỒNG PHÒNG KHÁM

## 6.1. Kiểm chứng ngoại tuyến trên trình giả lập

Android 15 x86_64 chạy với Wi-Fi tắt, dịch vụ phòng khám dừng và không có ADB reverse. Ứng dụng vẫn nạp được các mô hình đóng gói và trả khung. APK dành cho thiết bị thật dùng ARM64.

**Bảng 1. Kết quả của hai luồng trên giả lập.**
| Chế độ | Mô hình đã chạy | Quan sát | Thời gian hiển thị |
|---|---|---|---:|
| Bệnh răng | Sâu răng, cao răng, vùng nướu | Một khung sâu răng và một khung cao răng | 935 ms |
| Thẩm mỹ răng | Chen chúc, khe thưa | Một khung khe thưa | 1.178 ms |

## 6.2. Đồng ý chia sẻ và phản hồi phòng khám

Luồng LAN dùng FastAPI, SQLite và giao diện nha sĩ, lễ tân. Trong lần kiểm chứng có kết nối, bệnh nhân đồng ý chia sẻ một ảnh minh họa cùng vùng khe thưa. Dịch vụ mã hóa lại JPEG và bỏ EXIF. Phòng khám ghi phản hồi, đề xuất lịch và bệnh nhân xác nhận lịch từ màn hình theo dõi. Các bước ghi phản hồi và tạo đề xuất trong lần chạy này sử dụng tuyến API của cổng phòng khám. Kiểm chứng giao diện web được ghi riêng trong docs/STATUS.md.

![Luồng chia sẻ ca, phản hồi phòng khám và xác nhận lịch hẹn](vie/figures/flowcharts/clinic.png)

## 6.3. Phạm vi đã kiểm chứng

**Bảng 2. Đối chiếu yêu cầu và trạng thái.**
| Yêu cầu | Bằng chứng | Trạng thái |
|---|---|---|
| Chạy đủ mô hình theo hai chế độ | Nạp tài nguyên ONNX và hiển thị khung trên giả lập | Đã thực hiện |
| Lưu ảnh và mở lại kết quả | Lịch sử ảnh riêng trong nguyên mẫu | Đã thực hiện |
| Luồng đồng ý chia sẻ và xác nhận lịch | Ảnh minh họa, hộp tiếp nhận và phản hồi API | Đã thực hiện |
| Đo tốc độ và thao tác camera trên điện thoại mục tiêu | Kịch bản đo thiết bị thật | Cần thực hiện |
| Đánh giá độ chính xác với ảnh điện thoại độc lập | Bộ ảnh có đồng ý và nhãn tham chiếu | Cần thực hiện |

# CHƯƠNG 7. TỔNG HỢP KẾT QUẢ VÀ THẢO LUẬN

## 7.1. Chỉ số chính theo tập đánh giá

**Bảng 1. Năm kết quả được chọn cho báo cáo.**
| Nhãn và góc nhìn | Số ảnh | mAP50 | mAP50–95 | Điều kiện |
|---|---:|---:|---:|---|
| Sâu răng, ảnh sạch | 327 | 94,12% | 73,01% | Đánh giá lại YOLO26n trên CPU |
| Vùng nướu | 160 | 95,45% | 55,78% | YOLOv8n. Có 1.870 hộp và mọi ảnh đều có nhãn dương |
| Cao răng, ảnh cận | 127 | 81,11% | 33,80% | YOLO26s extra-COCO. Trên 26 ảnh đầy đủ đạt 52,26% và 24,93% |
| Chen chúc, GigiKita | 1.357 | 69,76% | 32,76% | YOLO26s với FIPDZ bổ sung vào train |
| Khe thưa, validation chính | 477 | 60,68% | 24,29% | YOLO26s với CIoU–NWD. Recall 59,53% |

![Chỉ số detector theo từng tập validation nguồn](figure/23_supervisor_detectors.png)

Thí nghiệm phân loại ROI nướu đạt 57,40% macro-F1 và 69,11% accuracy trên 1.920 crop có sẵn vị trí. Bảng detector mô tả vị trí vùng trên ảnh đầy đủ hoặc góc nhìn đã ghi cho từng nguồn. Vì các tập khác nhau về góc chụp, mật độ nhãn và mức độ đầy đủ của chú thích, cần diễn giải kết quả trong từng hàng.

## 7.2. Đóng góp và hạn chế

Đề tài xây dựng quy trình từ kiểm tra chú thích, khóa validation, so sánh cấu hình, chọn trọng số đến xuất và chạy ngoại tuyến. Nhánh cao răng cho thấy thay đổi góc nhìn có thể ảnh hưởng lớn đến điểm. Nhánh khe thưa minh họa việc áp dụng tiêu chí recall trước khi quyết định giữ một thay đổi có AP cao hơn.

Các nguồn còn thiếu thông tin định danh bệnh nhân. Một số tập validation đã được dùng nhiều lần trong phát triển. Dữ liệu ảnh độc lập gắn nhãn và các phép đo trực tiếp trên điện thoại mục tiêu là các đầu việc cần thực hiện để đánh giá khả năng sử dụng ngoài bộ ảnh nguồn.

## 7.3. Hướng đánh giá tiếp theo

Khóa mô hình, ngưỡng và hướng dẫn chụp trước khi thu ảnh. Chuẩn bị bộ ảnh điện thoại có đồng ý, gồm mẫu dương và âm với chú thích tham chiếu. Báo cáo theo góc chụp và điều kiện ánh sáng đã xác định trước. Đo thời gian và bộ nhớ trên thiết bị mục tiêu. Ghi riêng lỗi bỏ sót, khung sai vị trí và cảnh báo nhầm.

# KẾT LUẬN VÀ KIẾN NGHỊ

DentalSelfie hoàn thành quy trình so sánh năm bộ phát hiện cho các dấu hiệu nhìn thấy trên ảnh răng miệng và minh họa suy luận cục bộ trên Android. Kết quả chính được gắn với tập validation và trọng số tương ứng. Thí nghiệm ROI, đối chiếu hai góc nhìn cao răng và kiểm tra recall ở khe thưa giúp lý giải các quyết định chọn mô hình. Nhóm đề xuất tiếp tục đo khả năng chụp, tốc độ thiết bị và độ chính xác trên ảnh điện thoại được chú thích độc lập.

# PHỤ LỤC A. ĐỐI CHIẾU KẾT QUẢ LƯU TRỮ

| Nhãn | Notebook | Kết quả cần đối chiếu | Nguồn bằng chứng trong repo |
|---|---|---|---|
| Sâu răng | 04 và 10.2 | 94,12% / 73,01% trên ảnh sạch | docs/reports/post09/caries/YOLO26n_clean/audit_receipt.json |
| Vùng nướu | 15.2n | 95,45% / 55,78% | data/runs/gum_binary_v8n_v4/runs/gum_binary_v8n/metrics.json |
| Cao răng | 14.47 | 81,11% / 33,80% trên ảnh cận | data/runs/calculus_extra-coco-26_v1/summary.json |
| Chen chúc | 16.42 và 16.44 | 69,76% / 32,76% | data/runs/crowding_fipdz_addon_yolo26s_20261121/summary.json |
| Khe thưa | 16.64 và 16.70 | 60,68% / 24,29% ở cấu hình được chọn | data/runs/spacing_context_crop_ablation_20261123/comparison.json |

Hai con số trong bảng lần lượt là mAP50 và mAP50–95. Notebook 04 trên Kaggle v4 ghi 94,16% / 73,20%. Dòng sâu răng dùng 94,12% / 73,01% từ phép đánh giá lại ảnh sạch theo notebook 10.2. Kết quả ROI 57,40% macro-F1 lấy từ 09.2 R2. Chi tiết từng phép đo được lưu tại final_thesis_report/references/metric_audit.md.

Khi đối chiếu kết quả cao răng, lấy cả điểm ảnh cận và ảnh đầy đủ từ cùng tệp summary của 14.47. Với chen chúc, dùng kết quả GigiKita của 16.42 và đối chiếu theo 16.44. Với khe thưa, đọc hai dòng trên tập validation chính trong comparison.json để thấy khác biệt giữa cấu hình được chọn và phương án thêm ảnh cắt.

# PHỤ LỤC B. NOTEBOOK VÀ CÁCH TÁI LẬP

## B.1. Nguồn, notebook và đầu ra

| Nhiệm vụ | Dữ liệu cần dùng | Notebook chính |
|---|---|---|
| Sâu răng | [Dữ liệu đã chuẩn bị, phiên bản 1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-data-v1) | 03–04 để huấn luyện, 10.2 để đánh giá lại |
| Vùng nướu | D2 Mendeley 3253gj88rr v1 và dữ liệu đã chuẩn bị v1 | 15.1–15.2, chuẩn bị ảnh và huấn luyện bộ phát hiện nhị phân |
| Cao răng | [D3 trên Kaggle](https://www.kaggle.com/datasets/singh868/multi-class-oral-disease-detection-dataset) và các manifest ảnh cận, ảnh bổ sung | 14.47–14.48, huấn luyện với Extra COCO và đối chiếu học chuyển tiếp |
| Chen chúc | [GigiKita v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-crowding-gigikita-v1/versions/1) và [FIPDZ chỉ dùng train v2](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-fipdz-crowding-train-addon-v1/versions/2) | 16.33 cho YOLO26s, 16.42–16.44 cho bổ sung FIPDZ và đối chiếu validation |
| Khe thưa | [Visible Alignment v2](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-visible-alignment-v2), bổ sung GHQWDO cho nhánh crop | 16.64–16.70, kiểm tra hàm mất mát và ảnh cắt có ngữ cảnh |
| Phân loại ROI | [ROI cặp v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-roi-v1) và [ROI trích từ ảnh gốc v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-raw-roi-v1) | 05, 6.1–6.3, 09.1–09.3. Bản probe 09.3 dùng v3 |

## B.2. Trọng số và điều kiện tái lập

Dùng phiên bản dữ liệu và notebook nêu trong biên bản. Kiểm tra số mẫu và hash của manifest trước khi huấn luyện hoặc đánh giá lại. Đối chiếu hash trọng số đã thu thập, kích thước đầu vào, quy tắc NMS, ngưỡng và trình đánh giá với phép đo gốc. Hồ sơ năm nhãn nằm trong docs/FINAL_METRIC_SELECTION_2026-11-24.md và danh mục đầy đủ tại report/06_notebook_register/README.md.

Nhánh cao răng 14.47 có đầu ra và hash trọng số lưu cục bộ. Slug và phiên bản Kaggle của phiên huấn luyện đó còn thiếu biên bản xác minh. Bản dữ liệu và trọng số YOLO v4 cho sâu răng có thể truy theo [gói kết quả](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-yolo-v4-results).

# TÀI LIỆU THAM KHẢO

1. Ahmed, S. M. F. và cộng sự (2025). [Annotated intraoral image dataset for dental caries detection](https://zenodo.org/records/14827784). Zenodo, phiên bản 1, nguồn ảnh sâu răng D1.
2. Bao, D. H. (2024). [A dental intraoral image dataset of gingivitis for image captioning](https://data.mendeley.com/datasets/3253gj88rr/1). Mendeley Data, phiên bản 1, nguồn ảnh nướu D2.
3. Hoàng Bảo Duy và cộng sự (2024). [A dental intraoral image dataset of gingivitis for image captioning](https://pubmed.ncbi.nlm.nih.gov/39386321/). Data in Brief, 57, 110960. Bài mô tả cách thu ảnh và xây dựng dữ liệu D2.
4. [Multi-Class Oral Disease Detection Dataset](https://www.kaggle.com/datasets/singh868/multi-class-oral-disease-detection-dataset). Kaggle, nguồn D3 được kiểm tra cho nhánh cao răng.
5. Li, W. và cộng sự (2021). [A deep learning approach to automatic gingivitis screening based on classification and localization in RGB photos](https://doi.org/10.1038/s41598-021-96091-3). Scientific Reports.
6. Wen, C. và cộng sự (2024). [Deep learning based approach: automated gingival inflammation grading model using gingival removal strategy](https://doi.org/10.1038/s41598-024-70311-y). Scientific Reports.
7. Kühnisch, J. và cộng sự. [Caries Detection on Intraoral Images Using Artificial Intelligence](https://pubmed.ncbi.nlm.nih.gov/34416824/). Journal of Dental Research. Nghiên cứu đối chiếu trên ảnh từng răng chuẩn hóa.
8. Hertig, G. và cộng sự (2025). [Quantitative tooth crowding analysis in occlusal intra-oral photographs using a convolutional neural network](https://doi.org/10.1093/ejo/cjaf025). European Journal of Orthodontics, 47.
9. Nebiaj, A., Mühling, M., Freisleben, B. và Sayahpour, B. (2026). [Multi-Class Malocclusion Detection on Standardized Intraoral Photographs Using YOLOv11](https://doi.org/10.3390/dj14010060). Dentistry Journal, 14, 60.
10. Xue, P. và cộng sự (2025). [Oral imaging for malocclusion issues assessments: OMNI dataset, deep learning baselines and benchmarking](https://arxiv.org/abs/2505.15637). arXiv.
11. Zhang, R. và cộng sự (2026). [Deep learning-based automated detection and geometric severity assessment of open gingival embrasures in intraoral photographs: a multicentre study](https://doi.org/10.1016/j.jdent.2026.107055). Journal of Dentistry. Tham khảo về định vị và đo hình học trên ảnh trong miệng.
12. Lin, T.-Y. và cộng sự (2014). [Microsoft COCO: Common Objects in Context](https://arxiv.org/abs/1405.0312). ECCV. Cơ sở về dữ liệu tiền huấn luyện và giao thức phát hiện.
13. Lin, T.-Y. và cộng sự (2017). [Feature Pyramid Networks for Object Detection](https://arxiv.org/abs/1612.03144). CVPR. Cơ sở về đặc trưng đa tỷ lệ.
14. Ultralytics. [Ultralytics YOLOv8](https://docs.ultralytics.com/models/yolov8/). Tài liệu kỹ thuật của kiến trúc cơ sở.
15. Jocher, G. và cộng sự (2026). [Ultralytics YOLO26: Unified Real-Time End-to-End Vision Models](https://arxiv.org/abs/2606.03748). arXiv.
16. He, K., Zhang, X., Ren, S. và Sun, J. (2016). [Deep Residual Learning for Image Recognition](https://arxiv.org/abs/1512.03385). CVPR.
17. Luo, T. và cộng sự (2025). [Adapting Foundation Model for Dental Caries Detection with Dual-View Co-Training](https://arxiv.org/abs/2508.20813). arXiv. Cơ sở tham khảo cho kết hợp hai góc nhìn.
18. Cao, W. và cộng sự (2020). [Rank Consistent Ordinal Regression for Neural Networks](https://arxiv.org/abs/1901.07884). Pattern Recognition Letters. Phương pháp CORAL.
19. Cui, Y. và cộng sự (2019). [Class-Balanced Loss Based on Effective Number of Samples](https://arxiv.org/abs/1901.05555). CVPR. Cơ sở cho trọng số lớp trong thí nghiệm ROI.
20. Ren, J. và cộng sự (2020). [Balanced Meta-Softmax for Long-Tailed Visual Recognition](https://proceedings.neurips.cc/paper/2020/hash/2ba61cc3a8f44143e1f2f13b2b729ab3-Abstract.html). NeurIPS.
21. Siméoni, O. và cộng sự (2025). [DINOv3](https://arxiv.org/abs/2508.10104). arXiv. Nguồn encoder và phương pháp đọc token patch.
22. Zheng, Z. và cộng sự (2020). [Distance-IoU Loss: Faster and Better Learning for Bounding Box Regression](https://doi.org/10.1609/aaai.v34i07.6999). AAAI, 34, 12993–13000. Nguồn của CIoU.
23. Wang, J. và cộng sự (2021). [A Normalized Gaussian Wasserstein Distance for Tiny Object Detection](https://arxiv.org/abs/2110.13389). arXiv. Nguồn của NWD trong thí nghiệm khe thưa.
24. Xu, C. và cộng sự (2022). [Detecting tiny objects in aerial images: A normalized Wasserstein distance and a new benchmark](https://doi.org/10.1016/j.isprsjprs.2022.06.002). ISPRS Journal of Photogrammetry and Remote Sensing, 190, 79–93.
25. Akyon, F. C., Altinuc, S. O. và Temizel, A. (2022). [Slicing Aided Hyper Inference and Fine-Tuning for Small Object Detection](https://arxiv.org/abs/2202.06934). ICIP. Cơ sở của thử nghiệm suy luận chia ô.
26. Solovyev, R., Wang, W. và Gabruseva, T. (2021). [Weighted boxes fusion: Ensembling boxes from different object detection models](https://arxiv.org/abs/1910.13302). Image and Vision Computing. Cơ sở của phép hợp nhất khung.
27. AI Widetech. [GHQWDO, phiên bản 2](https://universe.roboflow.com/ai-widetech-kpxhm/ghqwdo-glvhdvh/dataset/2). Roboflow Universe. Nguồn ảnh bổ sung cho thí nghiệm crop khe thưa.
28. Jacob, B. và cộng sự (2018). [Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference](https://openaccess.thecvf.com/content_cvpr_2018/html/Jacob_Quantization_and_Training_CVPR_2018_paper.html). CVPR. Cơ sở về suy luận với số nguyên.
29. ONNX Runtime. [Quantize ONNX models](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html). Tài liệu kỹ thuật về INT8 tĩnh và biểu diễn QDQ.
30. ONNX Runtime. [Deploy on mobile](https://onnxruntime.ai/docs/tutorials/mobile/). Hướng dẫn tích hợp mô hình trên Android.
31. DentalSelfie (2026). Hồ sơ lựa chọn mô hình, chỉ số và phiên bản tái lập. `docs/FINAL_METRIC_SELECTION_2026-11-24.md`.
32. DentalSelfie (2026). Hồ sơ triển khai Android và lượng tử hóa. `clinic-system/android-app/models/` và `docs/reports/android/INT8_QDQ_SCREEN_2026-11-25.md`.
