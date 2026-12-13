# 3. Experiment sequence and notebook register

One model change and one data change can be traced separately. The GigiKita YOLO11s baseline reached 67.26% / 31.24%. The locked YOLO26s reached 68.75% / 31.33%. Adding screened FIPDZ images to YOLO26s at 640 pixels, seed 42, for 35 epochs raised both metrics. Fusing multiple models produced a different tradeoff under the common COCO evaluator. Separate model and evaluator choices when presenting that result.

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
| [16_21_gigikita_crowding_yolo11s_baseline](../../../notebooks/alignment/16_21_gigikita_crowding_yolo11s_baseline.ipynb) | GigiKita single-class crowding baseline |
| [16_22_gigikita_crowding_yolo11s_960_resolution_control](../../../notebooks/alignment/16_22_gigikita_crowding_yolo11s_960_resolution_control.ipynb) | GigiKita crowding resolution control at 960 px |
| [16_23_gigikita_crowding_matched_640_control](../../../notebooks/alignment/16_23_gigikita_crowding_matched_640_control.ipynb) | GigiKita crowding matched 640 px control |
| [16_24_gigikita_crowding_yolo11m_comparison](../../../notebooks/alignment/16_24_gigikita_crowding_yolo11m_comparison.ipynb) | Paper-motivated YOLO11m crowding comparison |
| [16_25_gigikita_crowding_yolo11s_seed42](../../../notebooks/alignment/16_25_gigikita_crowding_yolo11s_seed42.ipynb) | Crowding YOLO11s second seed |
| [16_32_crowding_weighted_box_fusion](../../../notebooks/alignment/16_32_crowding_weighted_box_fusion.ipynb) | Weighted-box fusion for crowding |
| [16_33_crowding_yolo26s](../../../notebooks/alignment/16_33_crowding_yolo26s.ipynb) | Crowding YOLO26s architecture comparison |
| [16_35_crowding_quality_subset](../../../notebooks/alignment/16_35_crowding_quality_subset.ipynb) | Predefined image-quality development subset |
| [16_36_crowding_quality_baseline](../../../notebooks/alignment/16_36_crowding_quality_baseline.ipynb) | Evaluate the quality-defined crowding subset |
| [16_38_crowding_matched_cohort_evaluation](../../../notebooks/alignment/16_38_crowding_matched_cohort_evaluation.ipynb) | Matched evaluation of crowding detectors on two source cohorts |
| [16_41_crowding_paper_recipe_yolo11m](../../../notebooks/alignment/16_41_crowding_paper_recipe_yolo11m.ipynb) | Paper-motivated YOLO11m recipe for crowding |
| [16_42_crowding_fipdz_addon_yolo26s](../../../notebooks/alignment/16_42_crowding_fipdz_addon_yolo26s.ipynb) | Crowding data add-on with screened FIPDZ training images |
| [16_44_crowding_dual_validation_final](../../../notebooks/alignment/16_44_crowding_dual_validation_final.ipynb) | Final crowding checkpoint and dual validation audit |
| [16_49_crowding_current_wbf_comparison](../../../notebooks/alignment/16_49_crowding_current_wbf_comparison.ipynb) | Current crowding finalists: single models vs WBF |
| [16_51_crowding_tta_comparison](../../../notebooks/alignment/16_51_crowding_tta_comparison.ipynb) | DS Crowding TTA Fixed 20261122 |
| [16_53_crowding_mosaic_ablation](../../../notebooks/alignment/16_53_crowding_mosaic_ablation.ipynb) | Does removing mosaic improve crowding detection? |
| [16_54_crowding_multiscale](../../../notebooks/alignment/16_54_crowding_multiscale.ipynb) | Multi-scale training for crowding |
| [16_55_crowding_resolution_eval](../../../notebooks/alignment/16_55_crowding_resolution_eval.ipynb) | Crowding inference resolution comparison |
