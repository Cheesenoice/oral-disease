## APPENDIX B. NOTEBOOK REGISTER

### Shared

**Table 42. Shared.**
| Notebook | Task from the notebook introduction |
|---|---|
| 01_data_audit | 01 — Source Extraction and Data Audit. Establish what the two original datasets actually contain before choosing training examples. |
| 02_prepare_splits | 02 — Cleaning, Normalization and Locked Evaluation Splits. Convert only verified source annotations into two reproducible object-detection |
| 02b_upload_kaggle | 02b — Package and Publish the Prepared Data to Kaggle. Publish only the verified local outputs of notebooks 01 and 02. Both the data and |
| 03_yolov8n_baseline | 03_yolov8n_baseline. E0: reproducible YOLOv8n baseline on two GPUs |
| 04_yolo26n_comparison | 04_yolo26n_comparison. E1: modern detector under the same protocol |
| 05_error_audit_and_roi_data | 05 — Validation evidence and paired gingival ROI preparation. Can local detail, surrounding context and ordered labels improve gingival appearance grading? |
| 07_1_context_gated_fusion | DentalSelfie 7.1: Context and Gated Fusion. This controlled ablation compares a dual-view concatenation model with a learned local-context gate. Both use the same ImageNet ResNet18 encoder, split, optimizer, augmentations and seed rule. Each experiment gets one T4 GPU and trains concurrently. |
| 07_2_ordinal_combined_method | DentalSelfie 7.2: Ordinal and Combined Method |
| 08_source_resolution_and_error_audit | 08 - Original-source ROI preparation and error audit |
| 09_1_resolution_control | DentalSelfie 09.1 Resolution Control. Does extracting the same local ROI from original source pixels improve grading? Only the crop preparation changes. R1 is also the shared CE control for 09.2. |
| 09_2_imbalance_ablation | DentalSelfie 09.2 Imbalance Ablation. Compare two imbalance objectives on the fixed raw-source crops. The matched plain-CE control R1 runs independently in 09.1; it is not retrained here. Training does not require its checkpoint or metrics. |
| 09_3_foundation_feature_probe | DentalSelfie 09.3 Foundation Feature Probe. Compare fixed feature representations with the same linear classifier search budget. No encoder is fine-tuned. This is a separate probe comparison, not an architectural-only attribution because the encoders have different pretraining. |
| 10_1_gingival_failure_audit | 10.1 Gingival failure audit. Executed validation audit; no training or test evaluation. |
| 10_2_caries_full_image_audit | 10.2 Caries full-image audit. Executed existing-weight CPU inference, fixed stress tests and annotation-relative error analysis. |
| 11_1_dinov3_patch_probe | 11.1 DINOv3 spatial patch pooling. Frozen representation ablation: CLS token versus CLS concatenated with mean spatial patch features. |
| 11_2_dinov3_partial_adaptation | 11.2 DINOv3 partial fine-tuning. Matched CE classifiers: fully frozen ViT-S/16 versus final two transformer blocks plus final normalization adapted. |
| 12_1_research_evidence_synthesis | 12.1 Research evidence synthesis. An executed presentation companion for the completed study. No new model fitting. |
| 12_2_phone_photo_feasibility | 12.2 Local phone-photo feasibility. Private, local-only capture inspection and existing-weight caries inference. No training and no clinical accuracy claim. |
| dentalselfie-06-1-cnn | DentalSelfie 6.1 - Custom CNN Baseline |
| dentalselfie-06-2-resnet18-scratch | DentalSelfie 6.2 - ResNet18 from Scratch |
| dentalselfie-06-3-resnet18-pretrained | DentalSelfie 6.3 - ImageNet Pretrained ResNet18 |

### Gingivitis

**Table 43. Gingivitis.**
| Notebook | Task from the notebook introduction |
|---|---|
| 15_1_binary_gingival_data | 15.1 - Binary gingival data preparation. D2 Mendeley 3253gj88rr v1. Convert the audited three-grade gingival regions into one visible-inflammation target. Preserve original image geometry and locked group membership. Test images are not opened. |
| 15_2n_binary_gingival_yolov8n | 15.2n - Binary gingival YOLOv8n. Controlled baseline. Source-annotated gingival inflammation localization. Read dataset limitations in notebook 15.1. Training execution is a separate stage. |
| 15_2s_binary_gingival_yolov8s | 15.2s - Binary gingival YOLOv8s. Controlled baseline. Source-annotated gingival inflammation localization. Read dataset limitations in notebook 15.1. Training execution is a separate stage. |
| 15_3_binary_gingival_error_audit | 15.3 - Binary gingival detector error audit. Compare saved weights on locked D2 validation images. This diagnostic uses source severity labels and does not change model weights or thresholds. |
| 15_4_grade0_review | 15.4 - Grade-0 gingival review packet. Organize existing D2 validation evidence for region review. Source grades are retained. The gallery does not certify the clinical labels. |
| 15_5_gingival_roi_filter | 15.5 — Gingival detector with an ROI classification filter. Compare the saved YOLOv8n predictions with the same boxes filtered by the existing R1 ResNet18. Evaluate only on the locked D2 validation split. |
| 15_6_mio_healthy_split | 15.6 - Healthy gingiva image preparation |
| 15_7_gingiva_healthy_adapt | 15.7 adapt - Healthy-image negatives for gingival detection |
| 15_7_gingiva_healthy_mixed | 15.7 mixed - Healthy-image negatives for gingival detection |
| 15_8_mio_image_classifier | 15.8 MIO image-level gingivitis classifier |
| 15_9_mio_d2_joint | 15.9 - Cross-domain gingivitis image classification |
| 15_9_mio_d2_transfer | 15.9 - Cross-domain gingivitis image classification |
| 15_10_mio_d2_mobilenetv3 | 15.10 - MobileNetV3 cross-domain gingivitis classifier |
| 15_11_gum_weak_mio | 15.11 - Weakly supervised MIO-positive adaptation for gingivitis detection |
| 15_12_gum_weak_balanced | 15.12 - Weak gingivitis detection: balanced |
| 15_13_gum_weak_consensus | 15.13 - Weak gingivitis detection: consensus |

### Calculus

**Table 44. Calculus.**
| Notebook | Task from the notebook introduction |
|---|---|
| 13_1_calculus_source_audit | 13.1 Calculus source audit. Inspect the immutable public source archive and its annotation schema before training. The original test images remain unopened. |
| 14_1_calculus_baseline | 14.1 Visible calculus detection baseline. Train a reproducible YOLOv8n baseline on the public Singh868 v1 training and validation splits. A separate clinical review is required for the source labels. Metrics describe these source images. |
| 14_2_calculus_split_audit | 14.2 Calculus split audit. Inspect the baseline v3 exported positive images. Near-duplicate hashes generate candidates for visual review and do not prove identity or patient leakage. |
| 14_3_calculus_yolo26n | 14.3 Calculus detection: YOLO26n comparison. Compare with YOLOv8n version 3 using the same source, positive-only data preparation, split, input size, seed and nominal training budget. The Ultralytics version and YOLO training recipes differ, so this is a practical model comparison rather than an architecture-only ablation. |
| 14_4_calculus_yolov8n_960 | 14.4 Calculus detection at 960 pixels |
| 14_5_calculus_yolov8s | 14.5 Calculus detection: YOLOv8s capacity comparison. Compare YOLOv8s against the YOLOv8n v3 baseline on the same source and preparation. A larger model may improve localization but needs more device resources. This is an architecture-capacity experiment, not a reproduction of a clinical paper. |
| 14_7_calculus_yolov10s | 14.7 Calculus YOLOv10s paper-inspired comparison |
| 14_8_calculus_grouped_split | 14.8 - Conservative source-image grouping. Historical calculus validation contains repeated source scenes. Preserve the existing validation membership and remove connected training images. Source test remains unopened. Similarity links are conservative exclusions, not confirmed patient identities. |
| 14_9n_calculus_grouped_yolov8n | 14.9n - YOLOv8n controlled grouped baseline. Positive-only calculus localization on a conservative source-group split. Historical scores use a different split and are context only. One seed, no test evaluation. Every image and label is checked against the locally audited manifest. |
| 14_9s_calculus_grouped_yolov8s | 14.9s - YOLOv8s controlled grouped baseline. Positive-only calculus localization on a conservative source-group split. Historical scores use a different split and are context only. One seed, no test evaluation. Every image and label is checked against the locally audited manifest. |
| 14_10_calculus_grouped_yolov8s_p2 | 14.10 - YOLOv8s with a P2 detection head |
| 14_11_calculus_grouped_yolov8s_960 | 14.11 - YOLOv8s grouped calculus at 960 px |
| 14_12_calculus_grouped_yolo11s | 14.12 - YOLO11s grouped calculus comparison. Compare COCO-pretrained YOLO11s with the YOLOv8s baseline on the frozen source-group split. Keep training and validation settings identical. Model architecture and pretrained weights change together. One seed provides an exploratory comparison. |
| 14_13_calculus_yolo11s_mosaic_half | 14.13 half - YOLO11s mosaic augmentation comparison |
| 14_13_calculus_yolo11s_mosaic_none | 14.13 none - YOLO11s mosaic augmentation comparison |
| 14_14_calculus_yolo11s_repeat | 14.14 repeat - YOLO11s calculus follow-up. The seed-42 mosaic-0.5 run achieved 53.12% mAP50 and 23.42% mAP50-95 on frozen validation. This run uses mosaic 0.5 and seed 43. The repeat changes the seed while the three-quarter arm changes mosaic probability. One run cannot establish a stable advantage. |
| 14_14_calculus_yolo11s_threequarter | 14.14 threequarter - YOLO11s calculus follow-up. The seed-42 mosaic-0.5 run achieved 53.12% mAP50 and 23.42% mAP50-95 on frozen validation. This run uses mosaic 0.75 and seed 42. The repeat changes the seed while the three-quarter arm changes mosaic probability. One run cannot establish a stable advantage. |
| 14_15_calculus_sliced | 14.15 - Sliced training for small calculus regions |
| 14_16_calculus_yolo26s | 14.16 - YOLO26s calculus detector comparison. Train the newer COCO-pretrained YOLO26s architecture on the same grouped source images. Architecture, pretrained checkpoint and Ultralytics version differ from YOLO11s. Other training settings are aligned. Test remains unopened. |
| 14_17_calculus_sahi_inference | 14.17 - SAHI sliced inference on fixed calculus validation |
| 14_18_oralhygiene_data_audit | 14.18 - Oral hygiene calculus data audit |
| 14_19_oralhygiene_data_preparation | 14.19 - Screen and prepare additional calculus training images |
| 14_20_calculus_oralhygiene_mixed | 14.20 mixed - Screened calculus source experiment |
| 14_20_calculus_oralhygiene_transfer | 14.20 transfer - Screened calculus source experiment |
| 14_21_oralhygiene_benchmark_preparation | 14.21 - A grouped close-up calculus benchmark |
| 14_22_calculus_crop_yolo11s | 14.22 - Close-up calculus source-specific detector |
| 14_23_calculus_crop_v8s_p2 | 14.23 - Close-up calculus with a P2 small-region detector |
| 14_24_calculus_weighted_box_fusion | 14.24 - Weighted box fusion for calculus |
| 14_25_additional_calculus_preparation | 14.25 - Prepare additional calculus-positive training images |
| 14_26_calculus_additional_mixed | 14.26 - Additional calculus sources: mixed |
| 14_27_calculus_additional_continued | 14.27 - Additional calculus sources: continued |
| 14_28_calculus_rtdetr | 14.28 - Calculus detection with rtdetr |
| 14_29_calculus_yolov9c | 14.29 - Calculus detection with yolov9c |
| 14_30_calculus_inner_ciou | 14.30 - Calculus detection with inner_ciou |
| 14_31_calculus_wise_iou_v1 | 14.31 - Calculus detection with wise_iou_v1 |
| 14_32_pknu_data_preparation | 14.32 - Prepare a PKNU calculus image-label development set |
| 14_33_calculus_pknu_negative | 14.33 - PKNU calculus adaptation: negative |
| 14_34_calculus_pknu_weak | 14.34 - PKNU calculus adaptation: weak |
| 14_35_calculus_source_yolo11s | 14.35 - Source-specific grouped calculus benchmark: yolo11s |
| 14_36_calculus_source_yolo26s | 14.36 - Source-specific grouped calculus benchmark: yolo26s |
| 14_37_calculus_focused_yolo11s | 14.37 - Bounded source-specific calculus benchmark: yolo11s |
| 14_38_calculus_focused_yolo26s | 14.38 - Bounded source-specific calculus benchmark: yolo26s |
| 14_39_calculus_dual_validation_yolo11s | 14.39 - Two-domain calculus validation: yolo11s |
| 14_40_calculus_dual_validation_yolo26s | 14.40 - Two-domain calculus validation: yolo26s |
| 14_41_calculus_crop_dual_validation_yolo11m | 14.41 - Two-domain calculus validation: yolo11m |
| 14_42_calculus_crop_dual_validation_yolo26s | 14.42 - Two-domain calculus validation: yolo26s |
| 14_43_calculus_mixed_dual_validation_yolo26s | 14.43 - Two-domain calculus validation: yolo26s |
| 14_44_calculus_mixed_dual_validation_yolo11s | 14.44 - Two-domain calculus validation: yolo11s |
| 14_45_calculus_balanced_yolo26s | 14.45 - Two-domain calculus validation: yolo26s |
| 14_46_calculus_balanced_transfer_yolo26s | 14.46 - Two-domain calculus validation: yolo26s |
| 14_47_calculus_extra_coco_yolo26s | 14.47 - Two-domain calculus validation: yolo26s |
| 14_48_calculus_extra_transfer_yolo26s | 14.48 - Two-domain calculus validation: yolo26s |

### Alignment

**Table 45. Alignment.**
| Notebook | Task from the notebook introduction |
|---|---|
| 16_1_alignment_source_audit | 16.1 - Alignment source and box audit. Inspect the author-linked OMNI train/validation data and shortlist Roboflow OCCLSAL ORTHO AI. The target labels are upper midline diastema and anterior crowding on frontal photographs. Source test content is held out. |
| 16_2_frontal_yolo11_baseline | 16.2 - Frontal alignment detector. Train YOLO11n on reviewed frontal photos. The two target labels are upper midline diastema and anterior crowding. |
| 16_2b_frontal_alignment_comparison | 16.2b - YOLO11s capacity comparison. Matched frontal alignment experiment. Data, validation, seed and training settings match notebook 16.2. Initialization uses standard YOLO11s weights. |
| 16_2c_frontal_alignment_comparison | 16.2c - YOLO11n occlusal initialization comparison. Matched frontal alignment experiment. Data, validation, seed and training settings match notebook 16.2. Initialization uses verified 16.3 checkpoint. |
| 16_3_occlusal_source_baseline | 16.3 - Occlusal alignment source benchmark. Exploratory source-view experiment. These photographs show occlusal views, and crowding includes posterior regions. This evaluation does not establish performance on frontal phone photos. Training omits candidate near duplicates from the source train split. The source test remains unopened. |
| 16_4_frontal_pilot_audit | 16.4 - Frontal alignment pilot preparation. Verify the 36 source-image candidates, preserve source split and inspect actual photographs. The original OMNI annotations use a broader tooth misalignment category. Target boxes and target-negative status require separate annotation. |
| 16_5_n960_occlusal_comparison | 16.5 n960 - Occlusal alignment comparison. Exploratory source-view experiment on the frozen 16.3 dataset. Source crowding includes posterior regions. Results do not measure frontal phone-photo performance. Validation contains 38 target-positive images and six diastema instances. |
| 16_5_s_occlusal_comparison | 16.5 s - Occlusal alignment comparison. Exploratory source-view experiment on the frozen 16.3 dataset. Source crowding includes posterior regions. Results do not measure frontal phone-photo performance. Validation contains 38 target-positive images and six diastema instances. |
| 16_6_occlusal_error_audit | 16.6 - Alignment validation error audit |
| 16_7_frontal_annotation_pilot | 16.7 - Frontal alignment annotation pilot. Prepare a local review packet. Candidate photographs are not confirmed frontal views or target labels. Do not publish images while redistribution terms are unverified. |
| 16_8_frontal_review_readiness | 16.8 - Frontal review readiness. Validate reviewer decisions and box geometry before preparing a training dataset. Pending cases are excluded; the audit is not a clinical validation. |
| 16_9_frontal_candidate_expansion | 16.9 - OMNI frontal candidate expansion and split audit. This notebook expands a 36-image pilot to all 724 source filename suffix-1 candidates. The suffix prioritizes review; it is not a view or clinical label. The original archive remains immutable and test data remain closed. |
| 16_10_agent_visual_annotation_pilot | 16.10 - Visual target annotation pilot. Manually inspect original-resolution images selected from the source train split. The occlusal checkpoint scores were used only to prioritize review. These are provisional visual research annotations by Codex, not orthodontist diagnoses or an independent validation set. |
| 16_11_agent_active_review | 16.11 - Agent visual review: model miss and explicit negative |
| 16_12_agent_review_manifest | 16.12 - Consolidate provisional visual review. Combine the inspected source-train examples from 16.10, 16.11, 16.13 and 16.14 and the explicit crowding review batch into one auditable research manifest. Preserve uncertain target states and exact source provenance. This notebook does not create a training dataset or claim clinical ground truth. |
| 16_13_midline_seam_review | 16.13 - Midline seam review batch. A simple grayscale seam score ranks source-train images for visual inspection. It is a retrieval aid, not a disease classifier. Eight original images with visible separation of the upper central incisors were manually inspected and boxed by Codex. Other target status remains uncertain. |
| 16_14_visual_negative_review | 16.14 - Explicit visual negative review. Select frontal source-train images from a low seam-score sample, inspect the originals, and record both target states separately. A low computer score never creates a negative label by itself. Ambiguous or partly hidden anterior alignment remains uncertain. |
| 16_15_local_phone_alignment_probe | 16.15 - Local Phone-Photo Alignment Transfer Probe. This notebook applies the three completed, hash-identified YOLO11 checkpoints to six owner-provided phone images. It is a **private, qualitative domain-transfer check**. It is not a clinical evaluation and it does not estimate accuracy. |
| 16_16_roboflow_candidate_audit | 16.16 - Roboflow candidate audit and two-class package |
| 16_17_visible_yolo11n_baseline | 16.17 - YOLO11n visible alignment baseline |
| 16_18_visible_yolo11s_comparison | 16.18 - YOLO11s matched capacity comparison |
| 16_19_visible_cross_view_transfer | 16.19 - Occlusal-to-visible cross-view transfer |
| 16_20_external_candidate_audit | 16.20 - External Alignment Candidate Audit. This notebook audits three owner-supplied Roboflow YOLO exports for the spacing/crowding branch. The purpose is data qualification before any new training. |
| 16_21_gigikita_crowding_yolo11s_baseline | 16.21 - GigiKita single-class crowding baseline |
| 16_22_gigikita_crowding_yolo11s_960_resolution_control | 16.22 - GigiKita crowding resolution control at 960 px |
| 16_23_gigikita_crowding_matched_640_control | 16.23 - GigiKita crowding matched 640 px control. Nebiaj et al. (2026) used 960 px intraoral images and reported 90.1% crowding AP50 on a private clinician-guided cohort. This motivates testing resolution, but its score is not comparable to this source-label benchmark. |
| 16_24_gigikita_crowding_yolo11m_comparison | 16.24 - Paper-motivated YOLO11m crowding comparison. Compare COCO-pretrained YOLO11m with the completed YOLO11s 640 reference on the same locked GigiKita split. Source labels are not clinically adjudicated; the test split is not opened. |
| 16_25_gigikita_crowding_yolo11s_seed42 | 16.25 - Crowding YOLO11s second seed. Repeat the frozen 640 px experiment with seed 42 to assess sensitivity to random initialization and sample ordering. This is a reproducibility experiment on the source-defined crowding label. |
| 16_26_teeth_gap_data_preparation | 16.26 - Prepare spacing images from teeth_gap v1 |
| 16_27_teeth_gap_yolo11s_baseline | 16.27 - Source-specific spacing detector baseline |
| 16_28_teeth_gap_yolov8s_p2 | 16.28 - P2 detector for visible spacing |
| 16_29_teeth_gap_transfer_features | 16.29 - Spacing transfer: features |
| 16_30_teeth_gap_transfer_mapped_head | 16.30 - Spacing transfer: mapped_head |
| 16_31_spacing_weighted_box_fusion | 16.31 - Weighted box fusion for spacing |
| 16_32_crowding_weighted_box_fusion | 16.32 - Weighted-box fusion for crowding |
| 16_33_crowding_yolo26s | 16.33 - Crowding YOLO26s architecture comparison. Train a pretrained YOLO26s on the frozen GigiKita source-defined crowding dataset and compare with the earlier YOLO11s results. The validation was used repeatedly; grouping is approximate and patient independence is unknown. No source test images are opened. |
| 16_34_spacing_yolo26s | 16.34 - Spacing YOLO26s architecture comparison. Train a pretrained YOLO26s on the existing 119-image training set and fixed 22-image validation. This is a small source-defined positive-only development cohort; annotation semantics are heterogeneous, and patient independence is unknown. The source test remains unopened. |
| 16_35_crowding_quality_subset | 16.35 - Predefined image-quality development subset |
| 16_36_crowding_quality_baseline | 16.36 - Evaluate the quality-defined crowding subset |
| 16_37_spacing_visible_specialist | 16.37 - Source-defined gap or spacing specialist |
| 16_38_crowding_matched_cohort_evaluation | 16.38 - Matched evaluation of crowding detectors on two source cohorts |
| 16_39_spacing_clean_validation_evaluation | 16.39 - Spacing validation sensitivity evaluation\n\nEvaluate the SHA256-verified YOLO26s specialist and YOLO11s baseline on all 477 source-validation images and a 473-image sensitivity cohort excluding the four manually adjudicated validation counterparts of known train duplicates. The 473 cohort removes those four known validation pairs; other undetected overlap may remain. Both are repeatedly used development validation, not independent tests. This evaluation runs on CPU, so do not combine its YOLO26s mAP50 directly with the prior GPU result.\n. Use the exact Ultralytics version from the specialist run. This is evaluation only and runs on CPU because the Kaggle GPU quota is exhausted. |
| 16_40_spacing_clean_train_yolo26s | 16.40 - Gap or spacing specialist with known-overlap train images removed |
| 16_41_crowding_paper_recipe_yolo11m | 16.41 - Paper-motivated YOLO11m recipe for crowding |
| 16_42_crowding_fipdz_addon_yolo26s | 16.42 - Crowding data add-on with screened FIPDZ training images. Does adding a small, screened set of positive FIPDZ training photos improve the fixed GigiKita crowding detector? The full GigiKita validation remains the only primary score. FIPDZ validation and test data are not inputs to this experiment. |
| 16_43_spacing_paper_recipe_yolo11m | 16.43 - Paper-motivated YOLO11m recipe for spacing. This is one controlled, high-resolution recipe comparison for the source label `gap_or_spacing`. It uses only the fixed train and validation partitions, removes four visually confirmed duplicate train frames, and preserves every validation image. It does not use or mount the source test split. |
| 16_44_crowding_dual_validation_final | 16.44 - Final crowding checkpoint and dual validation audit. This notebook independently re-evaluates the completed YOLO26s crowding checkpoint on: |
| 16_45_spacing_dual_validation_quality_audit | 16.45 - Spacing Validation Quality Audit. This notebook compares one existing spacing checkpoint on the complete locked development validation and a secondary cohort selected using image-only thresholds declared before scoring. The secondary cohort is descriptive; it does not replace the primary metric or represent an independent test set. |
| 16_46_spacing_source_data_audit | 16.46 - Spacing Source Data Audit. This notebook audits the exact public train/validation package used by the current spacing detector before proposing another training run. It checks the immutable package, class counts, image properties, box geometry and a fixed visual sample. |
| 16_47_spacing_yolov8_p2_full_split | 16.47 - Matched YOLOv8s vs YOLOv8s-P2 for Spacing. Can an extra high-resolution stride-4 detection head improve detection of the small `gap_or_spacing` boxes in our fixed GigiKita benchmark? |
| 16_48_spacing_sahi_inference | 16.48 - Full-frame versus SAHI sliced inference for spacing. Does fixed 320 px slicing improve `gap_or_spacing` localization when the target boxes are very small in 512 px selfies? This is an inference-method ablation using the already trained YOLO11m checkpoint from 16.43. It does not train or select a new checkpoint. |
| 16_49_crowding_current_wbf_comparison | 16.49 - Current crowding finalists: single models vs WBF |
| 16_50_spacing_tta_comparison | DS Spacing TTA Fixed 20261122 |
| 16_51_crowding_tta_comparison | DS Crowding TTA Fixed 20261122 |
| 16_52_spacing_sliced_training_comparison | 16.52 - Full-frame training vs sliced training for spacing |
| 16_53_crowding_mosaic_ablation | 16.53 - Does removing mosaic improve crowding detection? |
| 16_54_crowding_multiscale | 16.54 - Multi-scale training for crowding. Compare fixed 640 px training against multi-scale training around 640 px, with mosaic 0.5 in both arms. Evaluate both at 640 px on the fixed primary and quality cohorts. |
| 16_55_crowding_resolution_eval | Crowding inference resolution comparison. Score the same checkpoint at 576, 640 and 704 px on the complete GigiKita validation. This development sweep uses single-pass inference. |
| 16_56_spacing_error_audit | Spacing error audit. Measure whether gaps are missed or poorly localized by the historical checkpoint. The checkpoint had known train/validation near-duplicate exposure. Use scores as development diagnostics. |
| 16_57_iop_compass_center_audit | Spacing: IOP-Compass Frontal Data Audit |
| 16_58_iop_spacing_geometry_review_queue | Spacing: Geometry-Based Candidate Review |
| 16_59_iop_train_review_atlas | 16.59 - IOP-Compass training-only visual review atlas |
| 16_60_iop_cross_source_overlap_audit | 16.60 - IOP-Compass vs locked validation overlap audit. Screen every IOP-Compass center photograph against all 477 images in the frozen project validation set before using IOP as training-only transfer data. This notebook does not create labels or train a model. |
| 16_61_yolo26_seg_to_detect_transfer_smoke | 16.61 - YOLO26-seg to YOLO26-detect transfer smoke |
| 16_62_spacing_iop_anatomy_transfer | 16.62 - IOP Tooth-Mask Anatomy Pretraining vs Matched Spacing Baseline. Does supervised tooth-boundary pretraining on the FDI 11/21 contours in IOP-Compass improve visible midline-gap detection after fine-tuning, compared with the same COCO-pretrained YOLO26s detector trained on the exact same spacing data? |
| 16_63_spacing_prediction_error_audit | 16.63 - Spacing Prediction Error Audit. Compare the already-trained YOLO26s control and tooth-anatomy-transfer checkpoints at the prediction level. This is inference and diagnosis only; it does not retrain, tune thresholds, or change the locked validation set. |
| 16_64_spacing_ciou_nwd_ablation | 16.64 - CIoU vs CIoU-NWD Spacing Regression. Can a scale-tolerant normalized Wasserstein distance (NWD) term improve localization of tiny visible-gap boxes when combined with YOLO26's native CIoU regression objective? |
| 16_65_spacing_validation_atlas_and_artifact_collection | 16.65 - Spacing Validation Review Atlas and Artifact Collection. This CPU-only notebook has two jobs: (1) collect only the NWD experiment's pinned summary and best checkpoints from its completed Kaggle run, and (2) make a blind, image-only atlas of the complete locked 477-image validation for the predeclared camera-ready review. |
| 16_66_spacing_full_vs_camera_ready_evaluation | 16.66 - Full Validation vs Camera-Ready Subgroup |
| 16_67_spacing_train_addon_ablation | 16.67 - Train-only external-data adaptation for tooth spacing. Does adding a small, screened external source improve the spacing detector when the architecture, tooth-anatomy initialization, NWD loss, seed, training schedule, and locked validation are held constant? |
| 16_68_dentalmate_v3_train_valid_audit | 16.68 - DentalMate v3 Train/Validation Audit. This notebook checks whether the downloaded Roboflow DentalMate v3 export can contribute spacing or malalignment labels to the current project. |
| 16_69_ghqwdo_v2_spacing_audit | 16.69 - Dental Disease v2 Diastema Data Audit. This notebook audits the newly downloaded AI WideTech / Roboflow `ghqwdo-glvhdvh` v2 YOLOv8 archive as a possible **positive-only train addition** for the project's `gap_or_spacing` detector. |
| 16_70_spacing_context_crop_ablation | 16.70 - Scale-preserving context crops for diastema detection. Does restricting mixed-panel source images to a target-centered local context window help the spacing detector, while preserving the original pixel scale and annotation geometry? |
| 16_71_spacing_train_addon_quality_filter | 16.71 - Train-only spacing add-on quality filter |
| 16_72_spacing_screened_addon_ablation | 16.72 - Train-only screened-data adaptation for tooth spacing. Does a predeclared image/task-compatibility screen on an external train-only source improve the spacing detector when the architecture, tooth-anatomy initialization, NWD loss, seed, training schedule, and locked validation are held constant? |
| 16_73_spacing_negative_filter_ablation | 16.73 - Train-only negative-label filtering for tooth spacing. Does excluding likely incomplete-label negatives improve a single-class spacing detector? |
| 16_74_spacing_auxiliary_detection | 16.74 - Auxiliary malposition supervision for spacing detection. Does training a shared YOLO26s detector to recognize both `gap_or_spacing` and the already-annotated `malposition_present` class improve spacing detection? |
