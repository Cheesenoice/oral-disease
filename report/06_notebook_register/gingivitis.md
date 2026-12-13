# Gingival localization

| Notebook | Task from the notebook introduction |
|---|---|
| [15_1_binary_gingival_data](../../notebooks/gingivitis/15_1_binary_gingival_data.ipynb) | 15.1 - Binary gingival data preparation. D2 Mendeley 3253gj88rr v1. Convert the audited three-grade gingival regions into one visible-inflammation target. Preserve original image geometry and locked group membership. Test images are not opened. |
| [15_2n_binary_gingival_yolov8n](../../notebooks/gingivitis/15_2n_binary_gingival_yolov8n.ipynb) | 15.2n - Binary gingival YOLOv8n. Controlled baseline. Source-annotated gingival inflammation localization. Read dataset limitations in notebook 15.1. Training execution is a separate stage. |
| [15_2s_binary_gingival_yolov8s](../../notebooks/gingivitis/15_2s_binary_gingival_yolov8s.ipynb) | 15.2s - Binary gingival YOLOv8s. Controlled baseline. Source-annotated gingival inflammation localization. Read dataset limitations in notebook 15.1. Training execution is a separate stage. |
| [15_3_binary_gingival_error_audit](../../notebooks/gingivitis/15_3_binary_gingival_error_audit.ipynb) | 15.3 - Binary gingival detector error audit. Compare saved weights on locked D2 validation images. This diagnostic uses source severity labels and does not change model weights or thresholds. |
| [15_4_grade0_review](../../notebooks/gingivitis/15_4_grade0_review.ipynb) | 15.4 - Grade-0 gingival review packet. Organize existing D2 validation evidence for region review. Source grades are retained. The gallery does not certify the clinical labels. |
| [15_5_gingival_roi_filter](../../notebooks/gingivitis/15_5_gingival_roi_filter.ipynb) | 15.5 — Gingival detector with an ROI classification filter. Compare the saved YOLOv8n predictions with the same boxes filtered by the existing R1 ResNet18. Evaluate only on the locked D2 validation split. |
| [15_6_mio_healthy_split](../../notebooks/gingivitis/15_6_mio_healthy_split.ipynb) | 15.6 - Healthy gingiva image preparation |
| [15_7_gingiva_healthy_adapt](../../notebooks/gingivitis/15_7_gingiva_healthy_adapt.ipynb) | 15.7 adapt - Healthy-image negatives for gingival detection |
| [15_7_gingiva_healthy_mixed](../../notebooks/gingivitis/15_7_gingiva_healthy_mixed.ipynb) | 15.7 mixed - Healthy-image negatives for gingival detection |
| [15_8_mio_image_classifier](../../notebooks/gingivitis/15_8_mio_image_classifier.ipynb) | 15.8 MIO image-level gingivitis classifier |
| [15_9_mio_d2_joint](../../notebooks/gingivitis/15_9_mio_d2_joint.ipynb) | 15.9 - Cross-domain gingivitis image classification |
| [15_9_mio_d2_transfer](../../notebooks/gingivitis/15_9_mio_d2_transfer.ipynb) | 15.9 - Cross-domain gingivitis image classification |
| [15_10_mio_d2_mobilenetv3](../../notebooks/gingivitis/15_10_mio_d2_mobilenetv3.ipynb) | 15.10 - MobileNetV3 cross-domain gingivitis classifier |
| [15_11_gum_weak_mio](../../notebooks/gingivitis/15_11_gum_weak_mio.ipynb) | 15.11 - Weakly supervised MIO-positive adaptation for gingivitis detection |
| [15_12_gum_weak_balanced](../../notebooks/gingivitis/15_12_gum_weak_balanced.ipynb) | 15.12 - Weak gingivitis detection: balanced |
| [15_13_gum_weak_consensus](../../notebooks/gingivitis/15_13_gum_weak_consensus.ipynb) | 15.13 - Weak gingivitis detection: consensus |
