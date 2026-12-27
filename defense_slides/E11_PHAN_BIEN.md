# DentalSelfie · Tra cứu phản biện nhóm E11

**Bản trình chiếu 92 slide** · [Tiếng Anh](output/E11_Intro_IC2IT_2027_EN.pptx) · [Tiếng Việt](output/E11_Intro_IC2IT_2027.pptx) · [GitHub](https://github.com/Cheesenoice/oral-disease) · [APK đã phát hành](https://github.com/Cheesenoice/oral-disease/releases/tag/dentalselfie-android-v0.2)

**Mở sẵn trước giờ bảo vệ** · [Notebook 00 trên GitHub](https://github.com/Cheesenoice/oral-disease/blob/main/notebooks/00_dataset_atlas.ipynb) · [Bản thảo PDF](../paper/ic2it2027/Spacing_IC2IT.pdf) · [Mask răng 11, 21 và box khe thưa](../report/figure/IOP_Dental_compare.png) · [Kết quả test](../docs/reports/heldout/README.md) · [Kho RAG](../report/07_RAG_DENTALSELFIE_VI.md)

Dùng **Ctrl+F** tìm tên nhãn, số slide hoặc từ khóa. Mở Markdown bằng **Ctrl+Shift+V** trong VS Code để bấm trực tiếp vào notebook. Roboflow, Kaggle và IOP-Compass có thể yêu cầu đăng nhập. Nếu mạng yếu, dùng cột bằng chứng tại máy.

## 1. Hội đồng hỏi gì thì mở ngay mục đó

| Câu hỏi | Mở tại máy | Điểm cần chỉ |
|---|---|---|
| Ảnh thật, nhãn và số liệu lấy ở đâu? | [00 · Dataset Atlas](../notebooks/00_dataset_atlas.ipynb) | Ảnh mẫu, số ảnh và số box. Tỷ lệ ảnh có box không phải độ chính xác. |
| Nhóm tự làm gì trong paper? | [Bản thảo, bảng 2](../paper/ic2it2027/Spacing_IC2IT.pdf) · [LaTeX](../paper/ic2it2027/Spacing_IC2IT.tex) | Hiệu chỉnh thang NWD theo 8.223 box train và đối chứng hai hàm loss. Đây là bản thảo. |
| Chuyển 468 tensor bằng cách nào? | [16.61 · Kiểm tra chuyển trọng số](../notebooks/alignment/16_61_yolo26_seg_to_detect_transfer_smoke.ipynb) · [16.62 · Huấn luyện](../notebooks/alignment/16_62_spacing_iop_anatomy_transfer.ipynb) | YOLO26s-seg → YOLO26s Detection. Chuyển backbone và neck tương thích, giữ đầu detection riêng. |
| Recall tăng 6,51 điểm ở đâu? | [Kết quả M1/M2 và hash](../docs/reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md) · [Kaggle](https://www.kaggle.com/code/hngphc73/ds-spacing-ciou-nwd-ablation) | Version 2. Recall 53,02% → 59,53% tại checkpoint chọn. Hai lần chạy kết thúc ở epoch khác nhau. |
| Có dùng test độc lập không? | [So sánh 18 lượt đo](../docs/reports/heldout/comparison.csv) · [Quy trình và giới hạn](../docs/reports/heldout/README.md) | Đã chạy test nguồn sau khi chốt. Trình bày cả nguy cơ trùng và kết quả sau lọc. Chưa xác minh độc lập theo bệnh nhân. |
| Có thật sự nhúng model vào APK? | [Manifest checkpoint](../clinic-system/android-app/models/manifest.json) · [Kotlin chạy ONNX](../clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/DentalDetector.kt) | Tìm createSession, createTensor và activeSession. Máy chạy từng detector theo chế độ. |
| INT8 nhẹ hơn sao không chọn? | [Biên bản đo](../clinic-system/android-app/models/quantization/receipt.json) | Nhỏ hơn 72,6% nhưng 4/5 model chậm hơn trên CPU máy tính. APK giữ FP32. |
| RAG tính điểm ở đâu? | [Mã truy xuất](../web-demo/src/chat-evidence.ts) · [Thư viện](../web-demo/src/dental-library.ts) · [Kiểm thử](../web-demo/tests/chat.test.ts) | Lọc chủ đề và so khớp từ khóa có trọng số. Thanh 100% là mức khớp tương đối của nguồn dẫn đầu. |

## 2. Dataset gốc của năm nhãn · Slide 21–29

| Nhãn | Mở nguồn chính xác | Dữ liệu dùng trong đồ án |
|---|---|---|
| Sâu răng | [D1 · Zenodo 14827784](https://zenodo.org/records/14827784) · [ZIP gốc](../data/raw/caries/Dataset.zip) | LabelMe D/d → box YOLO. 1.522 ảnh train, 327 val, 326 test. |
| Nướu | [D2 · Mendeley 3253gj88rr v1](https://data.mendeley.com/datasets/3253gj88rr/1) · [Manifest](../data/manifests/gum.splits.csv) | 747 train, 160 val, 160 test. Giữ ba mức cho phân loại ROI, gộp nhẹ và rõ cho detection. |
| Nướu bổ sung | [MIO · Zenodo 22047269](https://zenodo.org/records/22047269) · [Ảnh khỏe](../data/raw/gingivitis_mio/SANO.zip) · [Ảnh viêm](../data/raw/gingivitis_mio/GINGIVITIS.zip) | Nhãn cấp ảnh. Tạo box tạm trên train, kiểm tra riêng 47 ảnh khỏe và 65 ảnh có biểu hiện. |
| Cao răng cận | [Oral Hygiene Detection 2 v1](https://universe.roboflow.com/oralhygienedetection/oralhygienedetection2-pqbvd/dataset/1) · [ZIP](../data/raw/oralhygienedetection2_v1/original.zip) | Chỉ lấy calculus. 156 train, 127 val nhưng chỉ 12 nhóm ảnh. |
| Cao răng toàn hàm | [Singh868 · Kaggle](https://www.kaggle.com/datasets/singh868/multi-class-oral-disease-detection-dataset) · [ZIP](../data/raw/calculus_singh868/multi-class-oral-disease-detection-dataset.zip) | 97 ảnh train và 26 ảnh val trong thí nghiệm 14.47. |
| Cao răng bổ sung | [Dental App v8](https://universe.roboflow.com/dental-app/dental-app/dataset/8) · [GigiKita v1](https://universe.roboflow.com/gigikita/discloration-and-6-cases-yaubs/dataset/1) · [Danh sách lọc](../docs/reports/calculus_grouped/additional_dual_validation_selection.json) | 22 + 12 ảnh mới. Tổng 287 ảnh train, thêm 89 lượt lặp. |
| Chen chúc | [GigiKita · Discloration and 6 Cases v1](https://universe.roboflow.com/gigikita/discloration-and-6-cases-yaubs/dataset/1) · [ZIP](../data/raw/alignment_external/gigikita_discloration_v1/original.zip) · [Split](../data/processed/alignment_crowding_gigikita_v1/split_summary.json) | Chọn crowded. 5.516 train, 1.357 val, 790 test nguồn. |
| Chen chúc bổ sung | [Crowded Teeth FIPDZ v1](https://universe.roboflow.com/dental-examination/crowded-teeth-fipdz-o7tqa/dataset/1) · [Manifest 267 ảnh](../docs/reports/heldout/fipdz_training.csv) | Thêm vào train, tổng 5.783 ảnh. Giữ GigiKita làm validation chính. |
| Khe thưa | [Okasha Dental v1](https://universe.roboflow.com/okasha/dental-ktzqf/dataset/1) · [ZIP](../data/raw/alignment/Dental.v1-dataset-version-2.yolov8.zip) | gap_or_spacing, lớp 6 trong ZIP. 15.030 train sau lọc, 477 val, 478 test. Visible Alignment v2 là bản chuẩn hóa của nhóm. |
| Học hình dạng răng | [IOP-Compass · Trang dữ liệu](https://ditto.ing.unimore.it/iop-compass/) · [Paper PDF](https://prittt.ing.unimore.it/media/publications/pdfs/paper_B9CmOOt.pdf) · [GitHub](https://github.com/AImageLab-zip/IOP-Compass) | Mask răng cửa FDI 11 và 21 dùng cho giai đoạn trung gian. Box khe thưa đến từ Dental v1. |
| Khe thưa thử nghiệm | [GHQWDO v2](https://universe.roboflow.com/ai-widetech-kpxhm/ghqwdo-glvhdvh/dataset/2) · [16.70](../notebooks/alignment/16_70_spacing_context_crop_ablation.ipynb) | Nhánh thêm 536 crop đạt 62,29% AP50 nhưng Recall giảm 1,86 điểm, vượt giới hạn 1,50. Nhóm giữ M2. |

**Kaggle của nhóm** · [D1 và D2](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-data-v1) · [ROI nướu](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-roi-v1) · [ROI gốc](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-raw-roi-v1) · [GigiKita](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-crowding-gigikita-v1) · [FIPDZ](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-fipdz-crowding-train-addon-v1) · [Visible Alignment](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-visible-alignment-v2) · [Output YOLO v4](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-yolo-v4-results)

## 3. Paper và thí nghiệm nhóm đã chạy

Các bài báo dưới đây giải thích nguồn ý tưởng. Khi được hỏi điểm số của nhóm, mở notebook hoặc kết quả tại máy ở cột cuối. Không so trực tiếp AP giữa các bộ dữ liệu có quy tắc vẽ box khác nhau.

| Slide và vấn đề | Paper hoặc tài liệu gốc | Mở thực nghiệm E11 |
|---|---|---|
| 30–38 · Phát hiện một giai đoạn, pretrained | [YOLO · Redmon et al.](https://arxiv.org/abs/1506.02640) · [COCO · Lin et al.](https://arxiv.org/abs/1405.0312) · [LabelMe](https://github.com/wkentaro/labelme) | [03 YOLOv8n](../notebooks/03_yolov8n_baseline.ipynb) · [04 YOLO26n](../notebooks/04_yolo26n_comparison.ipynb) · [10.2 thử mờ, tối và JPEG](../notebooks/10_2_caries_full_image_audit.ipynb) |
| 39–46 · Cao răng đa nguồn | [Oral-Mamba](https://pmc.ncbi.nlm.nih.gov/articles/PMC11515110/) · [MAPPNet](https://www.mdpi.com/2076-3417/14/16/7273) nghiên cứu phân đoạn. [SAHI](https://arxiv.org/abs/2202.06934) là hướng cắt ảnh đã khảo sát. | [14.42 chỉ ảnh cận](../notebooks/calculus/14_42_calculus_crop_dual_validation_yolo26s.ipynb) · [14.43 trộn nguồn](../notebooks/calculus/14_43_calculus_mixed_dual_validation_yolo26s.ipynb) · [14.47 bản chọn](../notebooks/calculus/14_47_calculus_extra_coco_yolo26s.ipynb) · [14.48 học tiếp](../notebooks/calculus/14_48_calculus_extra_transfer_yolo26s.ipynb) |
| 48–50 · Tại sao dùng Macro-F1? | [ResNet · He et al.](https://arxiv.org/abs/1512.03385) · [Macro-F1 trong scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.f1_score.html) | [6.1 CNN](../notebooks/dentalselfie-06-1-cnn.ipynb) · [6.2 ResNet18](../notebooks/dentalselfie-06-2-resnet18-scratch.ipynb) · [6.3 ImageNet](../notebooks/dentalselfie-06-3-resnet18-pretrained.ipynb) · [09.2 trọng số lớp](../notebooks/09_2_imbalance_ablation.ipynb). Macro-F1 đo phân loại ROI, AP đo detection. |
| 51–53 · Nhãn tạm và cân bằng mẫu | [Weakly supervised learning · Zhou](https://doi.org/10.1093/nsr/nwx106) · [YOLOv8](https://docs.ultralytics.com/models/yolov8/) | [15.1 gộp nhãn](../notebooks/gingivitis/15_1_binary_gingival_data.ipynb) · [15.11 teacher](../notebooks/gingivitis/15_11_gum_weak_mio.ipynb) · [15.12 cân bằng](../notebooks/gingivitis/15_12_gum_weak_balanced.ipynb) |
| 54–58 · Chen chúc và đa tỉ lệ | [Nebiaj et al. · YOLOv11 chỉnh nha](https://doi.org/10.3390/dj14010060) · [YOLO9000, mục Multi-Scale Training](https://arxiv.org/abs/1612.08242) · [FPN](https://arxiv.org/abs/1612.03144). Dữ liệu Nebiaj khác nguồn và cách vẽ box. | [16.21 baseline](../notebooks/alignment/16_21_gigikita_crowding_yolo11s_baseline.ipynb) · [16.42 FIPDZ](../notebooks/alignment/16_42_crowding_fipdz_addon_yolo26s.ipynb) · [16.54 đa tỉ lệ](../notebooks/alignment/16_54_crowding_multiscale.ipynb) · [16.55 đổi độ phân giải](../notebooks/alignment/16_55_crowding_resolution_eval.ipynb) |
| 59–65 · Transfer và loss | [IOP-Compass](https://iris.unimore.it/handle/11380/1416248) · [CIoU · Zheng et al.](https://arxiv.org/abs/1911.08287) · [NWD · Wang et al.](https://arxiv.org/abs/2110.13389) · [NWD cho vật thể nhỏ · Xu et al.](https://doi.org/10.1016/j.isprsjprs.2022.06.002) | [16.64 · Code Hybrid Loss](../notebooks/alignment/16_64_spacing_ciou_nwd_ablation.ipynb). Tìm BboxLoss. C = 17,79 px lấy từ train. M1 và M2 khởi tạo giống nhau, chạy độc lập. |
| 66–67 · Chọn và đánh giá | [Ultralytics metrics](https://docs.ultralytics.com/guides/yolo-performance-metrics/) · [COCO evaluator](https://github.com/cocodataset/cocoapi/blob/master/PythonAPI/pycocotools/cocoeval.py) | [Đánh giá checkpoint](../src/scripts/evaluate_frozen_holdouts.py) · [Lọc trùng](../src/scripts/screen_frozen_holdouts.py) · [Nguồn và SHA-256](../docs/reports/heldout/sources.json). Mỗi detector có một lớp nên AP và mAP tương ứng bằng nhau. |

## 4. Công nghệ ứng dụng và tối ưu · Slide 68–73, 85–89

| Khi cần giải thích | Tài liệu chính thức | Bằng chứng của nhóm |
|---|---|---|
| YOLO và xuất ONNX | [YOLO11](https://docs.ultralytics.com/models/yolo11/) · [YOLO26](https://docs.ultralytics.com/models/yolo26/) · [Export](https://docs.ultralytics.com/modes/export/) | [Mã xuất](../clinic-system/android-app/export_models.py) · [25 cặp so sánh](../clinic-system/android-app/models/exports.json) |
| FP32 và INT8 | [ONNX Runtime Quantization](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html) · [ONNX Runtime Mobile](https://onnxruntime.ai/docs/get-started/with-mobile.html) | [Mã PTQ](../clinic-system/android-app/quantize_models.py) · [Log đo](../clinic-system/android-app/models/quantization/receipt.json). 136,49 → 37,39 MB. Hai lượt 935 ms và 1.178 ms là trên giả lập Android 15. |
| React → WebView → Kotlin | [React](https://react.dev/) · [Vite](https://vite.dev/guide/build) · [Android WebView](https://developer.android.com/develop/ui/views/layout/webapps/webview) | [Gradle đóng gói](../clinic-system/android-app/app/build.gradle) · [ClinicActivity](../clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/ClinicActivity.kt). Tìm DentalSelfieNative. |
| Letterbox, chuẩn hóa và ánh xạ khung | [Ultralytics LetterBox](https://docs.ultralytics.com/reference/data/augment/#ultralytics.data.augment.LetterBox) | [DentalDetector](../clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/DentalDetector.kt). Đệm 114, RGB chia 255, bỏ đệm và chia lại theo hệ số thu phóng. |
| Lưu hồ sơ, quản lý khóa | [Android Keystore](https://developer.android.com/privacy-and-security/keystore) | [LocalHistoryStore](../clinic-system/android-app/app/src/main/java/org/dentalselfie/mobile/LocalHistoryStore.kt) · [Chức năng và giới hạn](../report/08_TINH_NANG_DENTALSELFIE_VI.md) |

## 5. RAG và 14 tài liệu · Slide 74–83

[Paper RAG của Lewis et al.](https://arxiv.org/abs/2005.11401) · [PDF.js](https://mozilla.github.io/pdf.js/) · [Báo cáo RAG](../report/07_RAG_DENTALSELFIE_VI.md) · [Mã xếp hạng](../web-demo/src/chat-evidence.ts)

**Câu demo** “Sâu răng có cần trám?” → 33 đoạn → 7 cùng chủ đề → 6 đoạn từ 3 nguồn. Mở Delphi 2019, tìm decay_fill. Nhóm tự cài bộ lọc chủ đề và từ khóa có trọng số, chưa dùng embedding hay BM25. PDF tại máy là bản tóm tắt song ngữ của nhóm. Mở đường dẫn gốc để đối chiếu phát biểu chuyên môn.

| Chủ đề | Nguồn gốc trực tuyến | Tóm tắt tại máy |
|---|---|---|
| Sâu răng | [NIDCR · Tooth Decay](https://www.nidcr.nih.gov/health-info/tooth-decay) | [decay.pdf](../web-demo/public/readings/decay.pdf) |
| Sâu răng | [ADA · Nonrestorative treatments](https://pubmed.ncbi.nlm.nih.gov/30261951/) | [ada.pdf](../web-demo/public/readings/ada.pdf) |
| Sâu răng | [Delphi 2019 · When to intervene](https://pubmed.ncbi.nlm.nih.gov/31444695/) | [delphi.pdf](../web-demo/public/readings/delphi.pdf) |
| Cao răng | [Cleveland Clinic · Tartar](https://my.clevelandclinic.org/health/diseases/25102-tartar) | [tartar.pdf](../web-demo/public/readings/tartar.pdf) |
| Cao răng | [Dental calculus and calcified biofilm](https://pubmed.ncbi.nlm.nih.gov/29194797/) | [mineral.pdf](../web-demo/public/readings/mineral.pdf) |
| Cao răng | [Cochrane · Routine scale and polish](https://pubmed.ncbi.nlm.nih.gov/30590875/) | [polish.pdf](../web-demo/public/readings/polish.pdf) |
| Nướu | [NIDCR · Gum Disease](https://www.nidcr.nih.gov/health-info/gum-disease) | [gum.pdf](../web-demo/public/readings/gum.pdf) |
| Nướu | [Periodontal health consensus](https://pubmed.ncbi.nlm.nih.gov/29926944/) | [probe.pdf](../web-demo/public/readings/probe.pdf) |
| Chen chúc | [Cochrane · Crowding in children](https://pubmed.ncbi.nlm.nih.gov/34970995/) | [crowded.pdf](../web-demo/public/readings/crowded.pdf) |
| Chỉnh nha | [NHS · Braces](https://www.nhs.uk/conditions/orthodontics/) | [braces.pdf](../web-demo/public/readings/braces.pdf) |
| Khe thưa | [Midline diastema review](https://pubmed.ncbi.nlm.nih.gov/7617490/) | [middle.pdf](../web-demo/public/readings/middle.pdf) |
| Khe thưa | [Labial frenum systematic review](https://pubmed.ncbi.nlm.nih.gov/35248905/) | [frenum.pdf](../web-demo/public/readings/frenum.pdf) |
| Khe thưa | [Cleveland Clinic · Diastema](https://my.clevelandclinic.org/health/diseases/23477-diastema) | [gap.pdf](../web-demo/public/readings/gap.pdf) |
| Khẩn cấp | [NHS · Dental abscess](https://www.nhs.uk/conditions/dental-abscess/) | [abscess.pdf](../web-demo/public/readings/abscess.pdf) |

## 6. Nhu cầu thị trường · Nha sĩ có cần DentalSelfie không?

**Trả lời trong 20 giây**

“Thưa thầy cô, khi bệnh nhân chỉ nói ‘em thấy một đốm đen’, bác sĩ vẫn cần biết vị trí và xem ảnh. DentalSelfie giúp bác sĩ xem ảnh gốc, kiểm tra vùng AI khoanh và dùng chính ảnh đó để giải thích cho bệnh nhân. Bác sĩ quyết định bước tiếp theo. Nhóm chưa khảo sát mức sẵn sàng chi trả của phòng khám Việt Nam.”

| Bằng chứng | Số liệu có thể trích dẫn | Ý nghĩa |
|---|---|---|
| [WHO · Việt Nam, trang 1](https://cdn.who.int/media/docs/default-source/country-profiles/oral-health/oral-health-vnm-2022-country-profile.pdf) | Ước tính năm 2019, **46,5%** trẻ 1–9 tuổi có sâu răng sữa chưa điều trị. **28,0%** người từ 5 tuổi có sâu răng vĩnh viễn chưa điều trị. | Cho thấy nhu cầu chăm sóc răng miệng. Hai nhóm tuổi có giao nhau, không cộng hai tỷ lệ. |
| [ADA · Hoa Kỳ, 2023](https://pubmed.ncbi.nlm.nih.gov/37634916/) | Trong **244** nha sĩ trả lời, **30%** dùng nha khoa từ xa. Trong nhóm đã dùng, **63%** sử dụng hình thức không đồng bộ, tức hai bên có thể trao đổi ở các thời điểm khác nhau. | Có tiền lệ cho việc xem thông tin sau khi bệnh nhân cung cấp. Khảo sát này không đo mức sử dụng AI tại Việt Nam. |

**Nếu thầy hỏi “Sao không gửi ảnh qua tin nhắn?”** Điểm nhóm muốn kiểm chứng là giá trị của khung đánh dấu và lịch sử ảnh theo ca. Khi demo, mở ảnh gốc, chọn một vùng nghi ngờ rồi thay đổi ngưỡng điểm để bác sĩ đối chiếu. Bản hiện tại lưu trên cùng thiết bị, chưa đồng bộ từ xa.

**Đo hiệu quả thế nào?** Cho nha sĩ xem các ca tương đương có và không có khung AI, hoán đổi thứ tự giữa người đọc. So sánh thời gian xem mỗi ca, tỷ lệ bỏ sót và số cảnh báo sai với kết quả chuyên gia đã duyệt. Đây là thử nghiệm đề xuất.
