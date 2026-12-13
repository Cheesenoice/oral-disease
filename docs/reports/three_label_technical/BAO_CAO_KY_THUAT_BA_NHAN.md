# DentalSelfie — Báo cáo kỹ thuật ba nhánh phát hiện răng miệng

> **Bản trình bày dạng slide + tài liệu tự học**  
> Phạm vi: sâu răng, cao răng và tình trạng viêm nướu nhìn thấy trên ảnh.  
> Trạng thái: tổng hợp các thí nghiệm đã chạy trong repository đến **19/11/2026**.

---

## Slide 1 — Ý tưởng dự án trong một phút

DentalSelfie nhận **ảnh khoang miệng**, tìm vùng đáng chú ý và vẽ hộp quanh vùng đó. Dự án hiện có ba nhánh nghiên cứu riêng:

1. **Sâu răng** — detector một lớp `visible_caries`.
2. **Cao răng** — detector một lớp `calculus`.
3. **Ảnh hưởng/viêm nướu nhìn thấy** — detector ba lớp `no_visible_inflammation`, `mild_inflammation`, `marked_inflammation`.

Điểm cần nhớ khi thuyết trình: đây **không phải một model duy nhất có ba lớp bệnh**. Mỗi nhánh dùng bộ dữ liệu, quy tắc nhãn và tập validation riêng. Nhánh nướu còn chia tình trạng nhìn thấy thành ba mức, nên tổng cộng các đầu ra của những thí nghiệm hiện tại là **năm class theo từng bài toán**, nhưng không được gộp metric giữa chúng.

![Sơ đồ ba nhánh độc lập](figures/01_three_branch_overview.png)

**Cách nói:** “Chúng em tách ba bài toán để không coi ảnh thiếu nhãn của bệnh này là ảnh âm tính của bệnh khác. Mỗi detector chỉ học trên annotations phù hợp với nguồn dữ liệu của nó.”

---

## Slide 2 — Bài toán AI cụ thể là gì?

Đây là **object detection**. Mỗi dự đoán gồm:

| Thành phần | Nghĩa dễ hiểu | Ví dụ |
|---|---|---|
| Bounding box | Hộp chữ nhật chỉ vị trí vùng cần chú ý | Một vùng đổi màu/khuyết chất răng được gán nhãn sâu răng |
| Class | Tên lớp của hộp | `visible_caries`, `calculus`, `mild_inflammation` |
| Confidence | Mức tin cậy của model cho dự đoán | Điểm cao hơn thường được ưu tiên hiển thị |

Detector không kết luận toàn diện sức khỏe răng miệng. Nó học cách tái tạo **định nghĩa nhãn của người tạo dataset** trên ảnh tương tự dữ liệu huấn luyện. Các hộp nguồn là nhãn tham khảo, chưa được hội đồng nha khoa độc lập xác nhận.

![Ví dụ annotation thật trong ba nhánh](figures/03_annotation_examples.png)

*Hình là ảnh và nhãn có trong các tập nghiên cứu/output đã thu thập. Hộp màu cam của nhánh nướu biểu thị vùng ROI theo annotation; các class mô tả biểu hiện nhìn thấy, không thay cho chẩn đoán lâm sàng.*

---

## Slide 3 — Nguồn dữ liệu và quy mô

| Nhánh | Nguồn chính | Ảnh nguồn | Ảnh giữ lại | Train / validation / test dùng trong dự án | Nhãn đang học |
|---|---|---:|---:|---:|---|
| Sâu răng | [Zenodo 14827784](https://zenodo.org/records/14827784) | 6,265 | 2,175 | 1,522 / 327 / 326 | 1 class: sâu răng nhìn thấy |
| Tình trạng nướu | [Mendeley 3253gj88rr v1](https://data.mendeley.com/datasets/3253gj88rr/1) | 1,096 | 1,067 | 747 / 160 / 160 | 3 class: không thấy / nhẹ / rõ |
| Cao răng | [Kaggle Singh868](https://www.kaggle.com/datasets/singh868/multi-class-oral-disease-detection-dataset) | Nguồn đa lớp | 589 trong split bảo thủ | 350 / 239 / không dùng | 1 class: calculus |

![So sánh quy mô tập train và validation](figures/02_train_validation_scale.png)

**Cách đọc:** thanh xanh là ảnh huấn luyện; cam là ảnh validation. Validation dùng để chọn/so sánh model. Cột “test” của sâu răng và nướu được giữ riêng, chưa dùng trong các metric trình bày ở báo cáo này. Nhánh cao răng giữ train/validation theo quy trình nhóm trùng; không dùng test nguồn.

### Vì sao số ảnh “giữ lại” ít hơn số ảnh nguồn?

- Một ảnh bị loại nếu thiếu nhãn hợp lệ cho bài toán, có hình học hộp sai, class/shape chưa diễn giải được, ảnh trùng có annotation mâu thuẫn hoặc orientation không thể chuẩn hóa an toàn.
- Với sâu răng, các rectangle có tên `D/d` được ánh xạ thành `visible_caries`; không đoán class từ chữ viết tắt chưa xác minh.
- Với nướu, nhãn jaw ROI nguồn 0/1 bị loại khỏi bài toán mức độ; nguồn class 2 ánh xạ thành `no_visible_inflammation`, class 3/4 thành `mild_inflammation`, class 5/6 thành `marked_inflammation`.
- Với cao răng, nguồn đa lớp được lọc xuống class calculus. Sau đó notebook audit gom các ảnh gần trùng và giữ validation lịch sử, loại ảnh train thuộc nhóm liên kết để giảm nguy cơ cảnh giống nhau xuất hiện hai phía.

---

## Slide 4 — Làm sạch và chuẩn hóa annotation

```mermaid
flowchart LR
    A[Ảnh + annotation nguồn] --> B{Đọc được class và hình học?}
    B -- Không --> Q[Quarantine / ghi lý do]
    B -- Có --> C[Chuẩn hóa class theo nhánh]
    C --> D[Kiểm tra box nằm trong ảnh]
    D --> E{Trùng ảnh / cảnh?}
    E -- Mâu thuẫn --> Q
    E -- Nhóm trùng --> F[Giữ group ở cùng một split]
    E -- Không --> G[Tạo manifest và checksum]
    F --> G
    G --> H[Train / validation / test khóa riêng]
```

### Quy tắc có ý nghĩa với kết quả

1. **Không có annotation không đồng nghĩa không bệnh.** Nếu ảnh thiếu nhãn, ta không tự chuyển thành nhãn âm tính.
2. **Không âm thầm sửa nhãn.** Class không rõ, box lỗi, annotation mâu thuẫn được ghi là loại/quarantine thay vì đoán.
3. **Giữ truy nguyên nguồn.** Lưu tên/path nguồn, split gốc, checksum và mapping class.
4. **Chống trùng giữa train và validation.** Với calculus, exact hash, khóa filename nguồn và dHash distance ≤ 4 được dùng để tạo connected groups. Giữ 239 ảnh validation, 350 ảnh train và loại 496 ảnh train có kết nối với group khác. Có thể loại nhầm cảnh gần giống nhưng độc lập; đây là đánh đổi bảo thủ cần công khai.

![Ví dụ box và vùng đã gán nhãn](figures/05_yolo_box_coordinates.png)

### YOLO lưu một box như thế nào?

Một dòng nhãn YOLO có dạng:

```text
class_id  x_center  y_center  width  height
```

Tọa độ được chia cho chiều rộng/cao ảnh để nằm trong khoảng `[0, 1]`. Ví dụ minh họa: `0 0.36 0.465 0.22 0.21`. Class ID phải lấy đúng từ `data.yaml`; tuyệt đối không tự đoán thứ tự class. Khi đổi kích thước/flip ảnh, tọa độ box cũng phải biến đổi tương ứng.

---

## Slide 5 — Tiền xử lý ảnh: từ JPG đến tensor

![Quy trình resize, letterbox và chuẩn hóa ảnh](figures/04_preprocessing_letterbox.png)

### Các bước đang dùng

| Bước | Làm gì? | Vì sao? |
|---|---|---|
| 1. Decode | Đọc file ảnh, sửa orientation đã xác minh, chuyển RGB | Model nhận kênh màu theo thứ tự thống nhất |
| 2. Chuẩn bị nguồn | Ảnh caries/nướu lưu JPEG RGB, chất lượng 95, cạnh dài tối đa 1280; không phóng to ảnh nhỏ | Chuẩn hóa storage và giảm dung lượng mà vẫn giữ chi tiết nguồn |
| 3. Letterbox | Co ảnh theo cùng tỉ lệ vào canvas 640×640, phần trống được padding | Batch có cùng kích thước mà không kéo méo răng/box |
| 4. Tensor | Đổi pixel thành số thực và scale từ 0–255 về 0–1 | Phù hợp input số của mạng neural |
| 5. Augment khi train | Biến đổi ảnh và box trên bản train | Tạo biến thiên có kiểm soát để model ít phụ thuộc vào một điều kiện chụp |

**Lưu ý:** resize từ ảnh đã chuẩn bị và letterbox trong detector là hai công đoạn khác nhau. Ảnh chuẩn bị tối đa 1280 px; notebook detector dùng `imgsz=640` khi train/validation. Không có upsampling ở bước chuẩn bị nguồn.

---

## Slide 6 — Augmentation: tạo biến thể có kiểm soát

![Ví dụ flip và thay đổi sáng/màu](figures/06_augmentation_demo.png)

Augmentation là phép biến đổi **chỉ áp dụng khi huấn luyện**, nhằm mô phỏng một phần thay đổi về góc, sáng hoặc màu. Khi flip/scale/rotate ảnh, hộp nhãn cũng phải được cập nhật chính xác.

Trong các recipe hiện có, augmentation khác nhau theo nhánh/model. Caries/nướu có flip ngang, thay đổi HSV, scale/translate và mosaic theo cấu hình YOLO; nhánh calculus dùng recipe khác, trong đó có HSV, dịch/scale, flip ngang và augmentation của Ultralytics. Hình trên là **minh họa do script tạo**, không khẳng định mọi phép biến đổi trong hình đã chạy với đúng xác suất đó ở mọi thí nghiệm.

### Tại sao không augment validation/test?

Validation cần giữ phân phối đầu vào cố định để đo tiến bộ thực. Nếu biến đổi validation ngẫu nhiên thì điểm số mỗi lần chạy có thể đổi vì dữ liệu khác nhau, không chỉ vì model khác.

---

## Slide 7 — Thiết kế model: học từ pretrained rồi fine-tune

![Sơ đồ backbone, neck, head và luồng huấn luyện](figures/07_detector_model_design.png)

### YOLO hoạt động trực quan ra sao?

1. **Backbone** đọc ảnh và rút ra đặc trưng: cạnh, texture, hình dạng răng/nướu.
2. **Neck** trộn đặc trưng ở nhiều kích thước để vừa nhận vùng nhỏ vừa hiểu ngữ cảnh lớn.
3. **Detection head** đưa ra tọa độ box, class và confidence.
4. **Loss** phạt box lệch và class sai; YOLOv8 còn dùng Distribution Focal Loss (DFL) cho việc học vị trí box.
5. **Validation** ghép prediction với ground-truth theo IoU rồi tính precision, recall và AP.

### Vì sao pretrained?

Các detector được khởi tạo từ **weights đã học trên COCO**, rồi fine-tune trên ảnh nha khoa. Backbone có sẵn bộ lọc hình ảnh phổ quát như cạnh/texture nên không phải học mọi thứ từ random initialization. `YOLOv8n` là baseline gọn; không phải baseline “train from scratch”.

### So sánh nào thực sự đã chạy?

| Nhánh | Baseline | So sánh/ứng viên cải thiện | Ý nghĩa |
|---|---|---|---|
| Sâu răng | YOLOv8n pretrained | YOLO26n pretrained | Đổi model family/kiến trúc; giữ data split và protocol theo track đã công bố |
| Nướu | YOLOv8n pretrained | YOLO26n pretrained | So sánh detector cho cùng bài toán 3 class appearance |
| Cao răng | YOLOv8n pretrained | YOLOv8s pretrained | Tăng kích thước model trong cùng họ YOLOv8 |

Đây là **các so sánh model có căn cứ**, chưa phải phát minh một module mới riêng cho ảnh nha khoa. YOLO26 có paper kỹ thuật riêng; kết quả paper trên benchmark tổng quát không thể chuyển trực tiếp thành kỳ vọng điểm nha khoa của dự án.

**Nối với paper nhưng không nhận quá mức:** paper YOLO26 mô tả thiết kế hai head hỗ trợ suy luận end-to-end không cần NMS và bỏ DFL. Trong bài này ta dùng checkpoint `yolo26n.pt` và recipe fine-tune của dự án; chưa chạy ablation tắt/bật riêng NMS-free, DFL hay từng thành phần paper. Vì vậy kết luận hợp lệ là “so sánh YOLO26n với YOLOv8n trên nguồn nha khoa này”, không phải “đã chứng minh một kỹ thuật riêng trong paper làm tăng điểm”.

---

## Slide 8 — Quy trình train và chọn checkpoint

```mermaid
flowchart TD
    A[Khóa split + manifest] --> B[Load checkpoint pretrained]
    B --> C[Resize / augment train]
    C --> D[Forward: boxes + classes]
    D --> E[Loss và cập nhật weights]
    E --> F[Validate trên split cố định]
    F --> G{Có tiến bộ theo validation?}
    G -- Có --> H[Lưu checkpoint tốt nhất]
    G -- Chưa --> I[Early stopping / tiếp tục trong giới hạn]
    I --> C
    H --> J[Thu output, kiểm checksum, đọc metric và ảnh lỗi]
```

### Cấu hình chính đã dùng

| Chi tiết | Caries và nướu (tracks E0/E1) | Cao răng (notebooks 14.9n/14.9s) |
|---|---|---|
| Compute | Kaggle T4×2; hai task worker độc lập theo track | Kaggle T4; một worker cho mỗi notebook |
| Kích thước ảnh | 640 | 640 |
| Batch | 32 | 16 |
| Optimizer | AdamW, `lr0=0.001` | AdamW, `lr0=0.001`, `weight_decay=0.0005` |
| Epoch | tối đa 30, patience 8 | 60, cùng giao thức cho v8n/v8s |
| Seed | 42 | 42, deterministic bật |
| Khởi tạo | weights pretrained | weights pretrained |
| Theo dõi | validation, checkpoint, log và biểu đồ | validation, checkpoint định kỳ và manifest khóa |

Không dùng test để chọn checkpoint. Mỗi số trong phần kết quả là **validation metric**; đó chưa phải đánh giá cuối cùng trên test độc lập.

---

## Slide 9 — Kết quả đã thu thập

![Biểu đồ mAP50 và mAP50-95 trên validation](figures/08_validation_metrics.png)

### Bảng số liệu đầy đủ

| Nhánh | Model | Precision | Recall | mAP50 | mAP50–95 | Ghi chú |
|---|---|---:|---:|---:|---:|---|
| Sâu răng | YOLOv8n | 85.73% | 88.36% | 93.55% | 72.85% | 21 epoch hoàn tất |
| Sâu răng | YOLO26n | 84.89% | 90.32% | 94.16% | 73.20% | 21 epoch hoàn tất |
| Tình trạng nướu | YOLOv8n | 40.81% | 69.56% | 53.52% | 29.29% | 22 epoch; 3 class |
| Tình trạng nướu | YOLO26n | 43.87% | 62.53% | 54.37% | 28.70% | 19 epoch; 3 class |
| Cao răng | YOLOv8n | 54.82% | 50.73% | 49.25% | 21.08% | 60 epoch; split nhóm bảo thủ |
| Cao răng | YOLOv8s | 55.11% | 49.73% | 49.33% | 22.15% | 60 epoch; cùng manifest |

**Không so trực tiếp giữa các hàng khác nhánh:** bộ ảnh, độ khó, số class và split khác nhau. Chỉ so cặp model trong cùng nhánh, cùng split và protocol gần khớp.

### mAP50 là gì?

- Mỗi prediction box được đối chiếu với box đúng bằng **IoU** (Intersection over Union): diện tích phần giao chia diện tích phần hợp.
- Ở mAP50, prediction được xem là khớp vị trí nếu IoU ít nhất 0.50; thuật toán còn xếp confidence và tính precision-recall/AP.
- **mAP50–95** lấy trung bình AP ở nhiều ngưỡng IoU từ 0.50 đến 0.95. Điểm này nghiêm hơn về vị trí và kích thước hộp.
- Đây là metric **detection**, không phải accuracy phân loại, cũng không phải xác suất chẩn đoán đúng cho một bệnh nhân.

### Cách diễn giải thận trọng

- **Caries:** YOLO26n cao hơn YOLOv8n khoảng 0.61 điểm phần trăm mAP50 và 0.35 điểm mAP50–95. Cải thiện nhỏ trong một seed; chưa đủ chứng minh model mới luôn tốt hơn.
- **Nướu:** YOLO26n tăng mAP50 khoảng 0.85 điểm nhưng mAP50–95 giảm khoảng 0.59 điểm; trade-off giữa phát hiện ở ngưỡng rộng và định vị chặt hơn.
- **Cao răng:** YOLOv8s tăng khoảng 0.09 điểm mAP50 và 1.06 điểm mAP50–95 so với v8n. Tín hiệu nhỏ, một seed; đồng thời validation có ảnh dương tính và còn lặp cảnh nội bộ.

![Đường học thực tế từ các run đã thu thập](figures/09_training_curves.png)

*Đường học giúp phát hiện model còn tiến bộ hay đã chững. Không dùng độ cao đường của nhánh này để xếp hạng trực tiếp với nhánh khác.*

---

## Slide 10 — Nhìn trực tiếp prediction

![Prediction mosaic thực tế từ validation](figures/10_actual_validation_predictions.png)

Đây là ảnh `val_batch0_pred.jpg` được lưu từ các run Kaggle đã thu thập. Dùng để giải thích model vẽ box ra sao, xem box bỏ sót hoặc rộng/chật thế nào. Mosaic chỉ là **ví dụ định tính**; metric được tính trên toàn bộ validation split, không chỉ các ảnh minh họa.

### Cách đọc ảnh prediction

1. Chữ class là nhãn model dự đoán.
2. Box là vùng model cho rằng chứa đối tượng đó.
3. Confidence là độ tin cậy của prediction, không phải xác suất bệnh thật.
4. Box không khớp nhãn có thể do model sai, nhãn nguồn chưa chặt, vùng tổn thương nhỏ/mờ hoặc annotation chưa bao phủ hết.

---

## Slide 11 — Điểm mạnh, điểm yếu và mức độ tin cậy

| Nhánh | Bằng chứng mạnh hiện có | Điểm yếu cần nói thẳng |
|---|---|---|
| Sâu răng | 327 ảnh validation, 1,054 box; mAP cao trên split nguồn; đã kiểm tra lỗi theo kích thước vùng và ảnh biến đổi tổng hợp | Không phải ảnh selfie đại diện; 1 seed; nhóm ảnh quan sát được không xác nhận độc lập bệnh nhân; missing labels không là negative |
| Nướu | Có 3 class mô tả mức độ biểu hiện; 160 ảnh validation, 1,920 ROI; hai family detector đã so sánh | Metric thấp hơn caries; class imbalance rõ; class nguồn là appearance grouping, chưa phải chẩn đoán lâm sàng; mỗi ảnh/ROI không phải bệnh nhân độc lập |
| Cao răng | Cùng manifest để so YOLOv8n/v8s; có hash, group membership, learning curves và checkpoint checksum | Chỉ 350 train/239 validation; 496 ảnh train bị loại theo grouping; positive-only nên không đo specificity trên ảnh không có calculus; còn ảnh lặp bên trong validation |

**Các con số không chứng minh được:** độ chính xác lâm sàng, hiệu năng trên ảnh chụp điện thoại bất kỳ, độ nhạy/specificity thực tế, hoặc khả năng thay thế nha sĩ. Chúng là kết quả so sánh trên validation của các dataset nguồn.

---

## Slide 12 — Kết luận kỹ thuật và hướng trình bày

### Kết luận

1. Đã hoàn thành pipeline từ audit dữ liệu, chuẩn hóa class/box, split, train detector, thu checkpoint và so sánh validation.
2. **Sâu răng** là nhánh có metric validation mạnh nhất trong các nguồn hiện có.
3. **Nướu** là bài toán ba mức appearance, không nên gọi đơn giản là detector nhị phân “có/không viêm nướu”.
4. **Cao răng** là nhánh khó và dữ liệu sạch sau grouping còn hạn chế; điểm số cần được báo cáo cùng giới hạn positive-only và split.
5. Các cải thiện đang có là chọn kiến trúc/model size và kiểm soát dữ liệu. Chưa có cơ sở nói đã phát minh thuật toán mới hay đạt độ chính xác chẩn đoán.

### Bài nói mẫu 45 giây

> “Chúng em xây dựng ba detector riêng vì ba nguồn dữ liệu có schema và chất lượng annotation khác nhau. Trước khi train, nhóm kiểm tra mapping nhãn, hình học bounding box, ảnh trùng và giữ split riêng; đặc biệt nhánh cao răng dùng grouping để tránh đưa các ảnh/cảnh liên quan sang cả train lẫn validation. Sau đó chúng em dùng YOLOv8n pretrained làm baseline, so sánh YOLO26n ở sâu răng và nướu, còn cao răng so sánh v8n với v8s trên cùng manifest. Caries đạt mAP50 validation 93.55–94.16%; gingival appearance khoảng 53.52–54.37%; calculus khoảng 49.25–49.33%. Kết quả là source-validation, một seed, chưa phải đánh giá lâm sàng hay hiệu năng trên điện thoại.”

---

## Phụ lục A — Các cụm từ cần nhớ

| Từ | Nghĩa |
|---|---|
| Ground truth | Box/class được gán trong dataset và dùng làm chuẩn đối chiếu |
| IoU | Mức chồng lấp giữa box dự đoán và box chuẩn |
| Precision | Trong các box model đưa ra, tỷ lệ box khớp theo quy tắc đánh giá |
| Recall | Trong các box chuẩn, tỷ lệ model tìm được |
| AP | Diện tích dưới đường precision–recall cho một class |
| mAP | Trung bình AP qua các class |
| Pretrained | Weights đã học trước trên dataset khác; ở đây là khởi tạo COCO |
| Fine-tuning | Tiếp tục cập nhật weights pretrained trên ảnh nha khoa |
| Validation | Tập dùng theo dõi/chọn cấu hình; không phải test cuối cùng |
| Data leakage | Thông tin ảnh/cảnh quá giống lọt giữa train và validation/test, làm điểm có thể ảo cao |
| Letterbox | Resize giữ nguyên tỉ lệ và thêm padding để đủ kích thước đầu vào |
| Augmentation | Biến đổi dữ liệu train để đa dạng hóa ví dụ, đồng thời phải biến đổi box |

---

## Phụ lục B — Tài liệu và artifacts để kiểm tra lại

| Nội dung | Tệp/nguồn |
|---|---|
| Kế hoạch và quyết định dự án | [`KE_HOACH_DO_AN.md`](../../../KE_HOACH_DO_AN.md), [`docs/STATUS.md`](../../STATUS.md) |
| Data card, split, preprocessing | [`DATA_CARD.md`](../data_preparation/DATA_CARD.md) |
| YOLOv8n/YOLO26n caries + gum | [`E0_full_v4`](../../../data/runs/E0_full_v4/), [`E1_full_v4`](../../../data/runs/E1_full_v4/) |
| Phân tích detector sâu răng | [`post09/caries`](../post09/caries/) và [`caries_detector_matrix.csv`](../synthesis/caries_detector_matrix.csv) |
| Audit/split cao răng | [`calculus_grouped`](../calculus_grouped/README.md) |
| Kết quả cao răng | [`calculus_grouped/RESULTS.md`](../calculus_grouped/RESULTS.md) |
| Notebooks cao răng | [`notebooks/calculus`](../../../notebooks/calculus/) |
| Script tạo 10 hình của báo cáo này | [`generate_three_label_technical_figures.py`](../../../src/scripts/generate_three_label_technical_figures.py) |
| YOLO detection docs | [Ultralytics object detection](https://docs.ultralytics.com/tasks/detect/) |
| YOLO26 paper | [Ultralytics YOLO26: Unified Real-Time End-to-End Vision Models](https://arxiv.org/abs/2606.03748) |
| YOLO26 model docs | [Ultralytics YOLO26](https://docs.ultralytics.com/models/yolo26/) |

### Cách tái tạo hình

```powershell
.\.venv\Scripts\python.exe src/scripts/generate_three_label_technical_figures.py
```

Các file PNG là **hình thật** nếu lấy từ ảnh annotation/prediction đã lưu, hoặc được ghi rõ là **minh họa/schematic** nếu do script dựng để giảng giải. Hình không thay đổi dữ liệu hay kết quả train.
