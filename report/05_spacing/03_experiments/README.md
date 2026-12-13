# 3. Experiment sequence and notebook register

A high-resolution P2 head, sliced inference and transfer from tooth anatomy explored feature detail and scale. The most informative paired comparison fixed the detector, initialization, assignments, classification and schedule while replacing half of the CIoU localization term with normalized Wasserstein distance. The scale of 17.79 pixels came from train boxes. A later data-only arm extracted one 320-pixel target-centered crop and placed it on a 640-pixel canvas, preserving target size. After excluding partial targets and duplicates it added 536 crops with 662 boxes.

The early audit and camera-view pilots are shared by both alignment labels. The register describes the purpose of each notebook. Completion and measured results are established by the linked result receipts.

| Notebook, in numeric order | Task |
|---|---|
| [16_1_alignment_source_audit](../../../notebooks/alignment/16_1_alignment_source_audit.ipynb) | Alignment source and box audit |
| [16_2_frontal_yolo11_baseline](../../../notebooks/alignment/16_2_frontal_yolo11_baseline.ipynb) | Frontal alignment detector |
| [16_2b_frontal_alignment_comparison](../../../notebooks/alignment/16_2b_frontal_alignment_comparison.ipynb) | YOLO11s capacity comparison |
| [16_2c_frontal_alignment_comparison](../../../notebooks/alignment/16_2c_frontal_alignment_comparison.ipynb) | YOLO11n occlusal initialization comparison |
| [16_3_occlusal_source_baseline](../../../notebooks/alignment/16_3_occlusal_source_baseline.ipynb) | Occlusal alignment source benchmark |
| [16_4_frontal_pilot_audit](../../../notebooks/alignment/16_4_frontal_pilot_audit.ipynb) | Frontal alignment pilot preparation |
| [16_5_n960_occlusal_comparison](../../../notebooks/alignment/16_5_n960_occlusal_comparison.ipynb) | n960 - Occlusal alignment comparison |
| [16_5_s_occlusal_comparison](../../../notebooks/alignment/16_5_s_occlusal_comparison.ipynb) | s - Occlusal alignment comparison |
| [16_6_occlusal_error_audit](../../../notebooks/alignment/16_6_occlusal_error_audit.ipynb) | Alignment validation error audit |
| [16_7_frontal_annotation_pilot](../../../notebooks/alignment/16_7_frontal_annotation_pilot.ipynb) | Frontal alignment annotation pilot |
| [16_8_frontal_review_readiness](../../../notebooks/alignment/16_8_frontal_review_readiness.ipynb) | Frontal review readiness |
| [16_9_frontal_candidate_expansion](../../../notebooks/alignment/16_9_frontal_candidate_expansion.ipynb) | OMNI frontal candidate expansion and split audit |
| [16_10_agent_visual_annotation_pilot](../../../notebooks/alignment/16_10_agent_visual_annotation_pilot.ipynb) | Visual target annotation pilot |
| [16_11_agent_active_review](../../../notebooks/alignment/16_11_agent_active_review.ipynb) | Agent visual review: model miss and explicit negative |
| [16_12_agent_review_manifest](../../../notebooks/alignment/16_12_agent_review_manifest.ipynb) | Consolidate provisional visual review |
| [16_13_midline_seam_review](../../../notebooks/alignment/16_13_midline_seam_review.ipynb) | Midline seam review batch |
| [16_14_visual_negative_review](../../../notebooks/alignment/16_14_visual_negative_review.ipynb) | Explicit visual negative review |
| [16_15_local_phone_alignment_probe](../../../notebooks/alignment/16_15_local_phone_alignment_probe.ipynb) | Local Phone-Photo Alignment Transfer Probe |
| [16_16_roboflow_candidate_audit](../../../notebooks/alignment/16_16_roboflow_candidate_audit.ipynb) | Roboflow candidate audit and two-class package |
| [16_17_visible_yolo11n_baseline](../../../notebooks/alignment/16_17_visible_yolo11n_baseline.ipynb) | YOLO11n visible alignment baseline |
| [16_18_visible_yolo11s_comparison](../../../notebooks/alignment/16_18_visible_yolo11s_comparison.ipynb) | YOLO11s matched capacity comparison |
| [16_19_visible_cross_view_transfer](../../../notebooks/alignment/16_19_visible_cross_view_transfer.ipynb) | Occlusal-to-visible cross-view transfer |
| [16_20_external_candidate_audit](../../../notebooks/alignment/16_20_external_candidate_audit.ipynb) | External Alignment Candidate Audit |
| [16_26_teeth_gap_data_preparation](../../../notebooks/alignment/16_26_teeth_gap_data_preparation.ipynb) | Prepare spacing images from teeth_gap v1 |
| [16_27_teeth_gap_yolo11s_baseline](../../../notebooks/alignment/16_27_teeth_gap_yolo11s_baseline.ipynb) | Source-specific spacing detector baseline |
| [16_28_teeth_gap_yolov8s_p2](../../../notebooks/alignment/16_28_teeth_gap_yolov8s_p2.ipynb) | P2 detector for visible spacing |
| [16_29_teeth_gap_transfer_features](../../../notebooks/alignment/16_29_teeth_gap_transfer_features.ipynb) | Spacing transfer: features |
| [16_30_teeth_gap_transfer_mapped_head](../../../notebooks/alignment/16_30_teeth_gap_transfer_mapped_head.ipynb) | Spacing transfer: mapped_head |
| [16_31_spacing_weighted_box_fusion](../../../notebooks/alignment/16_31_spacing_weighted_box_fusion.ipynb) | Weighted box fusion for spacing |
| [16_34_spacing_yolo26s](../../../notebooks/alignment/16_34_spacing_yolo26s.ipynb) | Spacing YOLO26s architecture comparison |
| [16_37_spacing_visible_specialist](../../../notebooks/alignment/16_37_spacing_visible_specialist.ipynb) | Source-defined gap or spacing specialist |
| [16_39_spacing_clean_validation_evaluation](../../../notebooks/alignment/16_39_spacing_clean_validation_evaluation.ipynb) | Spacing validation sensitivity evaluation\n\nEvaluate the SHA256-verified YOLO26s specialist and YOLO11s baseline on all 477 source-validation images and a 473-image sensitivity cohort excluding the four manually adjudicated validation counterparts of known train duplicates. The 473 cohort removes those four known validation pairs; other undetected overlap may remain. Both are repeatedly used development validation, not independent tests. This evaluation runs on CPU, so do not combine its YOLO26s mAP50 directly with the prior GPU result.\n |
| [16_40_spacing_clean_train_yolo26s](../../../notebooks/alignment/16_40_spacing_clean_train_yolo26s.ipynb) | Gap or spacing specialist with known-overlap train images removed |
| [16_43_spacing_paper_recipe_yolo11m](../../../notebooks/alignment/16_43_spacing_paper_recipe_yolo11m.ipynb) | Paper-motivated YOLO11m recipe for spacing |
| [16_45_spacing_dual_validation_quality_audit](../../../notebooks/alignment/16_45_spacing_dual_validation_quality_audit.ipynb) | Spacing Validation Quality Audit |
| [16_46_spacing_source_data_audit](../../../notebooks/alignment/16_46_spacing_source_data_audit.ipynb) | Spacing Source Data Audit |
| [16_47_spacing_yolov8_p2_full_split](../../../notebooks/alignment/16_47_spacing_yolov8_p2_full_split.ipynb) | Matched YOLOv8s vs YOLOv8s-P2 for Spacing |
| [16_48_spacing_sahi_inference](../../../notebooks/alignment/16_48_spacing_sahi_inference.ipynb) | Full-frame versus SAHI sliced inference for spacing |
| [16_50_spacing_tta_comparison](../../../notebooks/alignment/16_50_spacing_tta_comparison.ipynb) | DS Spacing TTA Fixed 20261122 |
| [16_52_spacing_sliced_training_comparison](../../../notebooks/alignment/16_52_spacing_sliced_training_comparison.ipynb) | Full-frame training vs sliced training for spacing |
| [16_56_spacing_error_audit](../../../notebooks/alignment/16_56_spacing_error_audit.ipynb) | Spacing error audit |
| [16_57_iop_compass_center_audit](../../../notebooks/alignment/16_57_iop_compass_center_audit.ipynb) | Spacing: IOP-Compass Frontal Data Audit |
| [16_58_iop_spacing_geometry_review_queue](../../../notebooks/alignment/16_58_iop_spacing_geometry_review_queue.ipynb) | Spacing: Geometry-Based Candidate Review |
| [16_59_iop_train_review_atlas](../../../notebooks/alignment/16_59_iop_train_review_atlas.ipynb) | IOP-Compass training-only visual review atlas |
| [16_60_iop_cross_source_overlap_audit](../../../notebooks/alignment/16_60_iop_cross_source_overlap_audit.ipynb) | IOP-Compass vs locked validation overlap audit |
| [16_61_yolo26_seg_to_detect_transfer_smoke](../../../notebooks/alignment/16_61_yolo26_seg_to_detect_transfer_smoke.ipynb) | YOLO26-seg to YOLO26-detect transfer smoke |
| [16_62_spacing_iop_anatomy_transfer](../../../notebooks/alignment/16_62_spacing_iop_anatomy_transfer.ipynb) | IOP Tooth-Mask Anatomy Pretraining vs Matched Spacing Baseline |
| [16_63_spacing_prediction_error_audit](../../../notebooks/alignment/16_63_spacing_prediction_error_audit.ipynb) | Spacing Prediction Error Audit |
| [16_64_spacing_ciou_nwd_ablation](../../../notebooks/alignment/16_64_spacing_ciou_nwd_ablation.ipynb) | CIoU vs CIoU-NWD Spacing Regression |
| [16_65_spacing_validation_atlas_and_artifact_collection](../../../notebooks/alignment/16_65_spacing_validation_atlas_and_artifact_collection.ipynb) | Spacing Validation Review Atlas and Artifact Collection |
| [16_66_spacing_full_vs_camera_ready_evaluation](../../../notebooks/alignment/16_66_spacing_full_vs_camera_ready_evaluation.ipynb) | Full Validation vs Camera-Ready Subgroup |
| [16_67_spacing_train_addon_ablation](../../../notebooks/alignment/16_67_spacing_train_addon_ablation.ipynb) | Train-only external-data adaptation for tooth spacing |
| [16_68_dentalmate_v3_train_valid_audit](../../../notebooks/alignment/16_68_dentalmate_v3_train_valid_audit.ipynb) | DentalMate v3 Train/Validation Audit |
| [16_69_ghqwdo_v2_spacing_audit](../../../notebooks/alignment/16_69_ghqwdo_v2_spacing_audit.ipynb) | Dental Disease v2 Diastema Data Audit |
| [16_70_spacing_context_crop_ablation](../../../notebooks/alignment/16_70_spacing_context_crop_ablation.ipynb) | Scale-preserving context crops for diastema detection |
| [16_71_spacing_train_addon_quality_filter](../../../notebooks/alignment/16_71_spacing_train_addon_quality_filter.ipynb) | Train-only spacing add-on quality filter |
| [16_72_spacing_screened_addon_ablation](../../../notebooks/alignment/16_72_spacing_screened_addon_ablation.ipynb) | Train-only screened-data adaptation for tooth spacing |
| [16_73_spacing_negative_filter_ablation](../../../notebooks/alignment/16_73_spacing_negative_filter_ablation.ipynb) | Train-only negative-label filtering for tooth spacing |
| [16_74_spacing_auxiliary_detection](../../../notebooks/alignment/16_74_spacing_auxiliary_detection.ipynb) | Auxiliary malposition supervision for spacing detection |
