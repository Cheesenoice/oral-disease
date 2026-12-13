# Báo cáo dữ liệu: nhãn răng chen chúc và khe thưa

> **Mục đích:** giải thích dữ liệu lấy từ đâu, vì sao không trộn tất cả vào một bộ, nhãn được đọc và kiểm tra ra sao, EDA phát hiện gì, và bộ nào thực sự đi vào thí nghiệm crowding. Các ví dụ ảnh dùng annotation nguồn để học quy trình; không phải bác sĩ xác nhận và không phải dự đoán model.

## 1. Tóm tắt quyết định

![Quy trình xử lý dữ liệu](data_process/figures/01_data_workflow.png)

**Không ghép tất cả archive thành một dataset đa nguồn.** Các bộ có nhãn gần tên nhau nhưng khác cách vẽ box, góc ảnh và điều kiện chia split. Sau audit, nhánh crowding dùng duy nhất GigiKita v1, sau deduplication và khóa lại train/validation. Dental App giữ riêng cho khảo sát `diastema` và `spacing`; OCCLSAL và nhãn rộng `gap_or_spacing`/`malposition_present` cũng là các thí nghiệm riêng.

Đây là quyết định giữ dataset **có thể giải thích và tái lập**, không phải bỏ mất dữ liệu: các nguồn chưa tương thích vẫn được ghi nhận, so sánh, và giữ nguyên trong archive.

---

## 2. Data được lấy và lưu như thế nào?

Các archive Roboflow dưới đây do chủ dự án cung cấp từ Downloads. Archive được **move** vào `data/raw/alignment_external/`, giữ bất biến và tính SHA-256. Metadata nguồn khai báo CC BY 4.0; đây là tuyên bố của uploader, không phải kiểm chứng độc lập quyền sở hữu từng ảnh.

| Nguồn | Nội dung nhãn gốc | Ảnh train / valid nguồn | SHA-256 archive |
|---|---|---:|---|
| [GigiKita v1](https://universe.roboflow.com/gigikita/discloration-and-6-cases-yaubs/dataset/1) | `calculus`, `caries`, `crowded`, `discoloration`, `gingivitis`, `hypodontia`, `openbite` | 5.559 / 1.584 | `3cfa9499e0fe563b487a4db6a357668da75068ea3726e1f384fc6dedf74049d3` |
| [FIPDZ v1](https://universe.roboflow.com/dental-examination/crowded-teeth-fipdz-o7tqa/dataset/1) | `Crowded - v1 2025-10-29 10-35am` | 801 / 147 | `81506f74f33086e680cc37b45d9bd726be0de27f569f5ae1aa6bdc5cb23213df` |
| [Dental App v8](https://universe.roboflow.com/dental-app/dental-app/dataset/8) | `calculus`, `caries`, `cavity`, `diastema`, `spacing`, `stains` | 117 / 30 | `d820a29cf7802ba8bc9c34b6270f3dcacb9625c3c945b7f4002210821302e42f` |

Ngoài ba archive đó, dự án từng chạy các baseline riêng:

| Bộ/track cũ | Nhãn liên quan | Ảnh train / validation | Vai trò |
|---|---|---:|---|
| OCCLSAL ORTHO AI v3 | `Midline diastema`, `Crowding` | 834 / 42 | Baseline hai lớp theo export COCO; validation rất nhỏ |
| Dental visible alignment | `gap_or_spacing`, `malposition_present` | 15.034 / 477 | Baseline theo nhãn rộng của nguồn, không phải diastema/crowding thuần |

Không cộng metric giữa các hàng vì khác ảnh, label schema, split và bài toán. Các đường dẫn chi tiết, notebook và metric nằm trong [báo cáo quy trình chỉnh nha](BAO_CAO_QUA_TRINH_RANG_THUA_CHEN_CHUC_VI.md) và [báo cáo kỹ thuật](BAO_CAO_KY_THUAT_CHEN_CHUC_KHE_THUA.md).

---

## 3. EDA: quy mô và mất cân bằng nhãn

![Quy mô ảnh và số box theo nhãn](data_process/figures/02_source_and_label_eda.png)

Biểu đồ bên trái là số ảnh nguồn theo split; bên phải là **số box**, không phải số người. Số box gốc liên quan:

| Nguồn / class gốc | Train boxes | Validation boxes | Nhận xét |
|---|---:|---:|---|
| GigiKita `crowded` | 4.045 | 1.239 | Có volume lớn nhất cho crowding |
| FIPDZ `Crowded` | 1.332 | 231 | Nhỏ hơn; ảnh và box có cảnh trùng với GigiKita |
| Dental App `diastema` | 20 | 2 | Chưa đủ support validation để đánh giá ổn định |
| Dental App `spacing` | 77 | 5 | Giữ riêng với diastema; validation vẫn rất ít |
| OCCLSAL `Midline diastema` / `Crowding` | 183 / 615 | 6 / 36 | Nguồn khác, phần lớn ảnh dạng occlusal |
| Visible `gap_or_spacing` / `malposition_present` | 8.225 / 4.161 | 215 / 149 | Nhãn rộng, không tương đương lớp cụ thể |

GigiKita là nguồn có support crowding tốt nhất trong những nguồn đã audit. Ngược lại, số box validation của diastema/spacing quá thấp để đưa ra một kết luận chắc chắn. Một metric cao trên vài box có thể dao động rất mạnh khi chỉ thêm hoặc bớt một ảnh.

![EDA kích thước và tỉ lệ ảnh](data_process/figures/03_image_geometry_eda.png)

Kích thước và tỉ lệ ảnh khác nhau đáng kể giữa các export. Vì vậy pipeline giữ nguyên tỉ lệ ảnh bằng resize/letterbox, không kéo méo ảnh. Một số ảnh có thể là các view hàm trên/dưới, cận cảnh hoặc ảnh frontal; cùng một nhãn do đó không nhất thiết có cùng điều kiện quan sát.

---

## 4. Đọc và xử lý nhãn

### 4.1 Giữ nguyên ý nghĩa class nguồn

- GigiKita có 7 class; nhánh thí nghiệm lọc class `crowded` và ánh xạ thành class duy nhất `0` trong dataset YOLO đầu ra.
- FIPDZ chỉ có một class `Crowded` trong export của nó.
- Dental App có `diastema` và `spacing` riêng; không gộp hai nhãn thành `tooth gap`.
- `gap_or_spacing` và `malposition_present` là tên lớp rộng. Không tự đổi chúng thành `diastema` hoặc `crowded`.
- Box không có trong annotation không có nghĩa bệnh nhân khỏe. Nó chỉ cho biết export không ghi nhận box đó; không dùng nhãn thiếu làm negative lâm sàng.

### 4.2 Parser và quy tắc hình học

Audit đọc class names và thứ tự class từ YAML/metadata nguồn trước khi parse file label. Với YOLO detection, mỗi dòng thường là `class_id x_center y_center width height`, tọa độ đã chuẩn hóa trong `[0,1]`. Với YOLO segmentation, parser nhận diện dãy điểm polygon riêng; chỉ khi vẽ overlay audit mới lấy min/max của polygon để tạo box bao. **Polygon và nhãn file gốc không bị ghi đè thành box mới.** Với OCCLSAL COCO, category ID được đối chiếu bằng tên category thay vì đoán index.

Kiểm tra gồm:

1. Ảnh decode được và có file label tương ứng.
2. Không có orphan label, class ID ngoài danh mục, tọa độ NaN/Inf hoặc box âm/rỗng.
3. Tọa độ normalized nằm trong giới hạn; box nằm trong ảnh theo convention của export.
4. Box được vẽ overlay lên ảnh để kiểm tra view và phạm vi khoanh.
5. Lưu class counts, số box, kích thước ảnh, split, SHA-256 và dHash vào manifest audit.

Kết quả audit 8.238 ảnh train/validation của ba archive: tất cả ảnh decode được, đủ cặp image-label, không có class ID hoặc hình học box lỗi sau khi parser xử lý riêng polygon. Phát hiện 17.256 dòng box + 9 polygon ở GigiKita, 616 box + 4 polygon ở Dental App, và 1.563 box ở FIPDZ.

---

## 5. Vì sao không ghép GigiKita và FIPDZ?

![Kết quả rà ảnh gần trùng và khác biệt box](data_process/figures/04_duplicate_and_merge_decision.png)

Quy trình dò trùng gồm SHA-256 cho file byte-identical, dHash 64-bit để tìm ảnh giống về diện mạo, sau đó ORB/contact sheet để ưu tiên rà các cặp gần giống. Hash cảm nhận chỉ tạo **ứng viên**; không tự khẳng định cùng bệnh nhân hoặc cùng lần chụp.

Kết quả rà cross-source ghi nhận 644 cặp equal-dHash, trong đó 642 cặp được xếp strong visual candidates; 206 cặp có ảnh nằm ở train của một nguồn và validation của nguồn kia. Khi so các cặp khớp hình, box-count agreement chỉ 54,4% dù target presence agreement là 100%. Điều này cho thấy hai nguồn thường cùng đánh dấu “có crowding” nhưng không thống nhất số box/phạm vi annotation. Một số cặp có box overlap, nhưng không đủ để xem hai export như một protocol thống nhất.

Vì vậy:

- Không cộng train của GigiKita với validation của FIPDZ.
- Không nhập 2 vocabulary thành một lớp duy nhất rồi coi box là đồng nhất.
- Chọn một nguồn chính cho crowding: GigiKita v1.
- FIPDZ và Dental App giữ làm nguồn khảo sát riêng, không thêm vào thí nghiệm GigiKita.

### Vì sao còn phải deduplicate trong GigiKita?

Trong train/valid nguồn có 225 nhóm ảnh trùng/near-duplicate mạnh. Sau kiểm tra, derivative bỏ 265 ảnh dư và cách ly 5 nhóm có annotation mâu thuẫn. Đây là bước ngăn cùng cảnh xuất hiện hai lần trong các split. Không có patient ID, nên không gọi split này là độc lập theo người.

---

## 6. Tạo dataset crowding cuối cho train

Chỉ lấy phần GigiKita `train` và `valid` nguồn; test nguồn không được đọc. Sau grouping và cách ly conflict, split mới được tạo theo seed 51324, stratify theo target presence. Kết quả đã khóa:

| Split cuối | Ảnh | Ảnh có `crowded` | Box `crowded` |
|---|---:|---:|---:|
| Train | 5.516 | 2.224 | 4.165 |
| Validation | 1.357 | 571 | 1.093 |
| **Tổng** | **6.873** | **2.795** | **5.258** |

Có 0 group duplicate đã phát hiện nằm chung giữa train/validation; 0 box lỗi; 0 cặp image-label bị thiếu. Manifest SHA-256: `44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488`. Đây là derivative **một lớp**; các class khác trong GigiKita không đi vào output detector crowding.

Các ảnh không chứa box crowding chỉ là negative theo annotation crowding của export sau lọc. Không được trình bày rằng chúng “không có bệnh răng miệng” vì dataset vốn có nhiều class nhưng nhánh này chỉ kiểm tra crowding.

---

## 7. Ví dụ ảnh và box theo nhãn

![Ví dụ ảnh rõ theo class và nguồn](data_process/figures/05_clear_labeled_examples.png)

Các ảnh trên được crop quanh vùng răng để dễ nhìn; box màu là annotation đã có trong nguồn. Hai ảnh Dental App được lấy từ train để minh họa vì validation chỉ có 2 box diastema và 5 box spacing. Ảnh ví dụ không phải ground truth được nha sĩ xác nhận và không phải kết quả dự đoán model.

Điểm quan sát khi xem ví dụ:

- Box crowding GigiKita và FIPDZ có thể khoanh các vùng răng khác nhau; tên lớp giống nhau chưa chứng minh quy tắc gán box giống nhau.
- `diastema` tập trung box vào khoảng giữa răng cửa giữa.
- `spacing` có thể đánh dấu nhiều khoảng hở; một ảnh có thể đồng thời mang nhiều box.
- Có thể có khác biệt view, vùng ảnh, ánh sáng, chất lượng và cách crop giữa các nguồn.

---

## 8. Artifact và tái tạo EDA

- [Audit nguồn và class schema](EXTERNAL_ALIGNMENT_CANDIDATE_AUDIT_2026-11-18.md).
- [Manifest ảnh train/validation audit](external_candidates_2026-11-18/train_valid_image_manifest.csv).
- [Summary số lượng, parser và near-duplicate](external_candidates_2026-11-18/audit_summary.json).
- [Crowding manifest và split cuối](../../../data/processed/alignment_crowding_gigikita_v1/manifest.csv).
- [Báo cáo baseline và kết quả train crowding](GIGIKITA_CROWDING_BASELINE_2026-11-18.md).
- Sinh 5 hình EDA/ảnh minh họa: chạy `python src/scripts/generate_alignment_data_report.py` tại thư mục dự án. Script đọc manifest và split train/validation; không mở test và không sửa dataset/annotation.

## Kết luận

Phần effort chính ở nhánh này là **chốt semantic label và giữ được đánh giá đáng tin**, không phải nhét nhiều ảnh vào một ZIP. EDA phát hiện mất cân bằng support giữa crowding và spacing, view không đồng nhất, ảnh near-duplicate xuyên nguồn và box không thống nhất. Quyết định bảo vệ được là dùng GigiKita riêng cho baseline crowding; giữ diastema/spacing tách biệt cho tới khi có annotation và validation đủ lớn, đúng quy tắc.
