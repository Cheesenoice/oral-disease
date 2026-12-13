# 2.3 Experiment sequence

## 1. Classify a known ROI

The scratch CNN achieved 71.61% accuracy but zero recall on the no-visible class. Scratch ResNet18 raised macro-F1 from 48.32% to 55.42%. The pretrained control isolated the effect of initialization. Context fusion and ordinal loss then tested whether surrounding tissue and ordered grades helped. M4 reached 49.48% macro-F1. Re-extracting original-resolution crops and class-balanced cross entropy gave the strongest observed macro-F1. Frozen foundation features and partial adaptation tested whether representations could improve on that result. Use 09.3 v3 for the full probe.

| Notebook | Experiment or processing task |
|---|---|
| [05_error_audit_and_roi_data](../../../notebooks/05_error_audit_and_roi_data.ipynb) | 05 — Validation evidence and paired gingival ROI preparation |
| [dentalselfie-06-1-cnn](../../../notebooks/dentalselfie-06-1-cnn.ipynb) | DentalSelfie 6.1 - Custom CNN Baseline |
| [dentalselfie-06-2-resnet18-scratch](../../../notebooks/dentalselfie-06-2-resnet18-scratch.ipynb) | DentalSelfie 6.2 - ResNet18 from Scratch |
| [dentalselfie-06-3-resnet18-pretrained](../../../notebooks/dentalselfie-06-3-resnet18-pretrained.ipynb) | DentalSelfie 6.3 - ImageNet Pretrained ResNet18 |
| [07_1_context_gated_fusion](../../../notebooks/07_1_context_gated_fusion.ipynb) | DentalSelfie 7.1: Context and Gated Fusion |
| [07_2_ordinal_combined_method](../../../notebooks/07_2_ordinal_combined_method.ipynb) | DentalSelfie 7.2: Ordinal and Combined Method |
| [08_source_resolution_and_error_audit](../../../notebooks/08_source_resolution_and_error_audit.ipynb) | 08 - Original-source ROI preparation and error audit |
| [09_1_resolution_control](../../../notebooks/09_1_resolution_control.ipynb) | DentalSelfie 09.1 Resolution Control |
| [09_2_imbalance_ablation](../../../notebooks/09_2_imbalance_ablation.ipynb) | DentalSelfie 09.2 Imbalance Ablation |
| [09_3_foundation_feature_probe](../../../notebooks/09_3_foundation_feature_probe.ipynb) | DentalSelfie 09.3 Foundation Feature Probe |
| [10_1_gingival_failure_audit](../../../notebooks/10_1_gingival_failure_audit.ipynb) | 10.1 Gingival failure audit |
| [11_1_dinov3_patch_probe](../../../notebooks/11_1_dinov3_patch_probe.ipynb) | 11.1 DINOv3 spatial patch pooling |
| [11_2_dinov3_partial_adaptation](../../../notebooks/11_2_dinov3_partial_adaptation.ipynb) | 11.2 DINOv3 partial fine-tuning |
| [12_1_research_evidence_synthesis](../../../notebooks/12_1_research_evidence_synthesis.ipynb) | 12.1 Research evidence synthesis |

## 2. Localize a binary target on a full image

15.1–15.3 compare compact detectors, then inspect failures on no-visible regions. Later notebooks examine region filtering, external MIO healthy examples, transfer, joint training and weak labels. Image-level evidence and box-level evidence are recorded separately. This index lists the purpose of each file. The selected completed runs and evaluation evidence appear in the next stage.

| Notebook | Experiment or processing task |
|---|---|
| [15_1_binary_gingival_data](../../../notebooks/gingivitis/15_1_binary_gingival_data.ipynb) | 15.1 - Binary gingival data preparation |
| [15_2n_binary_gingival_yolov8n](../../../notebooks/gingivitis/15_2n_binary_gingival_yolov8n.ipynb) | 15.2n - Binary gingival YOLOv8n |
| [15_2s_binary_gingival_yolov8s](../../../notebooks/gingivitis/15_2s_binary_gingival_yolov8s.ipynb) | 15.2s - Binary gingival YOLOv8s |
| [15_3_binary_gingival_error_audit](../../../notebooks/gingivitis/15_3_binary_gingival_error_audit.ipynb) | 15.3 - Binary gingival detector error audit |
| [15_4_grade0_review](../../../notebooks/gingivitis/15_4_grade0_review.ipynb) | 15.4 - Grade-0 gingival review packet |
| [15_5_gingival_roi_filter](../../../notebooks/gingivitis/15_5_gingival_roi_filter.ipynb) | 15.5 — Gingival detector with an ROI classification filter |
| [15_6_mio_healthy_split](../../../notebooks/gingivitis/15_6_mio_healthy_split.ipynb) | 15.6 - Healthy gingiva image preparation |
| [15_7_gingiva_healthy_adapt](../../../notebooks/gingivitis/15_7_gingiva_healthy_adapt.ipynb) | 15.7 adapt - Healthy-image negatives for gingival detection |
| [15_7_gingiva_healthy_mixed](../../../notebooks/gingivitis/15_7_gingiva_healthy_mixed.ipynb) | 15.7 mixed - Healthy-image negatives for gingival detection |
| [15_8_mio_image_classifier](../../../notebooks/gingivitis/15_8_mio_image_classifier.ipynb) | 15.8 MIO image-level gingivitis classifier |
| [15_9_mio_d2_joint](../../../notebooks/gingivitis/15_9_mio_d2_joint.ipynb) | 15.9 - Cross-domain gingivitis image classification |
| [15_9_mio_d2_transfer](../../../notebooks/gingivitis/15_9_mio_d2_transfer.ipynb) | 15.9 - Cross-domain gingivitis image classification |
| [15_10_mio_d2_mobilenetv3](../../../notebooks/gingivitis/15_10_mio_d2_mobilenetv3.ipynb) | 15.10 - MobileNetV3 cross-domain gingivitis classifier |
| [15_11_gum_weak_mio](../../../notebooks/gingivitis/15_11_gum_weak_mio.ipynb) | 15.11 - Weakly supervised MIO-positive adaptation for gingivitis detection |
| [15_12_gum_weak_balanced](../../../notebooks/gingivitis/15_12_gum_weak_balanced.ipynb) | 15.12 - Weak gingivitis detection: balanced |
| [15_13_gum_weak_consensus](../../../notebooks/gingivitis/15_13_gum_weak_consensus.ipynb) | 15.13 - Weak gingivitis detection: consensus |
