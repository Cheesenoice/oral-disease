# Calculus

| Notebook | Task from the notebook introduction |
|---|---|
| [13_1_calculus_source_audit](../../notebooks/calculus/13_1_calculus_source_audit.ipynb) | 13.1 Calculus source audit. Inspect the immutable public source archive and its annotation schema before training. The original test images remain unopened. |
| [14_1_calculus_baseline](../../notebooks/calculus/14_1_calculus_baseline.ipynb) | 14.1 Visible calculus detection baseline. Train a reproducible YOLOv8n baseline on the public Singh868 v1 training and validation splits. A separate clinical review is required for the source labels. Metrics describe these source images. |
| [14_2_calculus_split_audit](../../notebooks/calculus/14_2_calculus_split_audit.ipynb) | 14.2 Calculus split audit. Inspect the baseline v3 exported positive images. Near-duplicate hashes generate candidates for visual review and do not prove identity or patient leakage. |
| [14_3_calculus_yolo26n](../../notebooks/calculus/14_3_calculus_yolo26n.ipynb) | 14.3 Calculus detection: YOLO26n comparison. Compare with YOLOv8n version 3 using the same source, positive-only data preparation, split, input size, seed and nominal training budget. The Ultralytics version and YOLO training recipes differ, so this is a practical model comparison rather than an architecture-only ablation. |
| [14_4_calculus_yolov8n_960](../../notebooks/calculus/14_4_calculus_yolov8n_960.ipynb) | 14.4 Calculus detection at 960 pixels |
| [14_5_calculus_yolov8s](../../notebooks/calculus/14_5_calculus_yolov8s.ipynb) | 14.5 Calculus detection: YOLOv8s capacity comparison. Compare YOLOv8s against the YOLOv8n v3 baseline on the same source and preparation. A larger model may improve localization but needs more device resources. This is an architecture-capacity experiment, not a reproduction of a clinical paper. |
| [14_7_calculus_yolov10s](../../notebooks/calculus/14_7_calculus_yolov10s.ipynb) | 14.7 Calculus YOLOv10s paper-inspired comparison |
| [14_8_calculus_grouped_split](../../notebooks/calculus/14_8_calculus_grouped_split.ipynb) | 14.8 - Conservative source-image grouping. Historical calculus validation contains repeated source scenes. Preserve the existing validation membership and remove connected training images. Source test remains unopened. Similarity links are conservative exclusions, not confirmed patient identities. |
| [14_9n_calculus_grouped_yolov8n](../../notebooks/calculus/14_9n_calculus_grouped_yolov8n.ipynb) | 14.9n - YOLOv8n controlled grouped baseline. Positive-only calculus localization on a conservative source-group split. Historical scores use a different split and are context only. One seed, no test evaluation. Every image and label is checked against the locally audited manifest. |
| [14_9s_calculus_grouped_yolov8s](../../notebooks/calculus/14_9s_calculus_grouped_yolov8s.ipynb) | 14.9s - YOLOv8s controlled grouped baseline. Positive-only calculus localization on a conservative source-group split. Historical scores use a different split and are context only. One seed, no test evaluation. Every image and label is checked against the locally audited manifest. |
| [14_10_calculus_grouped_yolov8s_p2](../../notebooks/calculus/14_10_calculus_grouped_yolov8s_p2.ipynb) | 14.10 - YOLOv8s with a P2 detection head |
| [14_11_calculus_grouped_yolov8s_960](../../notebooks/calculus/14_11_calculus_grouped_yolov8s_960.ipynb) | 14.11 - YOLOv8s grouped calculus at 960 px |
| [14_12_calculus_grouped_yolo11s](../../notebooks/calculus/14_12_calculus_grouped_yolo11s.ipynb) | 14.12 - YOLO11s grouped calculus comparison. Compare COCO-pretrained YOLO11s with the YOLOv8s baseline on the frozen source-group split. Keep training and validation settings identical. Model architecture and pretrained weights change together. One seed provides an exploratory comparison. |
| [14_13_calculus_yolo11s_mosaic_half](../../notebooks/calculus/14_13_calculus_yolo11s_mosaic_half.ipynb) | 14.13 half - YOLO11s mosaic augmentation comparison |
| [14_13_calculus_yolo11s_mosaic_none](../../notebooks/calculus/14_13_calculus_yolo11s_mosaic_none.ipynb) | 14.13 none - YOLO11s mosaic augmentation comparison |
| [14_14_calculus_yolo11s_repeat](../../notebooks/calculus/14_14_calculus_yolo11s_repeat.ipynb) | 14.14 repeat - YOLO11s calculus follow-up. The seed-42 mosaic-0.5 run achieved 53.12% mAP50 and 23.42% mAP50-95 on frozen validation. This run uses mosaic 0.5 and seed 43. The repeat changes the seed while the three-quarter arm changes mosaic probability. One run cannot establish a stable advantage. |
| [14_14_calculus_yolo11s_threequarter](../../notebooks/calculus/14_14_calculus_yolo11s_threequarter.ipynb) | 14.14 threequarter - YOLO11s calculus follow-up. The seed-42 mosaic-0.5 run achieved 53.12% mAP50 and 23.42% mAP50-95 on frozen validation. This run uses mosaic 0.75 and seed 42. The repeat changes the seed while the three-quarter arm changes mosaic probability. One run cannot establish a stable advantage. |
| [14_15_calculus_sliced](../../notebooks/calculus/14_15_calculus_sliced.ipynb) | 14.15 - Sliced training for small calculus regions |
| [14_16_calculus_yolo26s](../../notebooks/calculus/14_16_calculus_yolo26s.ipynb) | 14.16 - YOLO26s calculus detector comparison. Train the newer COCO-pretrained YOLO26s architecture on the same grouped source images. Architecture, pretrained checkpoint and Ultralytics version differ from YOLO11s. Other training settings are aligned. Test remains unopened. |
| [14_17_calculus_sahi_inference](../../notebooks/calculus/14_17_calculus_sahi_inference.ipynb) | 14.17 - SAHI sliced inference on fixed calculus validation |
| [14_18_oralhygiene_data_audit](../../notebooks/calculus/14_18_oralhygiene_data_audit.ipynb) | 14.18 - Oral hygiene calculus data audit |
| [14_19_oralhygiene_data_preparation](../../notebooks/calculus/14_19_oralhygiene_data_preparation.ipynb) | 14.19 - Screen and prepare additional calculus training images |
| [14_20_calculus_oralhygiene_mixed](../../notebooks/calculus/14_20_calculus_oralhygiene_mixed.ipynb) | 14.20 mixed - Screened calculus source experiment |
| [14_20_calculus_oralhygiene_transfer](../../notebooks/calculus/14_20_calculus_oralhygiene_transfer.ipynb) | 14.20 transfer - Screened calculus source experiment |
| [14_21_oralhygiene_benchmark_preparation](../../notebooks/calculus/14_21_oralhygiene_benchmark_preparation.ipynb) | 14.21 - A grouped close-up calculus benchmark |
| [14_22_calculus_crop_yolo11s](../../notebooks/calculus/14_22_calculus_crop_yolo11s.ipynb) | 14.22 - Close-up calculus source-specific detector |
| [14_23_calculus_crop_v8s_p2](../../notebooks/calculus/14_23_calculus_crop_v8s_p2.ipynb) | 14.23 - Close-up calculus with a P2 small-region detector |
| [14_24_calculus_weighted_box_fusion](../../notebooks/calculus/14_24_calculus_weighted_box_fusion.ipynb) | 14.24 - Weighted box fusion for calculus |
| [14_25_additional_calculus_preparation](../../notebooks/calculus/14_25_additional_calculus_preparation.ipynb) | 14.25 - Prepare additional calculus-positive training images |
| [14_26_calculus_additional_mixed](../../notebooks/calculus/14_26_calculus_additional_mixed.ipynb) | 14.26 - Additional calculus sources: mixed |
| [14_27_calculus_additional_continued](../../notebooks/calculus/14_27_calculus_additional_continued.ipynb) | 14.27 - Additional calculus sources: continued |
| [14_28_calculus_rtdetr](../../notebooks/calculus/14_28_calculus_rtdetr.ipynb) | 14.28 - Calculus detection with rtdetr |
| [14_29_calculus_yolov9c](../../notebooks/calculus/14_29_calculus_yolov9c.ipynb) | 14.29 - Calculus detection with yolov9c |
| [14_30_calculus_inner_ciou](../../notebooks/calculus/14_30_calculus_inner_ciou.ipynb) | 14.30 - Calculus detection with inner_ciou |
| [14_31_calculus_wise_iou_v1](../../notebooks/calculus/14_31_calculus_wise_iou_v1.ipynb) | 14.31 - Calculus detection with wise_iou_v1 |
| [14_32_pknu_data_preparation](../../notebooks/calculus/14_32_pknu_data_preparation.ipynb) | 14.32 - Prepare a PKNU calculus image-label development set |
| [14_33_calculus_pknu_negative](../../notebooks/calculus/14_33_calculus_pknu_negative.ipynb) | 14.33 - PKNU calculus adaptation: negative |
| [14_34_calculus_pknu_weak](../../notebooks/calculus/14_34_calculus_pknu_weak.ipynb) | 14.34 - PKNU calculus adaptation: weak |
| [14_35_calculus_source_yolo11s](../../notebooks/calculus/14_35_calculus_source_yolo11s.ipynb) | 14.35 - Source-specific grouped calculus benchmark: yolo11s |
| [14_36_calculus_source_yolo26s](../../notebooks/calculus/14_36_calculus_source_yolo26s.ipynb) | 14.36 - Source-specific grouped calculus benchmark: yolo26s |
| [14_37_calculus_focused_yolo11s](../../notebooks/calculus/14_37_calculus_focused_yolo11s.ipynb) | 14.37 - Bounded source-specific calculus benchmark: yolo11s |
| [14_38_calculus_focused_yolo26s](../../notebooks/calculus/14_38_calculus_focused_yolo26s.ipynb) | 14.38 - Bounded source-specific calculus benchmark: yolo26s |
| [14_39_calculus_dual_validation_yolo11s](../../notebooks/calculus/14_39_calculus_dual_validation_yolo11s.ipynb) | 14.39 - Two-domain calculus validation: yolo11s |
| [14_40_calculus_dual_validation_yolo26s](../../notebooks/calculus/14_40_calculus_dual_validation_yolo26s.ipynb) | 14.40 - Two-domain calculus validation: yolo26s |
| [14_41_calculus_crop_dual_validation_yolo11m](../../notebooks/calculus/14_41_calculus_crop_dual_validation_yolo11m.ipynb) | 14.41 - Two-domain calculus validation: yolo11m |
| [14_42_calculus_crop_dual_validation_yolo26s](../../notebooks/calculus/14_42_calculus_crop_dual_validation_yolo26s.ipynb) | 14.42 - Two-domain calculus validation: yolo26s |
| [14_43_calculus_mixed_dual_validation_yolo26s](../../notebooks/calculus/14_43_calculus_mixed_dual_validation_yolo26s.ipynb) | 14.43 - Two-domain calculus validation: yolo26s |
| [14_44_calculus_mixed_dual_validation_yolo11s](../../notebooks/calculus/14_44_calculus_mixed_dual_validation_yolo11s.ipynb) | 14.44 - Two-domain calculus validation: yolo11s |
| [14_45_calculus_balanced_yolo26s](../../notebooks/calculus/14_45_calculus_balanced_yolo26s.ipynb) | 14.45 - Two-domain calculus validation: yolo26s |
| [14_46_calculus_balanced_transfer_yolo26s](../../notebooks/calculus/14_46_calculus_balanced_transfer_yolo26s.ipynb) | 14.46 - Two-domain calculus validation: yolo26s |
| [14_47_calculus_extra_coco_yolo26s](../../notebooks/calculus/14_47_calculus_extra_coco_yolo26s.ipynb) | 14.47 - Two-domain calculus validation: yolo26s |
| [14_48_calculus_extra_transfer_yolo26s](../../notebooks/calculus/14_48_calculus_extra_transfer_yolo26s.ipynb) | 14.48 - Two-domain calculus validation: yolo26s |
