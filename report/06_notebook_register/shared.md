# Shared protocol and ROI studies

| Notebook | Task from the notebook introduction |
|---|---|
| [01_data_audit](../../notebooks/01_data_audit.ipynb) | 01 — Source Extraction and Data Audit. Establish what the two original datasets actually contain before choosing training examples. |
| [02_prepare_splits](../../notebooks/02_prepare_splits.ipynb) | 02 — Cleaning, Normalization and Locked Evaluation Splits. Convert only verified source annotations into two reproducible object-detection |
| [02b_upload_kaggle](../../notebooks/02b_upload_kaggle.ipynb) | 02b — Package and Publish the Prepared Data to Kaggle. Publish only the verified local outputs of notebooks 01 and 02. Both the data and |
| [03_yolov8n_baseline](../../notebooks/03_yolov8n_baseline.ipynb) | 03_yolov8n_baseline. E0: reproducible YOLOv8n baseline on two GPUs |
| [04_yolo26n_comparison](../../notebooks/04_yolo26n_comparison.ipynb) | 04_yolo26n_comparison. E1: modern detector under the same protocol |
| [05_error_audit_and_roi_data](../../notebooks/05_error_audit_and_roi_data.ipynb) | 05 — Validation evidence and paired gingival ROI preparation. Can local detail, surrounding context and ordered labels improve gingival appearance grading? |
| [07_1_context_gated_fusion](../../notebooks/07_1_context_gated_fusion.ipynb) | DentalSelfie 7.1: Context and Gated Fusion. This controlled ablation compares a dual-view concatenation model with a learned local-context gate. Both use the same ImageNet ResNet18 encoder, split, optimizer, augmentations and seed rule. Each experiment gets one T4 GPU and trains concurrently. |
| [07_2_ordinal_combined_method](../../notebooks/07_2_ordinal_combined_method.ipynb) | DentalSelfie 7.2: Ordinal and Combined Method |
| [08_source_resolution_and_error_audit](../../notebooks/08_source_resolution_and_error_audit.ipynb) | 08 - Original-source ROI preparation and error audit |
| [09_1_resolution_control](../../notebooks/09_1_resolution_control.ipynb) | DentalSelfie 09.1 Resolution Control. Does extracting the same local ROI from original source pixels improve grading? Only the crop preparation changes. R1 is also the shared CE control for 09.2. |
| [09_2_imbalance_ablation](../../notebooks/09_2_imbalance_ablation.ipynb) | DentalSelfie 09.2 Imbalance Ablation. Compare two imbalance objectives on the fixed raw-source crops. The matched plain-CE control R1 runs independently in 09.1; it is not retrained here. Training does not require its checkpoint or metrics. |
| [09_3_foundation_feature_probe](../../notebooks/09_3_foundation_feature_probe.ipynb) | DentalSelfie 09.3 Foundation Feature Probe. Compare fixed feature representations with the same linear classifier search budget. No encoder is fine-tuned. This is a separate probe comparison, not an architectural-only attribution because the encoders have different pretraining. |
| [10_1_gingival_failure_audit](../../notebooks/10_1_gingival_failure_audit.ipynb) | 10.1 Gingival failure audit. Executed validation audit; no training or test evaluation. |
| [10_2_caries_full_image_audit](../../notebooks/10_2_caries_full_image_audit.ipynb) | 10.2 Caries full-image audit. Executed existing-weight CPU inference, fixed stress tests and annotation-relative error analysis. |
| [11_1_dinov3_patch_probe](../../notebooks/11_1_dinov3_patch_probe.ipynb) | 11.1 DINOv3 spatial patch pooling. Frozen representation ablation: CLS token versus CLS concatenated with mean spatial patch features. |
| [11_2_dinov3_partial_adaptation](../../notebooks/11_2_dinov3_partial_adaptation.ipynb) | 11.2 DINOv3 partial fine-tuning. Matched CE classifiers: fully frozen ViT-S/16 versus final two transformer blocks plus final normalization adapted. |
| [12_1_research_evidence_synthesis](../../notebooks/12_1_research_evidence_synthesis.ipynb) | 12.1 Research evidence synthesis. An executed presentation companion for the completed study. No new model fitting. |
| [12_2_phone_photo_feasibility](../../notebooks/12_2_phone_photo_feasibility.ipynb) | 12.2 Local phone-photo feasibility. Private, local-only capture inspection and existing-weight caries inference. No training and no clinical accuracy claim. |
| [dentalselfie-06-1-cnn](../../notebooks/dentalselfie-06-1-cnn.ipynb) | DentalSelfie 6.1 - Custom CNN Baseline |
| [dentalselfie-06-2-resnet18-scratch](../../notebooks/dentalselfie-06-2-resnet18-scratch.ipynb) | DentalSelfie 6.2 - ResNet18 from Scratch |
| [dentalselfie-06-3-resnet18-pretrained](../../notebooks/dentalselfie-06-3-resnet18-pretrained.ipynb) | DentalSelfie 6.3 - ImageNet Pretrained ResNet18 |
