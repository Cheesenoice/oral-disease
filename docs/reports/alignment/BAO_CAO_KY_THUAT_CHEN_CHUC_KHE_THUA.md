# Báo cáo kỹ thuật: phát hiện răng chen chúc và khe thưa

> **Bản trình bày theo slide, kèm hình minh họa và lời giải thích.** Nội dung phản ánh các bộ dữ liệu và run đã có trong dự án đến ngày 19/11/2026. Đây là báo cáo kỹ thuật về detector trên nhãn nguồn, không phải xác nhận chẩn đoán nha khoa.

## Slide 1 — Bài toán nhóm đang giải

![Sơ đồ tổng quan bài toán](technical_walkthrough/figures/01_project_map.png)

**Thông điệp:** đầu vào là ảnh trong miệng; đầu ra của detector là vị trí vùng được gán nhãn, tên lớp và độ tin cậy. Hai nhánh *crowding* và *gap/spacing* hiện có nguồn dữ liệu và mức bằng chứng khác nhau.

**Hiểu đơn giản:** model không đưa ra “răng có bệnh hay không” cho cả người. Nó tìm vùng mà người gán nhãn đã đánh dấu trong ảnh.

**Nói khi trình bày:** “Đề tài tập trung vào phát hiện dấu hiệu hình thái nhìn thấy trên ảnh. Kết quả phụ thuộc vào góc chụp và cách bộ dữ liệu định nghĩa box.”

---

## Slide 2 — Phân loại ảnh hay phát hiện đối tượng?

![Đầu ra dạng bounding box](technical_walkthrough/figures/04_real_annotation_boxes.png)

| Bài toán | Đầu ra | Ví dụ |
|---|---|---|
| Phân loại ảnh | Một nhãn cho toàn ảnh | “Ảnh có chen chúc” |
| Object detection | Nhiều box, mỗi box có lớp và confidence | Box đánh dấu vùng răng nguồn đã gán là `crowded` |

Nhóm đang dùng **object detection**. Mỗi dự đoán có dạng `(class, x_center, y_center, width, height, confidence)` sau khi model suy luận. Ảnh ví dụ là các vùng crop hẹp từ validation để không phô bày khuôn mặt hoặc giao diện cá nhân.

**Hiểu đơn giản:** classification trả lời “ảnh này thuộc loại gì”; detector trả lời thêm “vùng nào trong ảnh làm model đưa ra kết quả đó”.

---

## Slide 3 — Không nhập nhằng ba khái niệm

![Phân biệt crowding, midline diastema và spacing](technical_walkthrough/figures/02_label_concepts.png)

| Khái niệm | Nghĩa vận hành trong báo cáo | Không nên hiểu thành |
|---|---|---|
| **Crowding — răng chen chúc** | Răng chồng lấn, xoay hoặc lệch trong cung răng theo box của nguồn dữ liệu | Mọi sai khớp cắn hoặc mọi răng lệch |
| **Midline diastema — khe thưa đường giữa** | Khe giữa hai răng cửa giữa hàm trên | Tất cả khe hở giữa các răng |
| **Spacing — khoảng thưa** | Khoảng không tiếp xúc ở các vị trí răng; bài báo tham chiếu tách riêng với midline diastema | Tự động đồng nghĩa với diastema |

Hình răng ở slide này là sơ đồ giảng giải do script tạo, **không phải ảnh bệnh nhân và không phải annotation mới**.

**Hiểu đơn giản:** `diastema` là một khe cụ thể ở giữa; `spacing` có thể là nhiều khe; `crowding` là hiện tượng thiếu chỗ/chen lấn. Không nên đổi tên lớp chỉ vì chúng cùng thuộc chỉnh nha.

---

## Slide 4 — Paper tham chiếu và giới hạn tái lập

![Quy trình từ nguồn đến kết quả](technical_walkthrough/figures/10_experiment_timeline.png)

Paper tham chiếu: Nebiaj và cộng sự, [*Multi-Class Malocclusion Detection on Standardized Intraoral Photographs Using YOLOv11* (2026)](https://www.mdpi.com/2304-6767/14/1/60). Nhóm tác giả dùng 5.854 ảnh chuẩn hóa ở các góc frontal, buccal và occlusal; báo cáo mAP50 tổng 87,8%, AP50 diastema 97,9%, spacing 91,0%, crowding 90,1%. Bài báo mô tả quy tắc box riêng cho từng lớp và báo rằng dữ liệu không mở công khai theo quy định tổ chức.

**Điều có thể học từ paper:** định nghĩa annotation trước khi train; tách lớp và góc chụp có quy tắc; đánh giá từng lớp; dùng YOLOv11 làm detector.

Protocol paper dùng YOLO11m pretrained COCO, fine-tune 100 epoch ở 960 px và AdamW. Quy tắc box trong paper cũng vận hành hóa theo từng lớp: box diastema bao vùng hai răng cửa giữa hàm trên; spacing bao khe cùng răng lân cận; crowding khoanh vùng răng chen lấn cùng răng kề cận theo hướng dẫn của tác giả. Đây là **quy tắc paper**, không khẳng định các archive nhóm đang dùng tuân thủ cùng quy tắc.

**Điều không được tuyên bố:** dự án này đã tái lập paper hoặc đạt các số trên. Dữ liệu, thiết bị chụp, người gán nhãn, split và phân bố lớp khác nhau; nhóm không có quyền truy cập cohort để tái lập.

**Hiểu đơn giản:** paper là bản thiết kế phương pháp và mốc tham khảo; con số của paper không phải kết quả của nhóm.

---

## Slide 5 — Các bộ dữ liệu đã khảo sát

![Nguồn dữ liệu và độ hỗ trợ nhãn](technical_walkthrough/figures/03_source_audit.png)

| Nguồn | Nhãn gốc liên quan | Vai trò / quyết định |
|---|---|---|
| GigiKita v1 | `crowded` | Nguồn chính cho thí nghiệm crowding một lớp |
| OCCLSAL ORTHO AI v3 | `Midline diastema`, `Crowding` | Baseline riêng theo export; validation diastema rất ít, ảnh thiên về occlusal |
| Dental App v8 | `diastema`, `spacing` | Giữ tách lớp; validation chỉ có 2 và 5 box tương ứng |
| Dental v1 visible alignment | `gap_or_spacing`, `malposition_present` | Nhãn rộng, không đồng nhất với diastema/crowding |
| FIPDZ | `Crowded` | Không trộn với GigiKita vì audit tìm thấy các nhóm ảnh gần trùng |

Các con số trong báo cáo là counts của **ảnh/box theo split**, không phải số người. Không nguồn nào trong nhánh này có patient ID đã xác minh để tuyên bố split độc lập theo bệnh nhân.

**Hiểu đơn giản:** nhiều ảnh không tự động có nghĩa là dữ liệu tốt; phải biết ảnh đó được chụp kiểu gì, box có cùng quy tắc không và train/validation có ảnh lặp không.

---

## Slide 6 — Vì sao chọn GigiKita cho crowding?

![Kiểm tra dữ liệu và split](technical_walkthrough/figures/08_dedup_split.png)

GigiKita có nguồn `crowded` lớn hơn các nguồn khe thưa và được dùng **một mình** cho nhánh baseline crowding. Từ 5.559 ảnh train và 1.584 validation nguồn, bước gom near-duplicate và cách ly nhãn xung đột tạo ra 5.516 ảnh train và 1.357 validation.

- Gom ảnh trùng mạnh/gần trùng bằng dấu vân tay ảnh và rà soát ứng viên trực quan.
- Bỏ 265 ảnh dư thừa; cách ly 5 nhóm duplicate có annotation mâu thuẫn.
- Không có duplicate group đã phát hiện nằm đồng thời ở train và validation.
- Manifest được khóa; SHA-256: `44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488`.
- Test nguồn không được mở hoặc dùng. Không có patient ID; vì vậy không tuyên bố patient-disjoint.

**Hiểu đơn giản:** nếu cùng một cảnh lọt vào train và validation, model có thể “nhớ ảnh” và điểm nhìn cao giả tạo. Gom ảnh giống nhau giúp giảm rủi ro ấy nhưng không chứng minh đã loại mọi trùng lặp.

---

## Slide 7 — Đọc và chuẩn hóa annotation

![Cách mã hóa bounding box YOLO](technical_walkthrough/figures/05_yolo_box_encoding.png)

YOLO detection lưu mỗi box theo một dòng:

```text
class_id  x_center  y_center  width  height
```

Tọa độ được chuẩn hóa theo kích thước ảnh về `[0, 1]`. Ví dụ ảnh rộng `W`, cao `H`, box pixel `(x1,y1,x2,y2)` sẽ đổi thành:

```text
x_center = ((x1 + x2) / 2) / W
 y_center = ((y1 + y2) / 2) / H
 width   = (x2 - x1) / W
 height  = (y2 - y1) / H
```

Trong ví dụ, `class_id` chỉ là chỉ số trong YAML/config của dataset tương ứng. Không được lấy số lớp từ nguồn này áp sang nguồn khác nếu thứ tự class khác. Audit kiểm tra cặp ảnh-label và hình học box; nhãn nguồn không được âm thầm đổi nghĩa.

Ở tập GigiKita sau khi lọc cho thí nghiệm một lớp, `crowded` được ánh xạ thành `class_id = 0`. Ảnh không có box là “không có annotation crowded trong export này”; do dữ liệu nguồn có nhiều lớp và không có annotation đầy đủ cho mọi tình trạng, không được diễn giải chúng thành răng khỏe.

**Hiểu đơn giản:** thay vì ghi pixel tuyệt đối, ta ghi vị trí/kích thước theo tỷ lệ để cùng một annotation dùng được khi ảnh có độ phân giải khác.

---

## Slide 8 — Tiền xử lý ảnh trước khi đưa vào model

![Letterbox và chuẩn hóa ảnh](technical_walkthrough/figures/06_image_preprocessing.png)

Quy trình đầu vào của YOLO trong các run:

1. Đọc ảnh màu và nhãn box đi kèm.
2. Giữ nguyên tỉ lệ ảnh; resize để vừa khung vuông `imgsz`.
3. Bù viền (letterbox) để tạo tensor kích thước cố định; cập nhật tọa độ box theo cùng phép biến đổi.
4. Đổi ảnh thành tensor theo định dạng/thứ tự kênh mà pipeline Ultralytics xử lý.
5. Chuẩn hóa giá trị pixel trong pipeline model.

Không ép méo ảnh thành hình vuông: làm vậy có thể kéo dài hoặc ép hẹp răng và làm thay đổi hình học mà box mô tả.

**Hiểu đơn giản:** ảnh 4:3 được thu nhỏ vừa khung, phần thiếu được thêm viền. Răng không bị kéo méo; box phải di chuyển/thu nhỏ theo ảnh.

---

## Slide 9 — Augmentation: tạo biến thiên có kiểm soát

![Ví dụ biến đổi ảnh và box](technical_walkthrough/figures/07_augmentation_and_boxes.png)

Ở thí nghiệm crowding, cấu hình YOLO11s gồm thay đổi màu/độ bão hòa ở mức nhẹ, mosaic xác suất `0.5`, và tắt mosaic ở 5 epoch cuối. Khi ảnh bị lật/ghép/biến đổi hình học, box phải được biến đổi đồng bộ; nếu không, ảnh và nhãn sẽ lệch nhau.

Augmentation mô phỏng một phần biến thiên ánh sáng/crop/bố cục để model ít phụ thuộc vào một kiểu ảnh. Nó **không tạo ra bệnh học mới**, không sửa nhãn thiếu, và không đảm bảo tổng quát hóa sang mọi camera.

**Hiểu đơn giản:** ta đưa cho model các phiên bản thay đổi hợp lý của ảnh train để học đặc điểm bền hơn; chỉ ảnh train được augmentation.

---

## Slide 10 — Thiết kế baseline và các phép so sánh

![Các nhánh model](technical_walkthrough/figures/09_model_design.png)

| Thí nghiệm | Model và thiết lập | Câu hỏi |
|---|---|---|
| Baseline crowding | YOLO11s, khởi tạo pretrained COCO, 640 px | Có học được lớp `crowded` theo annotation GigiKita không? |
| Candidate resolution | Cùng YOLO11s, 960 px | Ảnh lớn hơn có cải thiện localization/metric đủ để bù chi phí không? |
| Matched control | YOLO11s, 640 px, cùng lịch train với run 960 | Tách ảnh hưởng độ phân giải khỏi khác biệt lịch train |
| Baseline nguồn khác | YOLO11n/s trên OCCLSAL hoặc visible alignment | Mỗi nguồn cho biết điều gì trên đúng nhãn và split của nó? |

Recipe matched GigiKita 16.22/16.23: seed 51324, batch 32, AdamW, learning rate khởi đầu 0,001, tối đa 37 epoch, patience 6, cùng tập augment; chỉ đổi input `imgsz` 960 ↔ 640.

**Pretrained** nghĩa là trọng số đã học đặc trưng tổng quát từ COCO được dùng làm điểm khởi đầu, sau đó fine-tune trên ảnh nha khoa. Nhóm **chưa** xây head/loss/attention mới. So sánh n với s là thay đổi kích thước model; 640 với 960 là thay đổi kích thước input.

YOLO có ba khối dễ hình dung: **backbone** rút đặc trưng ảnh (cạnh, hình dạng, vùng răng); **neck** trộn đặc trưng ở nhiều tỉ lệ; **head** dự đoán lớp và tọa độ box. Fine-tune điều chỉnh các trọng số đã pretrained để các đặc trưng này phù hợp với `crowded`.

**Hiểu đơn giản:** thay vì bắt model học mọi cạnh/hình dạng từ số 0, ta dùng model đã biết đặc trưng ảnh chung rồi điều chỉnh cho ảnh răng. Đây là transfer learning, không phải model mới do nhóm phát minh.

---

## Slide 11 — Vì sao chạy lại 640 px?

![Timeline các lần thử nghiệm](technical_walkthrough/figures/10_experiment_timeline.png)

Run baseline 640 ban đầu và run 960 không cùng lịch train. Khi lịch học khác nhau, điểm tăng/giảm không thể quy hoàn toàn cho độ phân giải. Vì vậy nhóm chạy lại 640 với 37 epoch và cùng recipe/seed/batch/optimizer với run 960; cặp 16.22–16.23 mới là phép so sánh resolution có kiểm soát.

Chỉ thay đổi `imgsz` giữa hai run chính; các artifact/logging khác nhau không làm đổi lịch học. Chỉ có một seed cho mỗi cấu hình, nên chênh lệch nhỏ có thể là dao động ngẫu nhiên.

**Hiểu đơn giản:** muốn biết ảnh 960 có tốt hơn 640 không thì các điều kiện khác phải giống nhau. Nếu vừa đổi độ phân giải vừa đổi số epoch, ta không biết yếu tố nào làm điểm đổi.

---

## Slide 12 — Kết quả crowding: nguồn GigiKita

![So sánh metric crowding](technical_walkthrough/figures/11_validation_results.png)

| Run | Input | Precision | Recall | mAP50 | mAP50–95 | Thời gian cell train |
|---|---:|---:|---:|---:|---:|---:|
| 16.21 baseline | 640 | 61,56% | 61,48% | 62,82% | 27,44% | 0,888 giờ |
| 16.22 candidate | 960 | 65,56% | 63,49% | 65,95% | 30,69% | 1,536 giờ |
| **16.23 matched control** | **640** | **64,18%** | **65,07%** | **66,63%** | **30,70%** | **0,761 giờ** |

Đọc đúng cặp có kiểm soát: 640 so với 960 có chênh `+0,68` điểm phần trăm mAP50 và `+0,01` điểm mAP50–95; precision thấp hơn 1,38 điểm, recall cao hơn 1,57 điểm. Với **một seed**, không thể kết luận 640 chính xác hơn; kết quả thực tế là mAP gần như ngang nhau, còn thời gian train của run 640 ngắn hơn khoảng một nửa. Chưa đo latency hoặc RAM trên điện thoại.

16.21 là run cũ, lịch khác, nên không dùng nó để tuyên bố tác động resolution.

**Hiểu đơn giản:** 960 không đem lại lợi ích metric rõ trong lần thử này. 640 là candidate thực dụng hơn để demo/prototype vì chạy huấn luyện rẻ hơn, nhưng chưa có phép đo tốc độ chạy trên máy.

---

## Slide 13 — Khe thưa: có số nhưng chưa có bằng chứng ổn định

![So sánh độ hỗ trợ theo nhãn](technical_walkthrough/figures/14_conclusion_and_gaps.png)

| Nguồn / lớp | Kết quả hiện có | Vì sao cần dè dặt |
|---|---|---|
| OCCLSAL YOLO11n 640 | AP50 diastema 83,0%; source crowding 57,0% | Validation chỉ 6 diastema và 36 crowding boxes; ảnh thiên occlusal |
| OCCLSAL YOLO11s 640 | AP50 diastema 69,9%; source crowding 63,5% | Cùng nguồn/split, nhưng ít support và khác góc chụp mục tiêu |
| OCCLSAL YOLO11n 960 | AP50 diastema 61,0%; source crowding 52,2% | Batch cũng đổi so với 640, nên không cô lập tác động resolution |
| Dental App v8 `diastema` / `spacing` | 20/77 train boxes; 2/5 validation boxes | Hai lớp giữ riêng; validation quá ít để ước lượng ổn định |
| Visible `gap_or_spacing` | YOLO11n: 41,30/18,31; YOLO11s: 44,09/20,85 (mAP50/mAP50–95) | Nhãn gộp/rộng, không thể gọi là metric midline diastema |

Các AP của OCCLSAL không được ghép với metric GigiKita. `gap_or_spacing` và `malposition_present` cũng không được đổi thành `diastema` hoặc `crowding` nếu không rà lại ảnh và annotation theo quy tắc thống nhất.

**Hiểu đơn giản:** AP 83% nghe cao, nhưng nếu chỉ có sáu box thì một vài ảnh thay đổi có thể làm điểm đổi rất mạnh. Số cao không tự động đồng nghĩa kết quả chắc.

---

## Slide 14 — Metric detection nghĩa là gì?

![Minh họa precision, recall và mAP](technical_walkthrough/figures/13_metrics_explained.png)

- **Precision:** trong các box model vẽ ra, tỷ lệ nào trùng nhãn thật theo ngưỡng IoU.
- **Recall:** trong các box có nhãn, tỷ lệ nào model tìm được.
- **IoU:** mức chồng lấp giữa box dự đoán và box nhãn.
- **mAP50:** AP khi tính một detection đúng nếu IoU đạt ít nhất 0,50; metric tổng hợp precision/recall qua các ngưỡng confidence.
- **mAP50–95:** trung bình AP qua các ngưỡng IoU từ 0,50 đến 0,95; yêu cầu định vị chặt hơn nên thường thấp hơn.

Đây **không phải accuracy phân loại**, không phải xác suất người dùng mắc bệnh, và không phải độ chính xác chẩn đoán lâm sàng.

**Hiểu đơn giản:** mAP50–95 phạt box lệch nhiều hơn mAP50. Hai số nói về khả năng tìm đúng vùng theo nhãn trên validation, không nói model đúng với mọi bệnh nhân.

---

## Slide 15 — Xem dự đoán và các lỗi cần để ý

![Mosaic dự đoán validation đã lưu](technical_walkthrough/figures/12_saved_predictions.png)

Mosaic là ví dụ định tính từ validation: box dự đoán có thể bỏ sót vùng, vẽ box rộng/hẹp, hoặc sinh box chồng lấn. Xem vài ảnh giúp hiểu model đang làm gì nhưng **không thay** thống kê lỗi trên toàn tập và không được dùng để tự tạo nhãn vàng.

Các run hiện là validation theo annotation nguồn. Nhãn chưa được nha sĩ thẩm định độc lập; ảnh có thể khác góc chụp người dùng; test bị khóa chưa mở. Vì vậy không gọi model này là “đã chẩn đoán chính xác” hay “sẵn sàng dùng cho bệnh nhân”.

**Hiểu đơn giản:** hình đẹp là ví dụ, không phải bằng chứng đủ mạnh. Cần xem số liệu toàn tập, biết support từng lớp, và hiểu nhãn gốc có thể chưa hoàn hảo.

---

## Slide 16 — Kết luận và hướng có thể bảo vệ

![Kết luận và khoảng trống](technical_walkthrough/figures/14_conclusion_and_gaps.png)

1. Nhánh **crowding** đã có quy trình dữ liệu tương đối rõ và baseline YOLO11s; cặp 640/960 được chạy có kiểm soát trên cùng manifest.
2. **Midline diastema** và **spacing** là nhãn cần giữ riêng. Dữ liệu hiện tại quá ít hoặc quá rộng nghĩa để kết luận model ổn định.
3. Nhóm dùng transfer learning YOLO11 và so sánh kích thước/input resolution; đây là triển khai phương pháp đã có, không phải kiến trúc mới.
4. Chưa có bằng chứng patient-independent, test-set độc lập, đo mobile latency/RAM, hay đánh giá lâm sàng.
5. Bước kỹ thuật tiếp theo có giá trị nhất cho khe thưa là thống nhất định nghĩa/box theo góc ảnh, rồi tìm hoặc gán thêm ảnh có annotation phù hợp; không trộn nhãn broad chỉ để tăng số lượng.

**Câu kết khi bảo vệ:** “Chúng em đã xây dựng baseline phát hiện crowding trên một nguồn được kiểm tra trùng lặp, và so sánh độ phân giải dưới cùng recipe. Nhánh khe thưa được giữ riêng vì định nghĩa và support validation giữa các nguồn chưa đủ tương thích. Các kết quả là metric detection theo nhãn nguồn, chưa phải đánh giá chẩn đoán.”

---

## Phụ lục — Tái tạo hình và tra cứu chi tiết

- Sinh 14 hình bằng script: [`src/scripts/generate_alignment_technical_report.py`](../../../src/scripts/generate_alignment_technical_report.py).
- Kết quả crowding và matched resolution: [GigiKita baseline report](GIGIKITA_CROWDING_BASELINE_2026-11-18.md).
- Quy trình audit nguồn và quyết định dữ liệu: [báo cáo quá trình răng thưa/chen chúc](BAO_CAO_QUA_TRINH_RANG_THUA_CHEN_CHUC_VI.md).
- Thí nghiệm theo notebook: [16.21](../../../notebooks/alignment/16_21_gigikita_crowding_yolo11s_baseline.ipynb), [16.22](../../../notebooks/alignment/16_22_gigikita_crowding_yolo11s_960_resolution_control.ipynb), [16.23](../../../notebooks/alignment/16_23_gigikita_crowding_matched_640_control.ipynb).
- Paper: [Nebiaj et al., Diagnostics 14(1), 60 (2026)](https://www.mdpi.com/2304-6767/14/1/60).
- Model docs: [Ultralytics YOLO11](https://docs.ultralytics.com/models/yolo11).
- Source exports: [GigiKita](https://universe.roboflow.com/gigikita/discloration-and-6-cases-yaubs/dataset/1), [OCCLSAL](https://universe.roboflow.com/dental-app/dental-app/dataset/8), [FIPDZ](https://universe.roboflow.com/dental-examination/crowded-teeth-fipdz-o7tqa/dataset/1). Các trang dữ liệu nêu license theo metadata uploader; báo cáo không xem đó là xác minh độc lập quyền sở hữu ảnh.

> **Ghi chú:** hình khái niệm và pipeline là minh họa kỹ thuật. Các overlay/mosaic được lấy từ validation artifacts đã lưu. Hình crop nhằm giảm lộ bối cảnh nhận diện; không chỉnh sửa nhãn hay dùng test.
