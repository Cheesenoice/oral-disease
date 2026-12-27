<!-- CHƯƠNG 2. THU THẬP, KHÁM PHÁ VÀ CHUẨN BỊ DỮ LIỆU -->
## 1.5. Kiến trúc và luồng đặc trưng của detector YOLO

Detector nhận tensor ảnh RGB và trả danh sách vùng hình chữ nhật kèm điểm số. Phần trích xuất đặc trưng giảm dần độ phân giải không gian, tăng khả năng biểu diễn từ biên hoặc màu cục bộ đến cấu trúc hình dạng trên vùng rộng hơn. Phần hợp nhất đặc trưng đưa thông tin từ mức thô về mức mịn và kết hợp thông tin giữa các tỷ lệ. Đầu dự đoán đọc các bản đồ này để định vị vùng và tính điểm lớp. Khi thuyết trình, có thể lần theo một vùng nhỏ từ ảnh đầu vào đến bản đồ đặc trưng, đầu hồi quy khung, rồi trở lại tọa độ ảnh gốc.

**Bảng 1. Những thành phần cần phân biệt khi đọc một detector.**
| Bộ phận | Biến đổi | Vai trò trong đồ án |
|---|---|---|
| Letterbox và chuẩn hóa | Ảnh chữ nhật thành tensor vuông theo kích thước đã chọn | Giữ tỷ lệ ảnh và lưu phép biến đổi tọa độ |
| Backbone | Ảnh thành tập bản đồ đặc trưng theo nhiều tỷ lệ | Học biên, cấu trúc và ngữ cảnh từ tập train |
| Neck | Hợp nhất bản đồ độ phân giải cao và thấp | Hỗ trợ cả vùng nhỏ và vùng có dấu hiệu rộng |
| Đầu định vị và phân lớp | Từ đặc trưng sang tọa độ hộp và điểm mục tiêu | Mỗi detector chuyên trách một nhãn của nguồn tương ứng |
| Xử lý đầu ra | Lọc điểm, xử lý hộp trùng theo graph và ánh xạ về ảnh | Hiển thị khung trên ảnh dùng trong lần kiểm tra |

Một tầng ở tỷ lệ 1/8 của ảnh 640 pixel có 80 vị trí theo mỗi chiều. Tầng 1/4 có 160 vị trí mỗi chiều và giữ lưới không gian mịn hơn. Đây là lý do thử đầu P2 cho các hộp hẹp hoặc nhỏ. Tăng từ 640 lên 960 làm số pixel tăng 2,25 lần, nhưng hiệu quả còn phụ thuộc mức chi tiết ảnh gốc, chất lượng nhãn, kế hoạch huấn luyện và thiết bị suy luận. Vì vậy nhóm chạy đối chiếu trên cùng phân hoạch trước khi chọn cấu hình.

YOLOv8n và YOLO26n được dùng để khảo sát hai họ detector gọn trên dữ liệu đã chuẩn bị. Mỗi nhánh về sau có kiến trúc và mức tài nguyên riêng. Những lần đổi cả mô hình và phiên bản thư viện được diễn giải là so sánh hai cấu hình hoàn chỉnh. Chỉ khi dữ liệu, bộ gán mẫu, lịch train và bộ đánh giá được giữ tương đương mới có cơ sở quy thay đổi điểm cho một thành phần cụ thể.

## 1.6. Học chuyển giao và các đơn vị quan sát

Trọng số học trước khởi tạo bộ trích xuất đặc trưng từ một nhiệm vụ rộng hơn. Khi fine-tune detector, đầu ra và cách ánh xạ lớp phải trùng với nhiệm vụ đã chuẩn bị. Với ResNet18, một cặp đối chiếu giữ nguyên kiến trúc và đổi cách khởi tạo. Với DINOv3, việc giữ cố định encoder hoặc mở hai block cuối là hai cách giới hạn phạm vi cập nhật tham số. Mỗi cách có chi phí và rủi ro quá khớp riêng.

Khung trên ảnh toàn cảnh, crop nướu đã biết vị trí và ảnh cận cao răng là ba đơn vị quan sát khác nhau. Khả năng phân loại tốt trên crop phụ thuộc việc crop đã chứa vùng cần xem; nếu đầu định vị bỏ sót, tầng sau không có dữ liệu để sửa. Kiểm chứng hệ thống vì vậy theo dõi riêng khả năng tìm vùng, tính đúng của nhãn trong vùng và khả năng giữ tọa độ trên giao diện.

## 1.7. Đọc cấu hình YOLOv8 và YOLO26 theo từng tầng

Cấu hình chuẩn của Ultralytics đi qua các tầng có stride 2, tạo các mức P1 đến P5. Backbone YOLOv8 dùng các khối C2f giữa các lần giảm kích thước và SPPF ở mức sâu. YOLO26 dùng C3k2 trong backbone và phần hợp nhất, thêm C2PSA sau SPPF ở cấu hình chuẩn. C2f và C3k2 tổ chức các nhánh và hợp nhất đặc trưng ở cùng một tỷ lệ. SPPF bổ sung thông tin theo nhiều trường nhìn thông qua các bước pooling. C2PSA đưa attention vào khối sâu của cấu hình YOLO26.

**Bảng 2. Theo dõi đường đi của đặc trưng đa tỷ lệ ở đầu vào 640.**
| Mức | Kích thước mỗi chiều | Cách kết nối ở cấu hình chuẩn |
|---|---:|---|
| P1 | 320 | Tích chập stride 2 đầu tiên |
| P2 | 160 | Giảm mẫu lần hai. Các biến thể P2 dùng thêm mức này để phát hiện |
| P3 | 80 | Nhận đặc trưng từ backbone và nhánh upsample P4; đưa vào đầu Detect |
| P4 | 40 | Kết hợp với mức P5 đã upsample, rồi hợp nhất lại từ P3 đã giảm mẫu |
| P5 | 20 | Backbone sâu và nhánh trở xuống từ P4; bổ sung ngữ cảnh tầm rộng |

Phần head của cấu hình chuẩn đọc P3, P4 và P5. Một tầng mịn có nhiều vị trí hơn, làm tăng lưu lượng tính toán và bộ nhớ. Các so sánh P2 trong nhánh cao răng và khe thưa thay cấu hình đầu phát hiện nên được ghi thành thí nghiệm riêng. Mã cấu hình Ultralytics là tài liệu xác định sơ đồ gốc. Các notebook và biên bản export xác định biến thể, lớp, kích thước và chế độ đầu ra thực sự được dùng.

<!-- CHƯƠNG 3. MÔ HÌNH CƠ SỞ VÀ GIAO THỨC THỰC NGHIỆM -->
## 2.6. Từ chú thích nguồn đến ảnh có thể huấn luyện

Notebook 01 kiểm tra định dạng và ví dụ nhãn. Notebook 02 chuẩn hóa ảnh, hộp và các manifest. Notebook 02b lưu biên bản xuất bản dữ liệu và mã lên Kaggle. Việc giữ bản nguồn và manifest giúp xác định lỗi đến từ tệp gốc, bước chuẩn hóa hay dữ liệu gắn vào notebook. Nhãn rỗng được diễn giải trong phạm vi chính sách chú thích của nguồn. Hộp bất hợp lệ được ghi lại cùng lý do xử lý.

Trình tự xử lý một ảnh gồm nhận diện định danh và phiên bản, đọc nhãn nguồn, kiểm tra số lượng và trường tọa độ, vẽ chồng một số ví dụ, đối chiếu nhóm trùng, ghi phân hoạch rồi lưu bản dẫn xuất. Người thực hiện kiểm tra hình vẽ chồng nhãn ở ảnh dọc, ngang, hộp sát biên và trường hợp có nhiều hộp. Nếu ảnh đổi hướng, tọa độ hộp phải đi theo cùng phép biến đổi. Một phép lật ngang cần biến đổi cả tâm hộp; ảnh cung cấp cho bộ phân loại crop không có cùng quy tắc nhãn hình học với ảnh detector toàn cảnh.

**Bảng 4. Kiểm tra theo từng tầng dữ liệu.**
| Tầng | Điều kiện cần kiểm tra | Bằng chứng để truy lại |
|---|---|---|
| Nguồn | Đúng phiên bản, tên lớp, định dạng, số lượng và hash khi sẵn có | Hồ sơ nguồn và biên bản tải |
| Chuẩn hóa | Ảnh đọc được, tọa độ hữu hạn, hộp có diện tích, nhãn đúng ảnh | Notebook 01–02, lớp phủ, lý do loại |
| Nhóm trùng | Hash tuyệt đối, tên gốc, tương đồng thị giác và mâu thuẫn nhãn | Manifest, tập trường hợp cần kiểm tra |
| Phân hoạch | Dẫn xuất kế thừa định danh ảnh mẹ, không chỉnh tập đánh giá trong lúc chọn phương pháp | Biên bản phân hoạch và SHA-256 |
| Công bố | Notebook gắn đúng bộ dữ liệu và phiên bản, còn đủ số ảnh và hộp | Biên bản 02b và log tiền kiểm |

![Luồng tạo hai góc nhìn ROI từ hộp trên ảnh](vie/figures/flowcharts/roi_inputs.png)

## 2.7. Tạo cặp ROI và kiểm tra mất cân bằng

Với một hộp chú thích, ảnh cục bộ giữ vùng trung tâm. Ảnh ngữ cảnh mở rộng cửa sổ để giữ màu và mô lân cận, đồng thời đệm phần vượt mép ảnh. Hai đầu vào dùng cùng nhãn trung tâm. Điều kiện quan trọng là mỗi crop giữ được liên kết đến ảnh mẹ và kết quả kiểm tra. Notebook 05 sinh 8.969 ROI train và 1.920 ROI validation, hai góc nhìn cho mỗi ROI. Notebook 08 trích lại từ ảnh gốc nhưng vẫn khóa tập nhận dạng và phân hoạch để so sánh có ý nghĩa.

![Phân bố mẫu theo lớp nướu và phân hoạch](../report/figure/02_gingival_class_support.png)

| Lớp biểu hiện theo nguồn | ROI train | ROI validation | Vai trò khi đánh giá |
|---|---:|---:|---|
| Không thấy biểu hiện | 210 | 49 | Lớp hiếm, recall dễ mất dù accuracy tổng cao |
| Biểu hiện nhẹ | 3.829 | 932 | Dễ nhầm với biểu hiện rõ ở ranh giới |
| Biểu hiện rõ | 4.930 | 939 | Hỗ trợ lớn nhất trong train |

Các crop trên cùng một ảnh thường tương quan. Khi dùng bootstrap để so sánh hai mô hình, nhóm lấy mẫu theo cụm ảnh và giữ cặp dự đoán của cùng quan sát. Cách này bảo toàn sự phụ thuộc được biết từ dữ liệu. Nhóm ảnh vẫn khác đơn vị bệnh nhân vì hồ sơ thiếu mã bệnh nhân đã xác minh.

## 2.8. Tăng cường ảnh, tensor và chuẩn hóa đầu vào

Nhánh ROI đọc RGB, resize về kích thước cố định và sắp xếp kênh thành C × H × W. Chuyển giá trị pixel về float trong khoảng 0 đến 1 rồi chuẩn hóa từng kênh theo giá trị trung bình và độ lệch chuẩn của cấu hình học trước. Với detector Android, bước biến đổi dùng RGB chia 255 và letterbox theo manifest thay cho chuẩn hóa ImageNet. Hai pipeline được trình bày riêng vì trộn hai quy tắc sẽ làm lệch phân bố đầu vào của mô hình.

![Minh họa biến đổi ảnh huấn luyện trong nhánh ROI](../report/figure/technical_04_augmentation.png)

![Ba kênh RGB và phân bố tensor sau chuẩn hóa](../report/figure/technical_05_tensor.png)

Lật, xoay nhỏ và thay độ sáng dùng để khảo sát độ biến thiên trong tập train. Việc đặt biến đổi ngẫu nhiên trên validation sẽ làm kết quả thay đổi theo lần chạy và tạo thêm yếu tố khi so sánh phương pháp. Bài kiểm tra độ bền tạo bộ ảnh suy giảm xác định từ cùng các ảnh validation, gồm làm mờ, làm tối và nén JPEG. Nó đo điều kiện suy giảm đã mô phỏng chứ chưa đo sự dịch chuyển miền từ camera điện thoại thật.

<!-- CHƯƠNG 4. CẢI TIẾN MÔ HÌNH THEO NHÃN -->
## 3.4. Kiến trúc CNN tự xây dựng và một bước cập nhật trọng số

Một kernel 3 × 3 xét lân cận của mỗi pixel. Sau tích chập, BatchNorm chuẩn hóa kích hoạt theo thống kê khi học và tham số tỷ lệ, độ lệch đã học. ReLU giữ phần dương, còn max pooling giảm kích thước không gian. Sau bốn khối, adaptive global average pooling lấy trung bình trên mỗi bản đồ để còn một số cho mỗi kênh. Lớp tuyến tính cuối có ba logit. Dropout 0,25 trong đầu phân loại hạn chế phụ thuộc vào một số ít kích hoạt trong train.

**Bảng 3. Kích thước qua từng khối CNN khi dùng crop 224 × 224.**
| Vị trí | Xử lý | Đầu ra |
|---|---|---|
| Đầu vào | Crop RGB | 3 × 224 × 224 |
| Khối 1 | Conv, BatchNorm, ReLU, max pool | 32 × 112 × 112 |
| Khối 2 | Cùng chuỗi xử lý, tăng số kênh | 64 × 56 × 56 |
| Khối 3 | Cùng chuỗi xử lý | 128 × 28 × 28 |
| Khối 4 | Cùng chuỗi xử lý | 256 × 14 × 14 |
| Pool | Trung bình thích nghi toàn không gian | 256 đặc trưng |
| Đầu phân loại | Dropout và lớp tuyến tính | 3 logit |

Trong một mini-batch, forward tính logit và loss từ nhãn. Backpropagation tính đạo hàm theo các tham số có thể học rồi optimizer cập nhật tham số. Quá trình lặp qua batch tạo một epoch. Ở validation, forward dùng trọng số hiện có và không tính gradient. Nhóm giữ checkpoint theo kết quả validation có ghi rõ thuật toán đánh giá.

![Một bước train từ tensor qua hàm mất mát đến cập nhật trọng số](vie/figures/flowcharts/training_step.png)

## 3.5. Residual block và thiết kế đối chứng khởi tạo

Nếu x là đầu vào, nhánh chính học F(x), nhánh tắt truyền x hoặc chiếu x qua tích chập 1 × 1 khi số kênh thay đổi. Đầu ra dùng ReLU trên tổng hai nhánh. Kết nối tắt tạo đường truyền bổ sung cho thông tin và gradient. Bốn giai đoạn của ResNet18 có hai khối mỗi giai đoạn, giảm kích thước không gian xấp xỉ 56 → 28 → 14 → 7. Đầu ra pooling chứa 512 đặc trưng trước khi phân lớp.

Notebook 6.2 và 6.3 dùng cùng kiến trúc để xét cách khởi tạo. Bản scratch dùng tham số ngẫu nhiên. Bản ImageNet nạp trọng số tương thích và thay phần dự đoán cuối. Kết quả 55,42% và 55,76% macro-F1 cho thấy mức chênh nhỏ hơn một điểm. Với một seed và validation dùng lại nhiều lần, nhóm xem đây là quan sát của giao thức đã chạy.

## 3.6. Kết quả Kaggle v4 và kiểm tra độ bền sâu răng

**Bảng 4. Kết quả detector gốc từ lần huấn luyện T4 ×2 v4.**
| Tác vụ | Mô hình | Epoch đã chạy | mAP50 | mAP50–95 |
|---|---|---:|---:|---:|
| Sâu răng | YOLOv8n | 21 | 93,55% | 72,85% |
| Sâu răng | YOLO26n | 21 | 94,16% | 73,20% |
| Nướu ở nhánh ban đầu | YOLOv8n | 22 | 53,52% | 29,29% |
| Nướu ở nhánh ban đầu | YOLO26n | 19 | 54,37% | 28,70% |

Bảng trên dùng kết quả huấn luyện và đánh giá của phiên Kaggle. Bảng dưới dùng checkpoint đã lưu và kiểm tra lại trên máy cục bộ. Mỗi lần đều giữ 327 ảnh và 1.054 hộp. Mức suy giảm gồm blur bán kính 1,5, độ sáng nhân 0,65 và JPEG chất lượng 35.

**Bảng 5. Đánh giá lại hai detector trên các biến thể của cùng ảnh.**
| Điều kiện | YOLOv8n mAP50 | YOLOv8n mAP50–95 | YOLO26n mAP50 | YOLO26n mAP50–95 |
|---|---:|---:|---:|---:|
| Ảnh sạch | 93,54% | 72,73% | 94,12% | 73,01% |
| Làm mờ | 93,45% | 72,13% | 93,74% | 72,69% |
| Làm tối | 93,26% | 72,17% | 94,09% | 71,90% |
| Nén JPEG | 93,37% | 72,30% | 93,91% | 72,98% |

Ở confidence 0,25 và quy tắc ghép IoU 0,50, YOLO26n đạt precision 87,62% và recall 85,96%. YOLOv8n đạt 78,71% và 95,07%. Hai mô hình đổi chác giữa số khung báo dư và số hộp tham chiếu bỏ sót. Với YOLO26n, làm mờ giảm số ghép từ 906 xuống 845 dù mAP50 còn 93,74%. Số đo tại ngưỡng cố định bổ sung thông tin cần thiết cho thiết kế giao diện.

<!-- CHƯƠNG 5. TRIỂN KHAI ANDROID NGOẠI TUYẾN -->
## 4.5. Hợp nhất đặc trưng cục bộ và ngữ cảnh

Notebook 07.1 dùng chung một ResNet18 ImageNet cho ảnh cục bộ và ảnh ngữ cảnh. Mỗi nhánh cho vector 512 chiều. M1 nối hai vector rồi chiếu 1.024 → 512 trước đầu phân lớp. M2 đưa vector nối qua MLP 1.024 → 256 → 512 với sigmoid. Vector cổng g cho trọng số từng chiều: f = g × f_cục_bộ + (1 − g) × f_ngữ_cảnh. Cổng được học để khôi phục tín hiệu phù hợp với hàm mất mát. Giá trị cổng không đủ để quy kết mô hình dựa vào vùng nào theo nghĩa lâm sàng.

![Phép nối đặc trưng và cổng học được để hợp nhất hai vector ROI](vie/figures/flowcharts/roi_fusion.png)

Việc dùng chung BatchNorm đồng nghĩa thống kê từng block nhìn thấy hai loại ảnh. Cần tách ảnh hưởng của nó với giả thuyết ngữ cảnh khi chọn bố trí thử nghiệm. M1 đạt 53,60% macro-F1. M2 đạt 53,99%, dưới kết quả 55,76% của mô hình cơ sở 6.3. Các phiên 07.x có khác biệt về augmentation, dừng sớm và xử lý RNG, nên kết quả được dùng như sàng lọc phương pháp.

## 4.6. Học thứ bậc và cân bằng lớp nướu

Với ba mức theo nhãn nguồn, CORAL trong notebook 07.2 mã hóa hai câu hỏi nhị phân. Lớp 0 có đích (0,0), lớp 1 có (1,0) và lớp 2 có (1,1). Đầu mô hình cho q0 = sigmoid(s), q1 = sigmoid(s − d), với d = softplus(gap) + epsilon. Khi d dương, q0 ≥ q1. Theo đó, ba xác suất khôi phục lần lượt là 1 − q0, q0 − q1 và q1. M3 dùng crop cục bộ và đầu thứ bậc, M4 áp dụng đầu này sau hợp nhất có cổng. M3 tăng recall lớp hiếm nhưng giảm chất lượng tổng hợp và precision lớp hiếm.

Từ cùng ROI ảnh gốc, notebook 09.2 so sánh CE thường, CE cân bằng lớp và Balanced Softmax. Trọng số lớp trong CE cân bằng tỷ lệ với (1 − β)/(1 − β^n), β = 0,999 và n là số mẫu của lớp tính trên train. Balanced Softmax đưa tần suất train vào logit trong hàm mất mát. R2 cao hơn R1 khoảng 0,14 điểm phần trăm, trong khi Balanced Softmax thấp hơn R1 khoảng 3,90 điểm. Khoảng tin cậy ghép theo cụm của cải thiện nhỏ vẫn chứa 0.

![Độ chênh chỉ số trong các đối chiếu ghép cặp theo cụm ảnh](../report/figure/04_matched_effects_and_uncertainty.png)

![Ma trận nhầm lẫn của các cấu hình phân loại ROI đã chọn](../report/figure/05_selected_confusion_matrices.png)

## 4.7. DINOv3, patch token và học đầu phân loại

DINOv3 ViT-S/16 nhận crop 224 × 224, chia thành 196 patch trên lưới 14 × 14. Phép chiếu vector hóa mỗi patch thành 384 phần tử. Mỗi block Transformer trao đổi thông tin giữa các token qua attention rồi dùng mạng feed-forward. Đầu ra chứa CLS, token register và 196 token không gian. Mã đọc số token register từ cấu hình mô hình đã ghim để tách đúng phần không gian.

![Ảnh ROI thật minh họa cách chia lưới patch 16 pixel](figure/02_technical_06_patches.png)

![Trích đặc trưng DINOv3 cho bài toán phân loại nướu](vie/figures/flowcharts/dino_features.png)

Probe đóng băng encoder và chỉ học front-end phân loại trên vector trích xuất. Nhóm dùng StandardScaler fit từ đặc trưng train và hồi quy logistic điều chuẩn trên ba lớp. Trong notebook 11.1, cấu hình CLS đọc 384 phần tử, cấu hình CLS + trung bình patch nối thành 768 phần tử. Điều chuẩn C được chọn trong các giá trị 0,01; 0,1; 1 và 10. C nhỏ hơn tăng điều chuẩn của đầu phân loại. C được chọn cho CLS là 1 và cho CLS + patch là 0,1.

![Chuẩn vector của các token không gian từ đầu ra DINOv3](figure/03_technical_07_recorded_patch_norm.png)

Ảnh bên phải đọc chuẩn vector của từng token trong lưới. Nó cho biết độ lớn của biểu diễn theo vị trí. Đánh giá phạm vi khả năng giải thích của mô hình cần phép đo bổ sung như thay đổi đầu vào hoặc can thiệp có kiểm soát.

## 4.8. Cập nhật một phần encoder và tổng hợp toàn nhánh ROI

Notebook 11.2 giữ giao thức dữ liệu và đầu ra ba lớp. Nhánh frozen chỉ cập nhật đầu tuyến tính 384 → 3. Nhánh adaptation mở hai Transformer block cuối, lớp chuẩn hóa cuối và đầu phân loại. Seed là 42, batch 32, optimizer AdamW, tối đa 30 epoch, patience 8. Thí nghiệm so được ảnh hưởng của việc mở một phần tham số trên cùng phương án khởi tạo của hai nhánh.

![Các phần đóng băng và cập nhật trong DINOv3](vie/figures/flowcharts/dino_adaptation.png)

![Đường học từ phiên DINOv3 v8 đã thu thập](figure/05_technical_10_learning_curves.png)

**Bảng 3. Kết quả thực nghiệm ROI theo thứ tự triển khai.**
| Nhánh | Cấu hình | Accuracy | Macro-F1 | Recall lớp không biểu hiện |
|---|---|---:|---:|---:|
| 6.1 | CNN scratch | 71,61% | 48,32% | 0,00% |
| 6.2 | ResNet18 scratch | 69,79% | 55,42% | 20,41% |
| 6.3 | ResNet18 ImageNet | 69,58% | 55,76% | 22,45% |
| 07.1 M1 | Nối cục bộ và ngữ cảnh | 69,53% | 53,60% | 18,37% |
| 07.1 M2 | Hợp nhất theo cổng | 67,03% | 53,99% | 42,86% |
| 07.2 M3 | CORAL cục bộ | 63,28% | 51,46% | 65,31% |
| 07.2 M4 | Cổng và CORAL | 63,65% | 49,48% | 40,82% |
| 09.1 R0 | Crop cũ, CE | 68,07% | 56,61% | 42,86% |
| 09.1 R1 | Crop gốc, CE | 68,70% | 57,26% | 36,73% |
| 09.2 R2 | Crop gốc, CE cân bằng | 69,11% | 57,40% | 40,82% |
| 09.2 R3 | Crop gốc, Balanced Softmax | 67,03% | 53,36% | 32,65% |
| 09.3 P0 | Probe ResNet18 | 66,67% | 50,08% | 14,29% |
| 09.3 P1 | Probe DINOv3 CLS | 67,97% | 47,83% | 4,08% |
| 11.1 | CLS + trung bình patch | 68,54% | 52,21% | 12,24% |
| 11.2 | Frozen CE | 66,04% | 44,16% | 0,00% |
| 11.2 | Cập nhật hai block cuối | 70,57% | 47,64% | 0,00% |

Cấu hình cập nhật tăng 3,48 điểm macro-F1 so với nhánh frozen CE, nhưng vẫn bỏ sót toàn bộ lớp không biểu hiện. R2 giữ macro-F1 cao nhất trong các kết quả lưu trữ. DINO CLS và CLS + patch là đối chiếu phương pháp đọc đặc trưng; CLS của 09.3 và đối chứng lặp của 11.1 không được tính như hai lần xác nhận độc lập.

## 4.9. Từ kết quả crop sang định vị nhị phân vùng nướu

Phân tích sai số cho thấy nút thắt có thể nằm ở việc phân biệt mức nhẹ và rõ hoặc trong chất lượng đề xuất hộp. Nhánh 15 đổi bài toán thành phát hiện vùng dương trong ảnh đầy đủ. Tập ảnh chứa 160 ảnh validation có 1.870 hộp dương. YOLOv8n v4 đạt 95,45% mAP50 và 55,78% mAP50–95. YOLOv8s v3 đạt 95,19% và 56,33% với checkpoint lớn hơn. Các thử nghiệm MIO bổ sung ảnh khỏe, nhãn yếu, chuyển giao và ensemble để khảo sát tính đặc hiệu hoặc khả năng thay đổi miền.

Trong ứng dụng, checkpoint detector nướu weak-balanced được ghi riêng trong manifest. Trọng số phân loại ROI trong nhánh 09 không phải là detector được đóng gói. Việc dùng một hộp gợi ý để xem lại ảnh chỉ chứng minh khả năng hiển thị vùng dự đoán, cần tập ảnh âm và nhãn độc lập để ước lượng sử dụng thực tế.

## 4.10. Diễn tiến thí nghiệm cao răng, chen chúc và khe thưa

**Bảng 4. Những thay đổi lớn và điều thu được.**
| Nhãn | Nhóm thí nghiệm | Bài học và quyết định |
|---|---|---|
| Cao răng | YOLOv8 và YOLO26, độ phân giải, P2, cắt lát và SAHI | Hộp nhỏ nhạy với cách thu ảnh. Điểm trên ảnh cận và cả miệng cần ghi riêng |
| Cao răng | Nhóm trùng, học chuyển giao và trộn nguồn | Kết quả lịch sử 78,03% bị ảnh hưởng bởi cảnh lặp, dùng lại phân hoạch nhóm sạch |
| Cao răng | PKNU nhãn yếu, RT-DETR, hàm IoU và thêm dữ liệu | Lưu so sánh và đầu ra để chọn phương pháp trên hai góc nhìn cùng lúc |
| Chen chúc | YOLO11, YOLO26, tăng độ phân giải và đa tỷ lệ | Đối chiếu 640/960 cùng lịch mới đưa ra kết quả gần như ngang nhau |
| Chen chúc | FIPDZ chỉ đưa vào train, TTA và WBF | Đánh giá FIPDZ có nguy cơ trùng. WBF cần so trên cùng bộ tính COCO |
| Khe thưa | P2, chuyển giao giải phẫu, cắt lát, NWD | Kích thước hộp hẹp làm tâm lệch nhẹ dẫn đến đổi kết quả ghép IoU |
| Khe thưa | Bổ sung dữ liệu thô, dữ liệu sàng lọc và crop ngữ cảnh | Giữ validation, ghi recall cùng AP, áp dụng giới hạn giảm recall |

Crowding WBF trong cùng bộ tính COCO đi từ 68,69% / 32,87% của một mô hình sang 69,73% / 31,31% khi hợp nhất hộp. Sự tăng ở IoU 0,50 đi cùng giảm ở các ngưỡng khắt khe hơn. Đoạn so sánh này không trộn vào bảng kết quả Ultralytics 69,76% trên phần đánh giá đã khóa.

Khe thưa sau khi thêm ảnh ngoài thô đạt 57,29% và 23,46%. Bản sàng lọc đạt 58,13% và 24,03%. Hai cách đều thấp hơn đối chứng 60,68% và 24,29%. Phần thêm crop ngữ cảnh đạt 62,29% nhưng vượt giới hạn giảm recall. Cả ba ví dụ giúp lý giải lựa chọn cuối cùng: chọn cách thêm dữ liệu cần xét miền ảnh và tính nhất quán của hộp, sau đó đo trên tập đã đóng băng.

## 4.11. Đối chiếu độ phân giải và kiểm tra nhiễu do lịch huấn luyện

Ở nhánh chen chúc, phiên 640 cũ chạy 25 epoch và dùng giới hạn thời gian. Phiên 960 hoàn tất 37 epoch. So trực tiếp hai phiên gộp tác động của độ phân giải và lịch học. Nhóm tạo đối chứng 640 chạy 37 epoch, cùng đường learning rate và cùng tập validation. Khi đó, 640 đạt 66,63% mAP50 / 30,70% mAP50–95, còn 960 đạt 65,95% / 30,69%. Kết quả không cho thấy lợi thế rõ rệt của ảnh lớn trong cặp đo này. Thời gian train 640 xấp xỉ một nửa phiên 960 trong so sánh đó, chưa dùng để suy ra thời gian trên điện thoại.

Thí nghiệm khe thưa P2 toàn tập và thử nghiệm thí điểm ít ảnh thuộc các điều kiện khác nhau. Hồ sơ kết quả phân biệt phiên có bước tổng hợp thất bại, tệp trọng số thu được và bảng kết quả có thể kiểm chứng. Hướng CIoU–NWD cuối cùng so trên tập 477 ảnh và góc nhìn 473 ảnh có nguồn gốc chung. Dữ liệu bổ sung được đưa vào train, khóa tập đánh giá và ghi riêng điểm định vị, recall và precision.

## 4.12. Hàm CIoU–NWD và điều kiện chọn checkpoint

Trong so sánh 16.64, hai nhánh cùng khởi tạo từ một trọng số đã chuyển giao, cùng cách gán mẫu và cùng số lớp. Đối chứng dùng CIoU gốc. Biến thể thay phần mất mát hồi quy hộp bằng hỗn hợp theo tỷ lệ 50% CIoU và 50% NWD. Tham số chuẩn hóa lấy từ 8.223 hộp train và bằng xấp xỉ 17,79 pixel. Các hộp validation được dùng để đo kết quả, còn giá trị tỷ lệ được tính trên train.

**Bảng 5. Hai góc nhìn và số epoch thu được ở 16.64.**
| Góc nhìn | Cấu hình | Precision | Recall | AP50 | AP50–95 | Epoch |
|---|---|---:|---:|---:|---:|---:|
| 477 ảnh | CIoU | 66,14% | 53,02% | 57,09% | 22,42% | 36 |
| 477 ảnh | CIoU–NWD | 66,34% | 59,53% | 60,68% | 24,29% | 59 |
| 473 ảnh | CIoU | 65,17% | 53,59% | 56,81% | 22,28% | 36 |
| 473 ảnh | CIoU–NWD | 65,85% | 59,62% | 60,33% | 24,10% | 59 |

Kết quả thu được từ các checkpoint tốt nhất. Hai nhánh dừng ở các epoch khác nhau. Khi đặt mốc cùng epoch, lợi thế AP của biến thể vẫn được ghi nhận nhưng lợi thế recall không giữ nguyên. Trong báo cáo, kết quả checkpoint và diễn tiến đường học là hai mảnh bằng chứng cần trình bày cạnh nhau. Việc lặp seed và kiếm một tập độc lập là bước tiếp theo để đánh giá mức ổn định.

## 4.13. Đường huấn luyện của năm bộ phát hiện

Mỗi hàng thể hiện một lần huấn luyện lấy từ log theo epoch. Cột trái theo dõi sai số hồi quy hộp của train và validation. Cột phải theo dõi mAP50 và mAP50–95 trên validation. Công thức box loss phụ thuộc kiến trúc và cấu hình, nên đọc xu hướng trong từng hàng. Epoch cuối và epoch có mAP50 cao nhất có thể khác thời điểm lưu checkpoint.

![Đường huấn luyện và validation cho sâu răng, vùng nướu và cao răng](figure/review_charts_vi/01_detector_health_history.png)

Ba log trên lần lượt ghi 21, 60 và 80 epoch. Đường cao răng dùng validation ảnh cận. Kết quả trên ảnh đầy đủ được đo riêng. Đường vùng nướu là thí nghiệm YOLOv8n nhị phân dùng trong bảng so sánh. APK đóng gói biến thể weak-balanced. Đường sâu răng là số đo trong lúc huấn luyện trên Kaggle. Kết quả 94,12% trong bảng tổng hợp là đánh giá lại checkpoint trên CPU.

![Đường huấn luyện và validation cho chen chúc và khe thưa](figure/review_charts_vi/02_detector_alignment_history.png)

Hai log trên lần lượt ghi 35 và 59 epoch. Đường chen chúc lấy từ mô hình có bổ sung FIPDZ dùng để báo cáo thực nghiệm. APK dùng checkpoint đa tỷ lệ như ghi trong Phụ lục B. Các đường chỉ số cùng trục phần trăm để dễ đọc diễn tiến. Mỗi nhãn có riêng tập validation và đối tượng chú thích.

## 4.14. Đường học ROI và kiểm tra tại cùng số epoch

![Loss, accuracy và macro-F1 của nhánh phân loại ROI dùng trọng số lớp](figure/review_charts_vi/03_roi_history.png)

Đường học ROI lấy từ nhánh R2 của notebook 09.2. Macro-F1 tổng hợp đều theo lớp và là chỉ số chọn checkpoint. Accuracy tính theo số ROI đúng nên chịu ảnh hưởng của lớp nhiều mẫu. Hai đường giúp giải thích vì sao kết quả 69,11% accuracy đi cùng 57,40% macro-F1. Thiết lập này dùng ảnh cắt sẵn theo hộp tham chiếu.

![Đường AP50 và recall của đối chứng CIoU và CIoU–NWD tại mốc chung](figure/review_charts_vi/08_spacing_matched_history.png)

Ở epoch 36, CIoU–NWD có AP50 59,18% so với 56,83% của CIoU. Recall tại cùng mốc tương ứng là 56,28% và 58,85%. Bảng ở mục 4.12 lấy kết quả từ hai checkpoint được chọn, có độ dài phiên khác nhau. Hai phép đối chiếu trả lời hai câu hỏi về lợi ích ở cùng số epoch và kết quả tốt nhất quan sát được trong từng phiên.

## 4.15. Tiêu chí quyết định khi kết quả thay đổi theo nhiều chỉ số

![Thay đổi precision, recall và AP của hai thí nghiệm khe thưa trên cùng tập 477 ảnh](figure/review_charts_vi/06_spacing_decisions.png)

Biến thể CIoU–NWD cải thiện AP50 thêm 3,59 điểm phần trăm và recall thêm 6,51 điểm khi xét checkpoint được chọn của từng nhánh. Bổ sung crop ngữ cảnh sau đó làm AP50 tăng thêm 1,62 điểm nhưng recall giảm 1,86 điểm. Mức giảm vượt giới hạn 1,5 điểm đã đặt cho phép so sánh nên nhóm giữ đối chứng CIoU–NWD. Số đo 473 ảnh là kiểm tra độ nhạy từ cùng nguồn.

## 4.16. Ngưỡng dự đoán và phân tích lỗi trên ảnh sâu răng

![Precision–recall và diễn tiến recall, F1 theo ngưỡng điểm hộp sâu răng](figure/review_charts_vi/04_caries_threshold.png)

Các đường được tính lại từ các hộp đã lưu của notebook 10.2 trên 327 ảnh sạch, với ghép một–một từ IoU 0,50. Dãy ngưỡng bắt đầu ở 0,25, ngưỡng thấp nhất còn đủ dữ liệu trong bảng sự kiện. Tại ngưỡng này, YOLO26n đạt precision 87,62% và recall 85,96%. YOLOv8n đạt precision 78,71% và recall 95,07%. AP tóm tắt kết quả xếp hạng trên nhiều ngưỡng. Khi đưa vào ứng dụng, ngưỡng cụ thể chi phối số hộp người dùng nhìn thấy và số vùng bị bỏ sót.

![Bỏ sót, lỗi định vị và recall theo kích thước hộp trên 327 ảnh sâu răng](figure/review_charts_vi/05_caries_errors.png)

YOLO26n bỏ sót 148 hộp so với 52 hộp của YOLOv8n tại ngưỡng 0,25, đồng thời có ít hộp dự đoán không khớp nhãn hơn. Tập này có 611 hộp vừa và 443 hộp lớn sau khi quy đổi cạnh dài về 640 pixel. Nhóm hộp nhỏ theo quy ước diện tích chưa có mẫu. Hộp không khớp được tính theo chú thích nguồn và cần xem lại ảnh để xác định nguyên nhân. Bộ đếm lỗi này tập trung vào sâu răng vì nhánh đó có bảng ghép dự đoán theo từng ảnh.

<!-- CHƯƠNG 6. KIỂM CHỨNG HỆ THỐNG VÀ LUỒNG PHÒNG KHÁM -->
## 5.4. Các lớp phần mềm từ giao diện đến mô hình

Ứng dụng Android đóng gói giao diện React trong WebView. Thành phần Kotlin nhận yêu cầu phân tích từ giao diện, giải mã ảnh, xác định nhóm mô hình và gọi ONNX Runtime trên luồng xử lý. Thông tin kết quả trả về gồm nhãn, điểm, hộp theo tọa độ chuẩn hóa và trạng thái thực thi. WebView dựng ảnh và đặt các hộp theo tỷ lệ. Khi xem lại, dữ liệu lịch sử dùng ảnh đã lưu và thông tin khung đã phân tích.

**Bảng 2. Các thành phần có thể lần theo trong repo.**
| Thành phần | Trách nhiệm | Mã nguồn |
|---|---|---|
| Giao diện bệnh nhân | Camera và nhập ảnh, chọn nhóm, xem vùng, lịch sử | web-demo/src/patient.tsx |
| Màn hình chính | Định tuyến theo vai trò và trạng thái lưu cục bộ | web-demo/src/main.tsx |
| Cầu nối Android | Camera permission, bộ chọn tệp, gọi phân tích và gửi kết quả | ClinicActivity.kt |
| Hạ tầng suy luận | Letterbox, tensor RGB, chạy phiên ONNX, đưa hộp về ảnh | DentalDetector.kt |
| Lưu trên thiết bị | Quản lý tệp ảnh và thông tin phân tích | LocalHistoryStore.kt |
| Phòng khám LAN | API, SQLite và giao diện nhân viên | clinic-system/clinic-api và clinic-system/clinic-portal |

## 5.5. Từ bitmap đến tensor và hộp kết quả

Cho W và H là chiều ảnh, S là cạnh đầu vào. Runtime lấy s = min(S/W, S/H), làm tròn kích thước ảnh nhỏ rồi đặt giữa mặt vuông. Vùng đệm khởi tạo 114/255. Với RGB, các giá trị 8 bit được tách từ pixel và chia 255, ghi theo ba mặt phẳng liên tiếp C × H × W. Sâu răng, cao răng, nướu và khe thưa dùng 640; chen chúc dùng 576 theo manifest đóng gói.

Khi khôi phục hộp, bỏ đệm ngang và dọc, chia theo tỷ lệ thực của từng chiều sau làm tròn, giới hạn khung vào miền ảnh rồi chuẩn hóa cho UI. Thứ tự này quan trọng khi ảnh gốc dài hoặc rộng. UI giữ tỷ lệ ảnh và sử dụng tỷ lệ phần trăm pixel để đặt vùng, vì vậy màn hình nhỏ hơn không làm thay đổi vùng đã phát hiện.

**Bảng 3. Tách nhóm và kích thước đầu vào thực tế.**
| Nhóm | Mô hình | Kích thước |
|---|---|---:|
| Sức khỏe răng | Sâu răng | 640 |
| Sức khỏe răng | Cao răng | 640 |
| Sức khỏe răng | Vùng nướu | 640 |
| Thẩm mỹ | Chen chúc | 576 |
| Thẩm mỹ | Khe thưa | 640 |

## 5.6. Camera, lịch sử và kiểm soát quyền truy cập ảnh

Khung xem trước camera và cụm nút nằm ở hai vùng riêng. Khi đổi camera, giao diện có thể dùng khung hình trước làm lớp chuyển tiếp trong lúc chờ khung mới. Bấm chụp lấy một khung vào canvas và dừng xem trực tiếp. Nếu camera trước dùng lật gương trên preview, phép lật cũng được áp dụng cho ảnh đưa vào phân tích giúp hình và hộp ở kết quả theo cùng chiều người dùng thấy.

Sau suy luận, kết quả có thể mở lại trong phần lịch sử ảnh. Người dùng chọn một chip để xem vùng tương ứng, với danh sách nhiều chip được bố trí cuộn ngang. Điểm hiển thị là điểm detector theo cấu hình đã đóng gói. Khi yêu cầu người khác trên cùng nguyên mẫu xem lại ảnh, giao diện tách bước nhập câu hỏi và xác nhận chia sẻ. Luồng LAN được kiểm chứng ở mô hình demo riêng với API. Tài liệu triển khai hiện tại ghi rằng luồng React trong APK chia sẻ dữ liệu giữa các vai trò trên một thiết bị.

## 5.7. Dấu vết ONNX, giới hạn tài nguyên và cách thử lại

Graph FP32 xuất với batch 1 và đầu ra đã qua xử lý hộp ở graph theo biên bản triển khai. Hàng đầu ra có sáu trường x1, y1, x2, y2, score, class. Runtime bỏ hàng có giá trị không hữu hạn, sai lớp hoặc score dưới 0,25. Đầu ra phát hiện đã định dạng có thể chuyển thành JSON mà không phải gửi tensor đặc trưng sang JavaScript. Hộp có diện tích dương sau phép ánh xạ được dùng để dựng kết quả.

Runtime giữ một phiên ONNX đang hoạt động. Khi đổi sang mô hình kế tiếp, phiên cũ được đóng trước khi mở tài nguyên mới. Mỗi phiên đặt hai luồng xử lý nội bộ. Đây là quyết định kiểm soát việc giữ nhiều mô hình trong bộ nhớ. Chi phí tải phiên và tạo tensor là phần cần tính vào độ trễ thực tế. Các phép đo trên máy tính và giả lập minh họa từng cơ chế, còn hiệu năng thiết bị mục tiêu cần thu riêng.

**Bảng 4. Quy trình nghiệm thu một trọng số đóng gói.**
| Bước | Thực hiện | Đầu ra cần lưu |
|---|---|---|
| Ghim trọng số | Đối chiếu checkpoint nguồn và kích thước | SHA-256 và đường dẫn archive |
| Xuất graph | Định kích thước, batch và kiểu dữ liệu | Graph ONNX, input/output và cấu hình lọc |
| Kiểm tra tương đương | Cùng ảnh và tensor nguồn trên hai runtime | Số phát hiện và sai lệch tọa độ |
| Cài APK | Chọn ABI phù hợp và mở hai nhóm | Biên bản build mức debug và ảnh màn hình |
| Đo trên thiết bị thật | Ghi warm-up, độ trễ, bộ nhớ, tình trạng mạng và phiên bản | Bảng thời gian theo lần đo và thiết bị |

## 5.8. Ví dụ tính tọa độ và kịch bản kiểm tra một kết quả

Xét một ảnh minh họa rộng 1.280 pixel, cao 960 pixel. Với S = 640, tỷ lệ là 0,5 và bitmap trung gian có kích thước 640 × 480. Đệm bên trên và dưới bằng 80 pixel, không cần đệm ngang. Nếu đầu ra có khung (300, 230) đến (356, 300), phép nghịch đảo đưa tọa độ về (600, 300) đến (712, 440) trên ảnh. Tọa độ được chuẩn hóa bằng cách chia x cho 1.280 và y cho 960. Đầu ra này có thể vẽ trên mọi khung ảnh hiển thị đúng tỷ lệ. Các giá trị trên minh họa cách tính, không phải tọa độ của ảnh kiểm tra thực tế.

**Bảng 5. Các trường hợp cần theo dõi khi kiểm tra tọa độ.**
| Tình huống | Dữ liệu quan sát | Cách đối chiếu |
|---|---|---|
| Ảnh ngang | Có đệm trên và dưới | Bỏ đệm trước khi chia tỷ lệ |
| Ảnh dọc | Có đệm trái và phải | Xác nhận chiều và vị trí ảnh sau khi nạp |
| Camera trước | Preview có thể lật gương | Ảnh lưu và tọa độ cần theo đúng ảnh đi vào runtime |
| Hộp sát biên | Tọa độ có thể vượt ảnh do dự đoán | Clip vào biên và kiểm tra hộp còn diện tích |
| Mở lại ảnh đã lưu | Khung đến từ bản ghi lịch sử | So với khung trên màn kết quả đầu tiên |

Một cách kiểm tra khi có sai lệch là lưu kích thước bitmap đã đọc, kích thước sau resize, phần đệm và tọa độ mô hình của một hộp. Ánh xạ ngược bằng tay rồi so với căn khung của giao diện. Nếu sai ở chỉ một chiều, kiểm tra trước số pixel đệm, quy tắc làm tròn hoặc phép lật. Nếu vị trí đúng nhưng ảnh lại mang chiều khác, kiểm tra quá trình lưu khung chụp và ảnh được dùng trong màn kết quả.

## 5.9. Dung lượng và thời gian suy luận khi thử INT8

![Dung lượng mô hình và thời gian suy luận FP32 so với INT8 trên CPU máy phát triển](figure/review_charts_vi/07_quantization.png)

INT8 giảm dung lượng ở cả năm mô hình. Bốn mô hình tăng thời gian trung vị trên CPU máy phát triển và một mô hình gần như giữ nguyên. Các số trong ngoặc là số ảnh thay đổi số hộp trên năm ảnh demo, dùng để phát hiện sai khác sau xuất. Nhóm giữ FP32 khi đóng gói APK. Phép đo trên Android thật và đánh giá AP sau lượng tử hóa cần được thực hiện riêng.

<!-- CHƯƠNG 7. TỔNG HỢP KẾT QUẢ VÀ THẢO LUẬN -->
## 6.4. Phiên trình diễn trên Android Emulator

Ngày 09/12/2026, nhóm dựng một APK debug x86_64 từ mã hiện tại với cùng năm tài nguyên ONNX FP32. Quá trình dựng dùng một thư mục riêng cho giả lập. Cài bản này lên DentalSelfie_API35, x86_64, hiển thị 1.080 × 2.400 pixel. Khi chạy, bật chế độ máy bay và tắt Wi-Fi, dữ liệu di động. Dùng hai ảnh minh họa có sẵn trong data/demo_images/images. Ảnh chụp màn hình dưới đây lấy từ thiết bị giả lập qua ADB trong phiên này.

SHA-256 của APK dùng trong phiên là 6c56a2c586163cfbc961cc42b0f85e4e3f72e5a9215b99d512f7661e039fc7cd. Lệnh build dùng Gradle assembleDebug với thuộc tính dentalselfieTestAbi=x86_64. Sau khi cài bằng ADB, mở ClinicActivity, thực hiện lần lượt hai nhóm và lấy ảnh bằng adb exec-out screencap -p. Nhận diện ảnh kiểm tra từ tên tệp và nội dung ảnh trong thư viện. Không suy ra kết quả của nhóm từ dữ liệu minh họa cố định trong web-demo.

**Bảng 3. Kịch bản và kết quả đọc từ giao diện giả lập.**
| Bước | Thao tác | Quan sát |
|---|---|---|
| Mở ứng dụng | Vào vai trò bệnh nhân | Có nút bắt đầu kiểm tra ảnh và các mục liên hệ phòng khám |
| Mở camera | Chọn Start photo check | Preview camera ảo hiện cùng hai chế độ và ba nút thao tác |
| Kiểm tra bệnh răng | Nhập 01_visible_caries.jpg | Hai vùng. Nhãn sâu răng 87%, cao răng 31% |
| Kiểm tra thẩm mỹ | Nhập 07_midline_diastema.jpg | Một vùng khe thưa 34% |
| Kiểm tra lưu trữ | Mở My cases → Photo history | Hai mục riêng có số vùng tương ứng 2 và 1 |
| Kiểm tra phía phòng khám | Mở các vai trò nha sĩ, lễ tân và quản lý | Hiện các màn hình quản lý cục bộ với hồ sơ riêng cho phiên demo |
| Mở lịch | Chuyển sang Calendar | Có lịch theo tuần, chọn ngày và các khung giờ |

Điểm 87%, 31% và 34% là các giá trị làm tròn nhìn thấy trên màn hình. Hai ảnh dùng để kiểm tra luồng tích hợp chứ không phải một tập ước lượng AP. Camera ảo tạo hình kiểm tra của emulator. Việc chụp hình màn hình này xác nhận giao diện preview và vị trí nút; thao tác chụp răng thật, đổi ống kính trên thiết bị vật lý và tốc độ OnePlus Ace 5 cần kiểm chứng riêng.

## 6.5. Trang chủ bệnh nhân và khung chụp

Trang chủ đưa nút bắt đầu kiểm tra lên đầu luồng. Người dùng có thể chuyển sang đặt lịch và hỏi nha sĩ từ các lối vào riêng. Trang chụp giữ thanh chọn nhóm phía trên, khung camera ở giữa và cụm nút ảnh thư viện, chụp, đổi camera phía dưới. Ảnh kết quả trong mục sau được tải từ thư viện bằng hai ảnh nguồn minh họa.

![Trang chủ và màn hình camera ảo của ứng dụng Android](figure/emulator_vietnamese/pair_entry.jpg)

## 6.6. Kết quả phân tích ngoại tuyến của hai chế độ

Ở chế độ bệnh răng, thuật toán trả hai vùng và giao diện đặt số lên ảnh. Người dùng có thể chọn số trên ảnh hoặc chip dưới ảnh. Ở chế độ thẩm mỹ, hộp duy nhất nằm tại khe nhìn thấy giữa các răng trước. Khi hiển thị các ảnh này trước hội đồng, chỉ vào cùng vùng giữa hộp và chip để giải thích việc đưa tọa độ từ tensor về ảnh gốc.

![Kết quả bệnh răng và thẩm mỹ từ lần chạy ONNX ngoại tuyến trên emulator](figure/emulator_vietnamese/pair_results.jpg)

## 6.7. Lịch sử ảnh và giao diện nha sĩ

Ứng dụng lưu hai lần phân tích theo nhóm. Mở lịch sử thấy mục thẩm mỹ có một vùng và mục bệnh răng có hai vùng. Màn hình nha sĩ có hộp thư ảnh đã phân tích trên cùng thiết bị, hiển thị cả ảnh khe thưa 34% và ô ghi chú cục bộ. Hộp thư này thuộc bản demo chia sẻ trạng thái giữa các vai trò trên một thiết bị. Kiểm chứng ở phần 6.2 mô tả kịch bản LAN riêng.

![Lịch sử ảnh của bệnh nhân và hàng đợi nha sĩ trên thiết bị](figure/emulator_vietnamese/pair_history_dentist.jpg)

## 6.8. Màn hình lễ tân, quản lý và lịch làm việc

Lễ tân có bảng phân loại theo trạng thái hẹn và theo dõi. Quản lý tổng hợp các trạng thái được ghi trên thiết bị. Màn hình lịch cho phép chọn ngày và đổi tuần. Các bộ đếm bằng 0 trong lần chụp thể hiện phiên mới chưa có lịch đã gửi. Giao diện demo hỗ trợ trình bày sự khác nhau giữa xem ảnh, xử lý hẹn và nhìn tổng quan.

![Màn hình lễ tân và quản lý từ phiên giả lập](figure/emulator_vietnamese/pair_clinic.jpg)

![Lịch tuần trên ứng dụng Android](figure/emulator_vietnamese/09_calendar.png)

<!-- KẾT LUẬN VÀ KIẾN NGHỊ -->
## 7.4. Sai số, kiểm chứng và lựa chọn vận hành

**Bảng 2. Cách trình bày các giới hạn theo bằng chứng.**
| Vấn đề | Bằng chứng hiện có | Phép đo bổ sung |
|---|---|---|
| Độ đầy đủ nhãn | Hộp và lớp từ nguồn, một phần ảnh thiếu nhãn âm tin cậy | Duyệt bởi người có chuyên môn trên tập ảnh thu riêng |
| Trùng và nhóm ảnh | Hash, đối chiếu thị giác, sàng lọc theo manifest | Định danh bệnh nhân phù hợp và phân hoạch theo bệnh nhân |
| Dịch chuyển miền ảnh | Kiểm tra suy giảm có kiểm soát trên ảnh nguồn | Ảnh camera có góc, ánh sáng và mức zoom đã ghi |
| Độ chính xác mô hình | AP, recall và các phép kiểm tra trên validation theo nhãn | Tập độc lập, ngưỡng khóa, đo sai số theo lớp và góc chụp |
| Khả năng vận hành | Kiểm chứng cục bộ và trên giả lập | Đo camera, thời gian và tài nguyên trên thiết bị thật |

Các ranh giới trên quyết định thông tin hiển thị: người dùng nhìn thấy vùng và điểm mô hình. Khi không có khung, ảnh có thể chưa thể hiện dấu hiệu đủ rõ để bộ phát hiện đánh dấu. Cần ghi góc đã thu và điều kiện chụp khi đưa trường hợp ví dụ vào trình bày. Không được suy ra độ sâu tổn thương hoặc mức nặng từ điểm mô hình.

## 7.5. Bài học về lựa chọn và tái lập

Thí nghiệm giá trị nhất không nhất thiết là lần có AP cao nhất. Ví dụ, điểm cao răng trên crop giúp chọn chế độ xem phù hợp cho demo nhưng không thay thế số đo ảnh đầy đủ. Với khe thưa, mức tăng AP không bù được mức mất recall vượt tiêu chí. Với DINOv3, mở thêm tham số cải thiện đối chứng frozen mà vẫn bỏ sót lớp hiếm. Các quyết định này có thể giải thích trước hội đồng bằng bảng dữ liệu, thước đo và biên bản kết quả.

Khi tái lập, kiểm tra quyền truy cập phiên bản Kaggle và lưu biên bản ngay khi hoàn thành. Giữ mã trước và sau sửa lỗi phiên chạy để phân biệt thí nghiệm hợp lệ. Phiên 6.2 v2 gặp lỗi cấu hình khởi tạo, bản v3 được dùng cho kết quả. Với 09.3, v3 có cả hai probe hợp lệ, v4 bị hủy. Nhánh 11.2 lưu dự đoán và metric nhưng không có checkpoint thích nghi đã kéo về. Các trường hợp này giúp người đọc phân biệt hồ sơ kết quả có thể kiểm chứng với khả năng khôi phục ngay trọng số.

## 7.6. Đối chiếu các câu hỏi khi bảo vệ

| Câu hỏi | Bằng chứng trong báo cáo | Phạm vi kết luận |
|---|---|---|
| Mô hình đã học như thế nào? | Mục 4.13–4.14 ghi loss, mAP, macro-F1 và số epoch từ log. | Loss train giảm trong khi validation dao động cho thấy cần chọn theo validation. Độ ổn định giữa nhiều seed chưa được xác lập đồng đều cho năm nhãn. |
| So sánh cải tiến có công bằng không? | Mục 4.12, 4.14 và 4.15 dùng tập khe thưa cố định, cho xem cả mốc chung và checkpoint được chọn. | AP50 tăng ở mốc chung. Lợi thế recall của cấu hình CIoU–NWD xuất hiện khi xét checkpoint được chọn. |
| Vì sao cùng một mô hình vừa có AP cao vừa bỏ sót? | Mục 4.16 đối chiếu đường precision–recall và đếm lỗi tại một ngưỡng cụ thể. | Giảm hộp dự đoán đi kèm nguy cơ tăng bỏ sót. Các lỗi được xác định theo nhãn nguồn. |
| Vì sao chưa chuyển sang INT8? | Mục 5.9 so dung lượng, tốc độ CPU và thay đổi số hộp trên năm ảnh. | Đã giảm dung lượng graph. Tốc độ và độ chính xác trên điện thoại sau lượng tử hóa cần đo riêng. |
| Điểm số có áp dụng cho ảnh người dùng tự chụp không? | Chương 6 xác minh luồng offline trên emulator và ghi nguồn của hai ảnh demo. | Cần ảnh điện thoại độc lập có nhãn tham chiếu và đo độ trễ trên thiết bị thật để trả lời. |

<!-- TÀI LIỆU THAM KHẢO -->
## B.3. Các nhóm notebook theo chức năng

Các khoảng số dưới đây theo cách đánh số trong kho mã. Đối chiếu mục B.4 để tìm phiên và đầu ra của kết quả cần tái lập.

**Bảng 3. Chức năng của các nhóm notebook.**
| Khoảng số | Nhánh | Chức năng |
|---|---|---|
| 01–02b | Dữ liệu | Kiểm tra ảnh và nhãn, chia tập, đóng gói và đưa dữ liệu lên Kaggle. |
| 03–04 | Bộ phát hiện cơ sở | Huấn luyện YOLOv8n và so sánh với YOLO26n trên dữ liệu sâu răng và nướu. |
| 05–07.2 | Phân loại ROI | Tạo cặp ảnh cận và ảnh ngữ cảnh, chạy CNN và ResNet18, thử kết hợp đặc trưng và học nhãn thứ bậc. |
| 08–12.2 | Đánh giá và cải tiến | Khảo sát độ phân giải và mất cân bằng, thử đặc trưng DINOv3, kiểm tra lỗi theo nhãn và thử trên ảnh điện thoại. |
| 13.1–14.17 | Cao răng | Kiểm tra nguồn và ảnh trùng, huấn luyện baseline, so sánh đầu P2, độ phân giải, Mosaic và suy luận theo ô. |
| 14.18–14.48 | Cao răng | Kiểm tra nguồn bổ sung, thử học chuyển tiếp, hàm mất mát và đánh giá trên ảnh cận lẫn ảnh đầy đủ. |
| 15.1–15.5 | Vùng nướu | Chuẩn hóa nhãn phát hiện nhị phân, huấn luyện YOLO và rà lại ảnh, hộp nhãn cùng các trường hợp sai. |
| 15.6–15.13 | Vùng nướu | Khai thác ảnh MIO, thử phân loại toàn ảnh, học chuyển tiếp và bổ sung nhãn yếu. |
| 16.1–16.20 | Chen chúc và khe thưa | Kiểm tra ảnh chính diện, ảnh mặt nhai và nhãn, thử mô hình cơ sở theo góc chụp. |
| 16.21–16.45 | Chen chúc và khe thưa | Xây dựng baseline theo nguồn, thử P2, YOLO26, học chuyển tiếp, hợp nhất hộp, bổ sung FIPDZ và đối chiếu tập validation. |
| 16.46–16.62 | Chen chúc và khe thưa | Thử chia ô, tăng cường lúc suy luận và học đa tỷ lệ. Rà ảnh và thử truyền đặc trưng giải phẫu cho khe thưa. |
| 16.63–16.74 | Khe thưa | Phân tích lỗi, so sánh CIoU với NWD, kiểm tra dữ liệu bổ sung và đánh giá crop ngữ cảnh, lọc ảnh âm, nhãn phụ. |

<!-- TÀI LIỆU THAM KHẢO -->
## B.4. Phiên bản Kaggle và chọn đúng sản phẩm đầu ra

Các tệp dưới đây là điểm bắt đầu để tái lập. Ưu tiên bản notebook chính xác và cùng dataset đã gắn, sau đó xem lại log, seed, thuật toán đánh giá và SHA-256. Lệnh tải mặc định có thể trả phiên bản mới nhất; với thí nghiệm cũ cần chọn đúng phiên bản trên giao diện hoặc qua API có tham số phiên bản. Một notebook chạy lại có thể sai khác do phiên bản thư viện, điều kiện phần cứng và dừng sớm. Khi mục tiêu là kiểm chứng số đã báo cáo, ưu tiên tải trọng số và chạy lại phép đo theo đúng biên bản.

**Bảng 4. Truy vết các phiên và gói đầu ra cốt lõi.**
| Nhánh | Phiên hoặc gói đầu ra | Tác vụ cần đối chiếu |
|---|---|---|
| Sâu răng và nướu cơ sở | [Gói đầu ra YOLO v4](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-yolo-v4-results) | Phân biệt kết quả gốc trên Kaggle và đánh giá lại CPU của notebook 10.2 |
| Nướu nhị phân v8n | [Phiên 4](https://www.kaggle.com/code/trihuynhviprovcl/dentalselfie-gum-binary-v8n-20261117/versions/4) | Kết quả 160 ảnh có hộp dương, 1.870 hộp |
| Nướu nhị phân v8s | [Phiên 3](https://www.kaggle.com/code/trihuynhviprovcl/dentalselfie-gum-binary-v8s-20261117/versions/3) | Đối chiếu v8n với cùng cách chuẩn bị |
| Cao răng | summary.json và hash checkpoint 14.47 lưu cục bộ | Đo ảnh cận và ảnh đầy đủ từ cùng checkpoint |
| Chen chúc | 16.42, 16.44, 16.54 và biên bản thu thập | Phân biệt bản FIPDZ dùng train với checkpoint đa tỷ lệ đóng gói |
| Khe thưa | [Ablation CIoU–NWD v2](https://www.kaggle.com/code/hngphc73/ds-spacing-ciou-nwd-ablation/versions/2) | Đối chứng 477 ảnh và tập độ nhạy 473 ảnh |
| Khe thưa thêm crop | [Ablation crop ngữ cảnh v1](https://www.kaggle.com/code/hngphc73/ds-spacing-context-crop-ablation/versions/1) | Giữ cùng phân hoạch và kiểm tra giới hạn giảm recall |
| Nướu ROI | 09.2 v1, 09.3 v3 và 11.x full v8 | Kiểm tra đúng phiên, cùng mã ROI và cả chỉ số theo lớp |

Notebook 02b lưu biên bản công bố dữ liệu. Các gói gắn vào Kaggle cần giữ cùng cách đánh số lớp, đường dẫn ảnh, số ảnh và số hộp như biên bản. Khi quay lại thí nghiệm, nên bắt đầu bằng kiểm tra tiền xử lý và hash của manifest, chạy lại phép đo với checkpoint trước khi chạy toàn bộ train. Tập test dành riêng chỉ được dùng khi chốt giao thức đánh giá độc lập.

<!-- TÀI LIỆU THAM KHẢO -->
## B.5. Bảng nhận dạng trọng số Android

**Bảng 5. Checkpoint nguồn trong manifest triển khai.**
| Nhãn | Nguồn trọng số trong kho kết quả | SHA-256 |
|---|---|---|
| Sâu răng | E1_full_v4, E1_caries_seed42 | f9430665d7aae18b7d112beaf55921686784e804464e13aa10b6391c96c5e345 |
| Nướu | gum_weak_balanced_v1 | abca7e9d28aebc9f95de3b006ac5f5be1f36a8f931086ed3899e74baa7d461df |
| Cao răng | calculus_extra-coco-26_v1 | fe444c5929aa9b03f2076c043bebfcf4c61aae87af434a08695e04a6295e7387 |
| Chen chúc | crowding_multiscale_v1, multi_scale | 25cc982833dadb7550ffa43199eec77e2315ab846ab59460a2dc77337a65fe51 |
| Khe thưa | spacing_context_crop_ablation_20261123, project_control_best.pt | f1c98cd4163099ed05c91d7a6a4e77746a07beb82a7523c0e4d71081cec7c930 |

Tên, nguồn, kích thước và hash của graph sau khi xuất nằm trong exports.json. Hai hash khác nhau giữa checkpoint và ONNX là điều bình thường vì graph đã được biến đổi để chạy trên thiết bị. Tính tương đương đầu ra được kiểm tra trên 25 cặp mô hình–ảnh. Trước khi trình diễn, nên cài đúng ABI, kiểm tra app mở ngoại tuyến, nhập ảnh minh họa và xác nhận ảnh xuất hiện trong lịch sử. Sau đó có thể chuyển vai trò để trình bày giao diện nha sĩ, lịch hẹn và theo dõi. Nếu chạy tích hợp LAN thì sử dụng môi trường demo riêng và ghi rõ phiên đã dùng.

## B.6. Tư liệu hình ảnh và cách đọc bằng chứng

| Nhóm | Tệp bằng chứng | Cách sử dụng trong báo cáo |
|---|---|---|
| Phân hoạch và biến đổi ảnh | report/figure và final_thesis_report/references/figure_provenance.tsv | Xác định nguồn, kích thước và SHA của hình đã tổng hợp |
| Patch và mô hình ROI | Các hình technical_06 đến technical_10 | Phân biệt ảnh đầu vào, đặc trưng trong mạng và kết quả trên validation |
| Android | final_thesis_report/figure/emulator_vietnamese | Ảnh ADB của bản debug, dùng đọc luồng và chứng minh đầu ra trên giả lập |
| Gói nguồn notebook | report/06_notebook_register | Tra theo nhiệm vụ và tìm đường dẫn thí nghiệm |
| Trọng số và kết quả | docs/FINAL_METRIC_SELECTION_2026-11-24.md | Gắn checkpoint và chỉ số với đúng tập đánh giá |
