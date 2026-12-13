# Hướng dẫn học và trình bày paper phát hiện khe thưa

📄 [Mở paper tiếng Anh để trình bày](output/DentalSelfie_Spacing_IEEE_Draft.pdf)

**Câu cần nhớ**  
Trong cùng một thiết lập YOLO26s, nhóm thử thay đổi hàm lỗi định vị box. Phương án **CIoU–NWD** cho AP50 **60,68%**, cao hơn **57,09%** của CIoU gốc trên 477 ảnh validation. Thử thêm ảnh crop tăng AP50 lên **62,29%**, nhưng recall giảm vượt giới hạn đã đặt, nên nhóm giữ phiên bản CIoU–NWD dùng dữ liệu dự án.

## 1. Lộ trình trình bày 10 phút

| Thời lượng | Mở phần nào trong paper | Điều cần nói |
|---|---|---|
| 1 phút | Abstract và Introduction | Đầu vào, đầu ra, lý do box khe thưa khó định vị |
| 2 phút | Table I và Fig. 1 | Dữ liệu, cách khóa tập ảnh, cách thiết kế đối chứng |
| 2 phút | Methods III.B–C | CIoU, NWD, hệ số C, thay đổi trong quá trình huấn luyện |
| 2 phút | Table II, Fig. 2–4 | Kết quả, ý nghĩa AP và recall, tại sao nhánh crop không được chọn |
| 2 phút | Fig. 5 | Dự đoán thật của hai model, gồm cả ca hybrid bỏ sót |
| 1 phút | Discussion và Table III | Phạm vi kết luận, giới hạn và cách tái lập |

## 2. Mở bài và nêu bài toán

**Lời nói gợi ý**

> Em nghiên cứu một phần cụ thể của DentalSelfie là khoanh vùng khe thưa nhìn thấy trên ảnh răng. Đầu vào là ảnh RGB và đầu ra là bounding box cùng confidence. Em muốn kiểm tra liệu đổi cách tính lỗi định vị trong YOLO26s có giúp box khớp hơn với vùng đã gán nhãn không.

Nhãn nguồn là **gap_or_spacing**, gồm khe nhìn thấy ở vị trí giữa hoặc những vị trí khác. Vì vậy bài dùng cụm *dental spacing*. Box cho biết vị trí trên ảnh. Kích thước box theo pixel không dùng để kết luận độ rộng khe theo milimét hoặc mức độ lâm sàng.

### Giải thích bằng hình vì sao box hẹp khó

![Minh họa hình học hai box rộng 16 và 8 pixel dịch ngang cùng 4 pixel.](figures/study/iou_gap_geometry.png)

**IoU = diện tích giao / diện tích hợp.** Khi hai box bằng nhau và chỉ lệch ngang 4 px, box rộng 16 px còn IoU 0,60, còn box 8 px chỉ còn khoảng 0,33. Trên validation, box có chiều rộng trung vị **2,44% chiều ảnh**, khoảng **16 px** ở đầu vào 640. Hình trên là ví dụ tính tay. Paper dùng nó để giải thích giả thuyết, còn thí nghiệm chưa phân tầng kết quả theo kích thước box.

## 3. Pipeline từ nguồn ảnh đến kết quả

```mermaid
flowchart TD
  A["Ảnh RGB và nhãn box từ bộ Dental"] --> B["Đóng gói bộ Visible Alignment v2 và lưu manifest"]
  B --> C["Giữ nhãn gap_or_spacing, bỏ bốn ảnh train có đối chiếu trùng"]
  C --> D["Train: 15.030 ảnh và 8.223 box"]
  C --> V["Validation: 477 ảnh chính, 473 ảnh kiểm tra độ nhạy"]
  D --> E["16.64 v2: cùng YOLO26s và cùng khởi tạo"]
  E --> F["Train với CIoU gốc"]
  E --> G["Train với CIoU–NWD 50/50"]
  F --> H["Đánh giá hai checkpoint trên cùng tập ảnh"]
  G --> H
  V --> H
  H --> I["16.70 v1: so sánh hybrid đối chứng với hybrid thêm crop"]
  I --> J["Áp dụng tiêu chí AP và recall để chọn model"]
```

| Chủ đề | Chi tiết nên giải thích |
|---|---|
| **Nguồn chính** | Bộ Dental từ Okashas, được chuẩn bị lại thành Visible Alignment v2. Manifest lưu ID ảnh và hash để đối chiếu đúng phiên bản. |
| **Nhãn YOLO** | Mỗi dòng nhãn gồm class, tâm x, tâm y, chiều rộng, chiều cao. Tọa độ và kích thước được chuẩn hóa theo ảnh. Detector của bài chỉ giữ lớp khe thưa. |
| **Train** | Từ 15.034 xuống 15.030 ảnh do bỏ bốn ảnh train đã được xác định có liên quan đến trùng với validation. Số box mục tiêu giảm từ 8.225 xuống 8.223. |
| **Validation chính** | Giữ cả 477 ảnh. Trong đó 150 ảnh có box mục tiêu, tổng cộng 215 box. Ảnh không có box mục tiêu thuộc nhóm chưa gán khe theo nguồn. |
| **Kiểm tra độ nhạy** | Tập 473 ảnh bỏ bốn ảnh validation tương ứng với đối chiếu trùng. Đây là tập con của 477 ảnh. Bệnh nhân độc lập giữa các tập chưa được xác minh. |

**Câu dùng để chuyển sang phương pháp**

> Khi train hai mô hình, em dùng cùng bộ dữ liệu đã khóa. Nhờ vậy khi đọc chênh lệch điểm, mình biết hai nhánh được đo trên cùng các ảnh và nhãn.

## 4. Giải thích kỹ thuật CIoU–NWD

### 4.1 YOLO26s và khởi tạo

Hai nhánh của notebook **16.64** dùng cùng YOLO26s khởi tạo từ trọng số COCO, sau đó nạp **468 tensor tương thích** trước detection head từ mô hình mask răng cửa FDI 11 và 21. Detection head làm nhiệm vụ dự đoán lớp và box của bài khe thưa. Phần tensor được chuyển giúp hai nhánh bắt đầu với cùng biểu diễn đã học về vùng răng. Vì cả hai cùng dùng khởi tạo này, kết quả của 16.64 chưa đo riêng được hiệu quả của anatomy transfer.

![Sơ đồ đối chứng CIoU và CIoU–NWD trong paper.](figures/paired_protocol.png)

| Giữ chung | Thay đổi chính |
|---|---|
| Dữ liệu, khởi tạo, hình học đầu vào 640 px, batch 16, seed 42, AdamW, augmentation, ghép mẫu dương và evaluator | Thành phần loss định vị box. Nhánh đối chứng dùng CIoU. Nhánh thử nghiệm trộn CIoU và NWD theo tỷ lệ 50/50. |

### 4.2 Từ một cặp box đến loss

```mermaid
flowchart LR
  A["Box dự đoán và box nhãn đã được ghép"] --> B["Đưa tọa độ và kích thước về pixel đầu vào"]
  B --> C["CIoU: giao nhau, tâm box và tỷ lệ cạnh"]
  B --> D["NWD: khoảng cách tâm, rộng và cao"]
  C --> E["Trộn 50/50 ở nhánh hybrid"]
  D --> E
  E --> F["Giữ loss phân loại và hạng L1 gốc"]
  F --> G["Lan truyền ngược để cập nhật trọng số"]
```

| Thành phần | Cách giải thích cho thầy |
|---|---|
| **CIoU** | Đánh giá vùng giao nhau, khoảng cách giữa hai tâm và sự lệch tỷ lệ rộng/cao. Dùng làm đối chứng gốc của detector. |
| **NWD** | Biểu diễn mỗi box bằng một Gaussian, rồi tính khoảng cách từ chênh lệch tâm và kích thước. Khi hai khung lệch nhau, khoảng cách vẫn tính được kể cả khi phần giao bằng 0. |
| **Hệ số C** | Tính trung vị của căn bậc hai diện tích từng box train sau quy đổi về đầu vào 640. Kết quả trên 8.223 box là **17,7878 px**. Hệ số này đưa khoảng cách pixel về thang tương đối phù hợp với kích thước mục tiêu. |
| **Trộn 50/50** | Giữ một nửa CIoU và dùng thêm một nửa NWD trong thành phần hồi quy box. Phần phân loại, thuật toán gán mẫu dương và hạng L1 vẫn dùng cùng thiết lập. |

Nếu thầy yêu cầu công thức, mở phần **III.B** của paper. Với chênh lệch giữa hai tâm là Δx, Δy và chênh lệch kích thước là Δw, Δh, triển khai dùng:

- **D = √(Δx² + Δy² + (Δw² + Δh²)/4 + ε)** với ε rất nhỏ để ổn định phép tính.
- **Loss NWD từng cặp = 1 − exp(−D/C)**. Khi D tăng, loss tăng. Notebook tổng hợp theo trọng số điểm của mẫu dương, rồi ghép với CIoU.
- **Loss box của nhánh hybrid = 0,5 × loss CIoU + 0,5 × loss NWD đã tổng hợp**.

**Điểm cần nhấn khi nói**  
Thay đổi này xảy ra khi **train**, lúc có nhãn để đo khoảng cách. Khi **infer**, đầu ra vẫn là box và confidence. Bài chưa đo tốc độ chạy điện thoại hoặc tác động của thay đổi loss lên thời gian suy luận.

## 5. Thí nghiệm ảnh crop

![Sơ đồ cắt ô 320 quanh khe rồi đặt vào nền 640, giữ nguyên kích thước box theo pixel.](figures/study/train_context_crop.png)

1. Lấy **572 ảnh train** từ nguồn ngoài GHQWDO. Chọn khe có box lớn nhất để định tâm cửa sổ cắt 320 × 320.
2. Chuyển ô đã cắt sang giữa nền đen 640 × 640. Tịnh tiến tọa độ tâm box theo vùng cắt và vị trí dán. Chiều rộng, chiều cao box theo pixel giữ nguyên.
3. Loại **13** ảnh crop cắt ngang mục tiêu, rồi loại **23** bản crop trùng đã được rà soát. Còn **536 crop, 662 box**, đưa vào train. Validation vẫn là ảnh đầy đủ.
4. So sánh trong **16.70** giữa hai nhánh cùng CIoU–NWD, với cùng khởi tạo ở lần chạy đó. Nhánh đối chứng của 16.70 cho cùng số điểm với hybrid 16.64, nhưng tệp trọng số được lưu có hash khác nhau.

**Lời nói gợi ý**

> Em muốn thêm vùng lân cận quanh khe để giảm những phần ngoài miệng trong ảnh nguồn ngoài. Em giữ tỷ lệ pixel thay vì phóng crop lên 640. Thí nghiệm này đánh giá hiệu ứng kết hợp của việc thêm ảnh nguồn ngoài và đổi cách trình bày vùng ảnh, nên chưa tách riêng được hiệu quả của crop.

## 6. Đọc metric và bảo vệ quyết định

| Thuật ngữ | Trả lời ngắn |
|---|---|
| **Confidence** | Điểm của một box dự đoán. Trong hình đối chứng, giữ dự đoán từ confidence 0,25 theo cùng cấu hình cho hai model. |
| **IoU** | Độ khớp vị trí và kích thước của box. Fig. 5 dùng IoU ≥ 0,50 với nhãn để tính một lần khớp. NMS dùng IoU 0,70 **giữa các box dự đoán** để loại khung chồng lặp trong lần chạy minh họa. |
| **Precision** | Trong các box dự đoán được giữ, tỷ lệ khớp. |
| **Recall** | Trong các box được gán nhãn, tỷ lệ mô hình tìm thấy. |
| **AP50** | Tóm tắt đường precision–recall qua nhiều mức confidence, với điều kiện khớp IoU ≥ 0,50. |
| **AP50–95** | Trung bình AP qua 10 ngưỡng IoU từ 0,50 đến 0,95. Các ngưỡng cao đòi hỏi box sát nhãn hơn. |

Precision/recall ở **Bảng II** được evaluator lấy tại điểm F1 tối ưu đã làm mượt của từng nhánh. Hai điểm đó có thể tương ứng với hai confidence khác nhau. Conf 0,25 chỉ là cấu hình chung của lần chạy minh họa **Fig. 5**. Bài chỉ có một lớp mục tiêu, nên mAP của evaluator tương ứng với AP của lớp khe thưa.

| Mô hình trên 477 ảnh | Precision | Recall | AP50 | AP50–95 |
|---|---:|---:|---:|---:|
| CIoU gốc | 66,14% | 53,02% | 57,09% | 22,42% |
| CIoU–NWD | 66,34% | **59,53%** | 60,68% | 24,29% |
| CIoU–NWD thêm crop | 70,82% | 57,67% | **62,29%** | **24,75%** |

![Các chỉ số AP50, AP50–95 và recall của thí nghiệm loss trên 477 ảnh.](figures/paired_results.png)

- **16.64**. Hybrid cao hơn **3,59 điểm AP50**, **1,87 điểm AP50–95**, **6,51 điểm recall** trong lần chạy ghi nhận.
- **16.70**. Crop giúp AP50 tăng **1,62 điểm** theo số chưa làm tròn, AP50–95 tăng **0,46 điểm** và recall giảm **1,86 điểm** so với đối chứng của notebook này.
- **Quy tắc chọn crop**. Cần tăng AP50 chính ít nhất 1 điểm, AP50–95 không giảm trên cả hai tập và recall giảm tối đa 1,5 điểm. Crop qua phần AP, hụt phần recall. Giữ CIoU–NWD đối chứng làm kết quả chính của bài.

### Đọc learning curves

![Đường AP50 theo epoch của CIoU và CIoU–NWD.](figures/learning_ap50.png)

![Đường recall theo epoch của CIoU và CIoU–NWD.](figures/learning_recall.png)

Hai đường là các số validation ghi theo từng epoch trong log Kaggle. Bảng II lấy từ phần đánh giá lại checkpoint tốt nhất. Hai nhánh dùng cùng chính sách dừng sớm nhưng số epoch đã chạy khác nhau, **36 và 59**. Vì vậy nên nói đây là kết quả quan sát của hai công thức train trên một seed. Để tách ảnh hưởng của thời lượng huấn luyện, bước tiếp theo là so sánh tại cùng epoch đã định trước và lặp với nhiều seed.

## 7. Chỉ vào hình dự đoán thật và giải thích

![Ba tình huống đối chứng trên ảnh validation đã đối chiếu với manifest và checkpoint.](figures/paired_examples.png)

Mỗi hàng là **cùng một ảnh**, bên trái là box nhãn nguồn màu xanh, hai cột còn lại là dự đoán màu vàng. Hai checkpoint chạy trên **ảnh đầy đủ** trước. Sau đó nhóm mới cắt cùng tọa độ để phóng hình cho người đọc xem.

| Hàng | Cách trình bày |
|---|---|
| 1 | Hybrid tìm được khe theo điều kiện khớp của hình. Confidence khoảng **0,592**, IoU với nhãn **0,814**. |
| 2 | CIoU gốc khớp vùng mà hybrid bỏ sót ở ngưỡng này. Confidence khoảng **0,264**, IoU **0,756**. |
| 3 | Cả hai không có dự đoán đạt điều kiện minh họa. Ca này cho thấy vẫn có vùng mục tiêu bị bỏ sót. |

Nhóm chạy lại 40 ảnh dương đầu theo thứ tự ID, rồi lấy ví dụ đầu tiên có một nhãn thuộc mỗi tình huống trên. Hình giúp thấy sai sót cụ thể. Để nói tỷ lệ chung, quay về Bảng II. Confidence 0,592 và IoU 0,814 mô tả hai đại lượng khác nhau của cùng một dự đoán.

## 8. Cách trả lời khi thầy hỏi sâu

| Câu hỏi có thể gặp | Câu trả lời ngắn |
|---|---|
| **Điểm mới là gì?** | Đóng góp thực nghiệm là áp dụng loss kết hợp cho bài định vị khe thưa, chọn C từ train, làm đối chứng cùng điều kiện và báo cáo đánh đổi khi thêm dữ liệu crop. CIoU và NWD là kỹ thuật đã công bố. |
| **Tại sao dùng tỷ lệ 50/50?** | Chọn một cấu hình để so sánh trực tiếp với CIoU gốc theo thiết kế thí nghiệm. Bài chưa quét các mức trộn để xác định tỷ lệ tối ưu. |
| **60,68% có phải accuracy?** | Đây là AP50 của detector trên 477 ảnh validation. Nó tổng hợp precision–recall tại điều kiện khớp IoU 0,50. |
| **Tại sao cao AP hơn mà recall lại thấp hơn?** | AP tổng hợp nhiều mức confidence. Recall trong bảng được lấy ở một điểm vận hành do evaluator chọn. Một nhánh có thể xếp hạng box tốt hơn nhưng tìm ít box hơn ở điểm ấy. |
| **473 ảnh có chứng minh kết quả trên tập mới?** | 473 ảnh nằm trong 477 ảnh. Phép kiểm tra cho thấy xu hướng còn giữ sau khi bỏ bốn khung đã được đối chiếu trùng. Kết quả trên nguồn khác cần một tập độc lập. |
| **Mô hình đã đủ để đánh giá bệnh nhân chưa?** | Kết quả hiện hỗ trợ phân tích box khe thưa trên dữ liệu dự án. Đánh giá bệnh nhân cần ảnh thu độc lập, tiêu chí gán nhãn và ngưỡng cố định, cùng phép đo theo bệnh nhân nếu có ID. |
| **Tái lập từ đâu?** | Mở Bảng III, lấy đúng **Kaggle 16.64 v2** hoặc **16.70 v1**, kiểm hash manifest và checkpoint, sau đó chạy evaluator trên đúng tập 477 hoặc 473. |
| **Chạy thêm gì để paper mạnh hơn?** | So CIoU với CIoU–NWD ở cùng epoch trên nhiều seed, báo cáo hiệu quả theo độ rộng box, rồi khóa ngưỡng và đo trên tập ảnh độc lập. |

## 9. Bản tập nói 90 giây

> Em làm bài toán khoanh vùng khe thưa thấy được trong ảnh răng. Khe thường rất hẹp nên chỉ dịch vài pixel thì IoU đã giảm rõ. Trong thí nghiệm chính, em dùng hai nhánh YOLO26s cùng dữ liệu và khởi tạo. Một nhánh giữ CIoU, nhánh kia trộn CIoU với normalized Wasserstein distance theo tỷ lệ một nửa. Hệ số chuẩn hóa của NWD được tính từ kích thước 8.223 box train.
>
> Trên 477 ảnh validation, AP50 tăng từ 57,09 lên 60,68%, AP50–95 tăng từ 22,42 lên 24,29% và recall tăng từ 53,02 lên 59,53% tại điểm vận hành của evaluator. Em còn thử thêm 536 ảnh crop trong tập train. Nhánh đó đạt 62,29% AP50, nhưng recall giảm vượt mức cho phép, nên em giữ CIoU–NWD đối chứng. Hình minh họa có cả ảnh hybrid tìm được và ảnh hybrid bỏ sót. Kết quả hiện là của một seed và tập validation đã tái sử dụng. Để kiểm chứng độ ổn định, em sẽ cần so sánh cùng số epoch qua nhiều seed và đánh giá trên ảnh độc lập.

## Mở thêm khi cần đối chiếu

- [Bản paper sáu trang](output/DentalSelfie_Spacing_IEEE_Draft.pdf)
- [Notebook 16.64](../notebooks/alignment/16_64_spacing_ciou_nwd_ablation.ipynb) và [kết quả lưu](../docs/reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md)
- [Notebook 16.70](../notebooks/alignment/16_70_spacing_context_crop_ablation.ipynb) và [kết quả lưu](../docs/reports/alignment/SPACING_CONTEXT_CROP_ABLATION_RESULTS_2026-11-24.md)
- [Biên bản rà soát số liệu và hình thật](REVIEW_AUDIT.md)
- [Script dựng hai hình minh họa hình học và crop](render_study_figures.py)
