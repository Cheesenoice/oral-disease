# Báo cáo quá trình nghiên cứu nhãn răng thưa và răng chen chúc

**Phạm vi:** tổng hợp quá trình chọn nhãn, tìm paper, kiểm tra dữ liệu, huấn luyện baseline và quyết định hướng tiếp theo. Báo cáo phân biệt rõ nhãn **răng thưa vùng răng cửa giữa** với **răng chen chúc**. Các chỉ số bên dưới là kết quả validation theo nhãn nguồn, không phải độ chính xác lâm sàng hay kết quả trên ảnh selfie điện thoại.

## 1. Kết luận nhanh

| Nhãn | Tình trạng hiện tại | Kết luận có thể báo cáo |
|---|---|---|
| **Răng chen chúc** (`crowded`) | Đã audit nhiều nguồn; đã huấn luyện detector một lớp trên GigiKita; đã có so sánh độ phân giải 640/960 px theo cùng lịch learning rate. | Kết quả tốt nhất hiện có trên validation GigiKita: **mAP50 66.63%, mAP50–95 30.70%** ở 640 px. Đây là baseline theo nhãn nguồn, một seed; chưa chứng minh tổng quát cho bệnh nhân hoặc ảnh điện thoại. |
| **Răng thưa giữa hai răng cửa giữa hàm trên** (`midline diastema`) | Có baseline OCCLSAL hai lớp và audit thêm Dental App v8. Validation hỗ trợ quá nhỏ; chưa có detector frontal ổn định. | OCCLSAL ghi AP50 **83.0%**, nhưng chỉ có **6 hộp validation**. Dental App v8 có 2 hộp `diastema` và 5 hộp `spacing` ở validation. Chưa đủ căn cứ để nói model răng thưa dùng được. |
| **Khoảng thưa nói chung** (`spacing`) | Có trong một số bộ nguồn, nhưng không đồng nghĩa hoàn toàn với `midline diastema`. | Giữ tách biệt khi thống kê và huấn luyện. Chưa có protocol gán nhãn thống nhất để gộp thành một lớp. |

**Kết luận sản phẩm:** hiện chưa có một model đã được chứng minh phát hiện ổn định cả răng thưa và răng chen chúc trên ảnh chụp nhanh từ điện thoại. Phần đã hoàn thành là baseline nghiên cứu và quy trình audit. Không gộp các nhãn chỉ để làm đẹp số liệu.

## 2. Định nghĩa nhãn và phạm vi bài toán

| Nhãn trong báo cáo | Cách hiểu dùng để nghiên cứu | Vùng cần khoanh | Điều không được suy diễn |
|---|---|---|---|
| `midline_diastema` | Khe hở nhìn thấy giữa hai răng cửa giữa hàm trên. Đây là một trường hợp cụ thể của răng thưa. | Theo phương pháp tham khảo của paper, box bao vùng hai răng cửa giữa và khe giữa chúng; bộ OCCLSAL hiện có box hẹp quanh khe. | Không suy ra nguyên nhân, mức độ điều trị hay mọi dạng khe thưa ở các răng khác. |
| `spacing` / `spaced` | Khoảng trống giữa các răng theo định nghĩa của từng nguồn dữ liệu. | Giữ box và tên lớp gốc cho tới khi có quy tắc thống nhất. | Không tự đổi thành `midline_diastema`; không coi `misaligned` là `crowded`. |
| `crowded` | Răng chen chúc theo nhãn của nguồn dữ liệu; thường thể hiện răng chen lấn/chồng lấp hoặc lệch vị trí. | Các nguồn đang khác nhau: có bộ box từng răng, có bộ box vùng chen chúc. Chưa thống nhất thành một quy tắc lâm sàng duy nhất. | Không tự gọi là bệnh nha chu, không phân độ chen chúc, và không khẳng định tất cả box đều ở răng trước. |
| `malposition_present` | Nhãn rộng chỉ tình trạng răng sai vị trí trong bộ visible-alignment. | Theo box nguồn. | Không đồng nhất với `crowded`: sai vị trí có thể gồm nhiều dạng khác nhau. |

Paper YOLOv11 năm 2026 mô tả **răng thưa giữa** là khe giữa hai răng cửa giữa hàm trên. Phân tích theo góc chụp trong nghiên cứu đó cho thấy diastema có ảnh frontal, trong khi ví dụ crowding của họ gần như nằm ở góc occlusal. Vì vậy hai nhãn cần được báo cáo riêng theo view; không thể lấy điểm trên ảnh occlusal rồi gọi là độ chính xác selfie chính diện. [Paper YOLOv11 về malocclusion](https://www.mdpi.com/2304-6767/14/1/60)

## 3. Quy trình nghiên cứu đã đi qua

```mermaid
flowchart TD
    A[Đặt yêu cầu: ảnh miệng chụp bằng điện thoại, kết quả có bounding box] --> B[Chốt hai mục tiêu riêng: midline diastema và crowded]
    B --> C[Tìm paper và dataset có đúng nhãn, góc chụp, quyền sử dụng]
    C --> D[Audit OCCLSAL v3: dữ liệu có hai lớp đúng tên]
    D --> E[Chạy YOLO11n/YOLO11s baseline trên split nguồn]
    E --> F{Kết quả có đủ đại diện cho selfie frontal không?}
    F -->|Không: ảnh occlusal, validation rất nhỏ| G[Giữ làm baseline theo nguồn, không coi là model phone-ready]
    F -->|Cần thêm nguồn| H[Audit các archive GigiKita, FIPDZ, Dental App]
    H --> I[Phát hiện overlap giữa GigiKita và FIPDZ; không gộp split]
    I --> J[Chọn một nguồn crowding riêng: GigiKita train + validation]
    J --> K[Nhóm ảnh gần trùng, loại dư thừa, cách ly nhóm nhãn xung đột]
    K --> L[Khóa manifest và split train/validation; để test đóng]
    L --> M[YOLO11s 640 baseline]
    M --> N[YOLO11s 960 candidate]
    N --> O[Phát hiện lịch train khác nhau nên chưa so được độ phân giải]
    O --> P[Chạy matched control 640: cùng 37 epochs và lịch learning rate]
    P --> Q[So sánh metrics, checkpoint, overlays và ghi giới hạn]
    Q --> R[Giữ 640 làm candidate tạm thời vì mAP gần ngang, train nhanh hơn]
```

### Hai nhánh nhãn hiện không ở cùng một mức hoàn thiện

```mermaid
flowchart LR
    A[Ảnh trong miệng] --> B[Răng thưa giữa]
    A --> C[Răng chen chúc]
    B --> B1[OCCLSAL: có nhãn diastema, nhưng view occlusal và chỉ 6 hộp validation]
    B --> B2[Dental App v8: 20 hộp diastema train, 2 validation]
    B1 --> B3[Chưa đủ dữ liệu để kết luận model ổn định]
    B2 --> B3
    C --> C1[GigiKita: nguồn crowding lớn hơn]
    C --> C2[FIPDZ: cùng nhãn crowded, nhưng có nhiều cảnh gần trùng với GigiKita]
    C1 --> C3[Không trộn nguồn/split; tạo manifest riêng trên GigiKita]
    C2 --> C3
    C3 --> C4[Đã train YOLO11s 640/960 matched comparison]
```

## 4. Dữ liệu đã kiểm tra

### 4.1 OCCLSAL ORTHO AI v3 — baseline ban đầu cho cả hai lớp

Đây là bộ COCO do người dùng cung cấp, được giữ nguyên archive và fingerprint. Export khai báo giấy phép **CC BY 4.0** trong metadata nguồn; đây là tuyên bố của nguồn, không phải xác minh độc lập quyền sở hữu mọi ảnh.

| Split | Ảnh | Họ tên file tạm tính | Box `Midline diastema` | Box `Crowding` |
|---|---:|---:|---:|---:|
| Train | 834 | 142 | 183 | 615 |
| Validation | 42 | 42 | 6 | 36 |
| Test | Không đọc | — | — | — |

Audit hình ảnh cho thấy các ảnh được xem là **occlusal**, không phải ảnh frontal chuẩn cho demo nhe răng. Một số box crowding nằm ở răng sau; validation có các ảnh nhìn giống nhau dù filename khác nhau. Kiểm tra dHash đánh dấu 210 cặp train-validation cần rà soát, liên quan 12 ảnh validation. Không có patient ID để xác minh độc lập.

Đã chạy các baseline YOLO11 trên split nguồn:

| Mô hình | Input / batch | mAP50 tổng | mAP50–95 tổng | AP50 diastema | AP50 crowding | Hỗ trợ validation |
|---|---|---:|---:|---:|---:|---|
| YOLO11n | 640 / 16 | 70.01% | 32.89% | 83.0% | 57.0% | 6 diastema và 36 crowding boxes |
| YOLO11s | 640 / 16 | 66.69% | 33.73% | 69.9% | 63.5% | Cùng split nguồn |
| YOLO11n | 960 / 8 | 56.60% | 33.54% | 61.0% | 52.2% | Batch cũng đổi nên không cô lập được ảnh hưởng resolution |

Đây là số liệu source-validation. AP50 diastema 83.0% nghe cao nhưng chỉ dựa trên sáu hộp; không nên trình bày như kết quả chắc chắn. Chi tiết: [source audit](SOURCE_AUDIT.md), [OCCLSAL baseline](OCCLUSAL_BASELINE_RESULTS.md), [so sánh model](OCCLUSAL_COMPARISON_RESULTS.md), [đóng giai đoạn OCCLSAL](ALIGNMENT_STAGE_CLOSEOUT_2026-11-18.md).

### 4.2 Bộ `Dental.v1-dataset-version-2.yolov8.zip` — broad visible-alignment baseline

Bộ này khai báo CC BY 4.0 và có nhiều ảnh view khác nhau. Hai lớp gốc là **`gap_or_spacing`** và **`malposition_present`**. Đây là tên lớp rộng của nguồn, không tương đương hoàn toàn với diastema và crowding đã định nghĩa ở mục 2.

| Split | Ảnh view | Box `gap_or_spacing` | Box `malposition_present` |
|---|---:|---:|---:|
| Train | 15,034 | 8,225 | 4,161 |
| Validation | 477 | 215 | 149 |
| Test | Loại khỏi package/training | — | — |

Có 3,818 nhóm filename-derived ở train; cách nhóm này không chứng minh patient-disjointness. Metadata phiên bản và README của archive không hoàn toàn nhất quán. Audit cũng ghi nhận ảnh khuôn mặt nhận dạng được và ảnh có giao diện điện thoại; package dùng filename dạng hash nhưng pixel không được ẩn danh. Hai mô hình YOLO11 đã chạy:

| Mô hình | Best epoch / epochs | Precision | Recall | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|---:|
| YOLO11n, COCO pretrained | 37 / 46 | 50.47% | 41.43% | 41.30% | 18.31% |
| YOLO11s, COCO pretrained | 24 / 32 | 50.21% | 46.62% | 44.09% | 20.85% |

YOLO11s tăng mAP50 2.80 điểm phần trăm so với YOLO11n trong lần chạy này, nhưng đây là một seed mỗi model. Kết quả thấp và nhãn broad nên chỉ dùng làm baseline; không diễn giải thành model midline-diastema/crowding chính xác. Có kế hoạch cross-view transfer 16.19 trong hồ sơ, nhưng không dùng kết quả đó để kết luận ở báo cáo này. Chi tiết: [audit dữ liệu visible alignment](DENTALMATES_VISIBLE_DATASET_AUDIT_2026-11-18.md), [kết quả YOLO11](VISIBLE_ALIGNMENT_RESULTS_2026-11-18.md).

### 4.3 Ba archive bổ sung — chọn dữ liệu crowding và giữ riêng spacing

Ba archive được người dùng đưa vào và **di chuyển** vào khu vực raw bất biến; checksum trước/sau khi di chuyển trùng nhau. Chỉ audit train/validation; không đọc test.

| Bộ dữ liệu | Train / validation | Nhãn liên quan và box train/validation | Quyết định |
|---|---:|---|---|
| GigiKita `discloration and 6 cases` v1 | 5,559 / 1,584 ảnh | `crowded`: 4,045 / 1,239 boxes; dataset còn sáu nhãn khác | Chọn làm nguồn crowding duy nhất cho nhánh mới vì có hỗ trợ lớn hơn; không trộn validation với nguồn khác. |
| Dental Examination `crowded-teeth-fipdz` v1 | 801 / 147 ảnh | `Crowded`: 1,332 / 231 boxes | Không gộp với GigiKita: audit phát hiện nhiều nhóm ảnh dHash giống nhau và có cặp chéo train/validation. |
| Dental App v8 | 117 / 30 ảnh | `diastema`: 20 / 2; `spacing`: 77 / 5 boxes | Giữ làm nguồn khảo sát răng thưa riêng; chưa đủ validation để huấn luyện/đánh giá có ý nghĩa. Nguồn không có class `crowded`. |

Trong so sánh GigiKita–FIPDZ, có 625 nhóm equal-dHash; 203 nhóm chứa ít nhất một ảnh train và một ảnh validation khi xét chéo hai nguồn. Đây là dấu hiệu ảnh giống nhau cần ngăn leakage, không đồng nghĩa 625 cặp đã được xác nhận trùng tuyệt đối. Vì vậy chọn một nguồn cho model crowding, không cộng dữ liệu và không ghép các split nguồn như thể độc lập.

Các export khai báo CC BY 4.0 trong metadata Roboflow, nhưng nguồn không cung cấp protocol chụp, patient ID hay hướng dẫn gán nhãn; license vẫn là tuyên bố của uploader. Overlays cho thấy các bộ dùng nhiều view và box có thể khoanh từng răng, không nhất thiết cùng nghĩa “khoanh toàn bộ vùng chen chúc”. Chi tiết: [external audit 16.20](EXTERNAL_ALIGNMENT_CANDIDATE_AUDIT_2026-11-18.md), [nghiên cứu nguồn/paper](PUBLIC_CROWDING_DATA_RESEARCH_2026-11-18.md).

## 5. Quy trình tạo tập crowding dùng cho notebook 16.21–16.23

1. **Chỉ lấy GigiKita train + validation.** Source test được loại khỏi derivative và không được đọc.
2. **Giữ nhãn một lớp `crowded`.** Không đổi thành chẩn đoán lâm sàng; không coi các ảnh không có box là răng khỏe về mặt lâm sàng.
3. **Kiểm tra ảnh/nhãn và nhóm gần trùng.** Tập đầu vào train/validation có 7,143 ảnh; phát hiện 225 nhóm exact/strong-visual duplicate, loại 265 ảnh dư thừa và cách ly 5 nhóm có annotation xung đột.
4. **Tạo split cố định sau grouping.** Seed 51324, phân tầng theo có/không có nhãn `crowded`; manifest khóa train/validation và SHA-256 được ghi trong notebook và run summary.
5. **Kiểm integrity.** Final derivative có 5,516 train và 1,357 validation; không trùng group giữa split, không malformed box, không thiếu cặp ảnh-label. Có 2,224/571 ảnh dương tính và 4,165/1,093 boxes.
6. **Train và so sánh có kiểm soát.** Baseline cũ 16.21 không khớp lịch train với 16.22, nên không dùng cặp đó để kết luận resolution. Notebook 16.23 chạy lại 640 px với lịch giống 960 px.

```mermaid
flowchart TD
    A[GigiKita source v1: chỉ train + validation] --> B[Giữ nguyên nhãn crowded]
    B --> C[Hash / pHash / ORB để gom ảnh giống]
    C --> D[Loại 265 ảnh dư, cách ly 5 nhóm xung đột]
    D --> E[Seed 51324: khóa split sau grouping]
    E --> F[Train 5,516 ảnh / 4,165 boxes]
    E --> G[Validation 1,357 ảnh / 1,093 boxes]
    E -. test nguồn không đọc, không đưa vào .-> H[Test giữ đóng]
    F --> I[YOLO11s COCO pretrained]
    G --> I
    I --> J[16.21: 640 px baseline cũ]
    I --> K[16.22 v2: 960 px candidate]
    J --> L[Nhận ra lịch train khác nhau]
    K --> L
    L --> M[16.23 v1: 640 px matched control]
    M --> N[37 epochs, cùng LR, seed, optimizer, batch, augment]
```

## 6. Kết quả crowding sau khi ghép đúng protocol

| Run | Input | Epochs | Precision | Recall | mAP50 | mAP50–95 | Thời gian training cell |
|---|---:|---:|---:|---:|---:|---:|---:|
| 16.21 v4, baseline cũ | 640 px | 37 CSV rows; config/lịch cũ | 61.56% | 61.48% | 62.82% | 27.44% | 0.888 h |
| 16.22 v2, candidate | 960 px | 37 | 65.56% | 63.49% | 65.95% | 30.69% | 1.536 h |
| **16.23 v1, matched control** | **640 px** | **37** | **64.18%** | **65.07%** | **66.63%** | **30.70%** | **0.761 h** |

16.21 và 16.22 ban đầu có chênh lệch `epochs/time` và cosine LR nên không thể nói độ phân giải làm điểm tăng. Trong cặp 16.22–16.23, ba cột `lr/pg0`, `lr/pg1`, `lr/pg2` trùng nhau qua đủ 37 epochs; thay đổi model-training chính là `imgsz` 960 so với 640. 640 có mAP50–95 cao hơn **0.01 điểm phần trăm** và train cell mất khoảng một nửa thời gian, nhưng precision thấp hơn 1.38 điểm và recall cao hơn 1.57 điểm. Không xem chênh lệch một seed này là bằng chứng 640 chính xác hơn. Chọn 640 làm candidate tạm thời vì hiệu quả huấn luyện; chưa đo latency, RAM hay nhiệt trên điện thoại.

Xem [baseline và resolution report](GIGIKITA_CROWDING_BASELINE_2026-11-18.md), [notebook 16.21](../../../notebooks/alignment/16_21_gigikita_crowding_yolo11s_baseline.ipynb), [notebook 16.22](../../../notebooks/alignment/16_22_gigikita_crowding_yolo11s_960_resolution_control.ipynb), [notebook 16.23](../../../notebooks/alignment/16_23_gigikita_crowding_matched_640_control.ipynb), và artifacts [640](../../../data/runs/alignment_gigikita_crowding_640_matched_v1/) / [960](../../../data/runs/alignment_gigikita_crowding_960_v2/).

## 7. Kết luận riêng cho nhãn răng thưa

Răng thưa là nhánh chưa hoàn tất. OCCLSAL có đúng tên nguồn `Midline diastema` và baseline AP50 83%, nhưng chỉ có sáu boxes validation và view occlusal. Dental App v8 có 20 hộp train/2 validation cho `diastema`, 77/5 cho `spacing`; đó là support quá ít để đo khả năng tổng quát. Hai nhãn này cũng không được tự động gộp vì một nhãn là khe giữa cửa giữa, nhãn kia có thể là khoảng thưa ở nhiều vị trí.

Paper YOLOv11 báo AP50 frontal diastema cao trên cohort riêng, nhưng dữ liệu 5,854 ảnh của nghiên cứu không mở công khai để tái lập; không lấy con số paper làm thành tích nhóm. OMNI có ảnh frontal và báo cáo nha sĩ, nhưng hiện audit không xác nhận quyền tái phân phối; pilot nhãn còn provisional và chưa có validation độc lập. Vì vậy chưa upload OMNI lên Kaggle và chưa dùng kết quả đó làm metric.

## 8. Hạn chế và cách trình bày trước hội đồng

- Các metric là **validation theo annotation của từng nguồn**, không phải accuracy trên bệnh nhân hoặc độ chính xác chẩn đoán.
- GigiKita/FIPDZ/Dental App không có patient ID, acquisition protocol hay annotation guide đủ để chứng nhận patient-level independence.
- “Không có box `crowded`” chỉ là âm tính theo annotation nguồn; không phải kết luận khỏe. Bộ dữ liệu nhiều lớp không được dùng làm negative lâm sàng cho lớp khác nếu không có nhãn đầy đủ.
- Kết quả crowding hiện là một detector **một lớp**. OCCLSAL là baseline khác, có hai lớp `Crowding` và `Midline diastema`; broad visible-alignment là benchmark khác với `gap_or_spacing` và `malposition_present`. Không gộp metrics giữa các bài toán.
- Mosaics validation được xem mẫu, cho thấy một số box khớp rộng và một số box partial/loose. Đây là nhận xét định tính, không phải tỷ lệ lỗi.
- Test nguồn chưa mở. Mọi so sánh hiện dùng validation đã tham gia chọn model; kết luận độc lập cuối cùng vẫn cần protocol đánh giá được khóa trước.
- Kaggle v1 của notebook 16.23 có một dòng thông tin đầu in 960 do hằng số cũ; lệnh `model.train(imgsz=640)`, trainer args và summary đều xác nhận run thực tế là 640. Notebook local đã sửa dòng hiển thị này.

## 9. Trạng thái và bước hợp lý tiếp theo

| Việc | Trạng thái |
|---|---|
| Baseline OCCLSAL cho hai lớp nguồn | Hoàn thành; chỉ là nguồn occlusal nhỏ |
| Broad visible-alignment baseline | Hoàn thành; điểm thấp và nhãn rộng |
| Audit GigiKita/FIPDZ/Dental App | Hoàn thành train/validation-only; không gộp các nguồn có duplicate risk |
| Detector source-defined crowding trên GigiKita | Hoàn thành; candidate 640 px tạm thời |
| Detector midline diastema dùng dữ liệu frontal đủ lớn | Chưa hoàn thành; dữ liệu hợp lệ và validation đang thiếu |
| Test nguồn / ảnh cá nhân | Chưa mở trong thí nghiệm crowding này |

Nếu tiếp tục, việc có giá trị nhất là **xây tập frontal răng thưa với định nghĩa box thống nhất, quyền sử dụng rõ, grouping theo người/ảnh và validation đủ support**, trước khi thử thêm model. Với crowding, muốn tuyên bố 640 thắng ổn định cần chạy seed thứ hai theo protocol khóa trước. Không cần thêm kiến trúc chỉ để tăng số notebook; một phép lặp có kiểm soát có giá trị hơn một model sweep trên cùng validation.

## 10. Tài liệu và nguồn

- [Audit OCCLSAL và quy tắc frontal](SOURCE_AUDIT.md)
- [Audit ba archive bổ sung, overlays và duplicate candidates](EXTERNAL_ALIGNMENT_CANDIDATE_AUDIT_2026-11-18.md)
- [Tìm kiếm public data và paper](PUBLIC_CROWDING_DATA_RESEARCH_2026-11-18.md)
- [Kết quả broad visible-alignment](VISIBLE_ALIGNMENT_RESULTS_2026-11-18.md)
- [Kết quả OCCLSAL YOLO baseline](OCCLUSAL_BASELINE_RESULTS.md) và [so sánh](OCCLUSAL_COMPARISON_RESULTS.md)
- [Report crowding 640/960 matched](GIGIKITA_CROWDING_BASELINE_2026-11-18.md)
- [Nebiaj et al. (2026), YOLOv11 malocclusion](https://www.mdpi.com/2304-6767/14/1/60)
- [Hertig et al. (2025), định lượng crowding qua ảnh trong miệng](https://academic.oup.com/ejo/article/47/3/cjaf025/8139825)
- [Wang et al. (2026), DCC-Net](https://pubmed.ncbi.nlm.nih.gov/41572857/)
- [OCCLSAL Roboflow Universe](https://universe.roboflow.com/mgr-cde-ai/occlsal-ortho-ai)
- [GigiKita `discloration and 6 cases` v1](https://universe.roboflow.com/gigikita/discloration-and-6-cases-yaubs/dataset/1)
- [Dental App v8](https://universe.roboflow.com/dental-app/dental-app/dataset/8)
- [Crowded Teeth FIPDZ v1](https://universe.roboflow.com/dental-examination/crowded-teeth-fipdz-o7tqa/dataset/1)
