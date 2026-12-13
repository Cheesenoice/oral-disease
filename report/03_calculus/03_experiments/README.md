# 3. Training and experiment ledger

| Decision | Experimental question | Evidence used |
|---|---|---|
| Re-establish the baseline | How much does capacity matter after grouping? | At 640 px, matched 60-epoch v8n/v8s runs achieved 49.25/49.33% mAP50. Training support and optimizer also changed relative to the historical 78.03% run. |
| Improve small-region detection | Does the model need a finer feature map, higher input resolution or tiles? | P2, 960 px, sliced training and SAHI inference each probe a different cost/detail trade-off. |
| Vary model and supervision | Can loss design, alternative architectures, fusion or auxiliary labels help? | The inventory separates model fitting, ensemble inference and data preparation. |
| Match close-up capture | Does more exposure to close-ups improve localization while retaining full-image behavior? | Compare crop-only, mixed-domain, group-balanced and extra-data training against the same two evaluation views. |

In 14.47 the training pool combined 97 full photos and 156 unique crop photos with 89 replicated crop entries and 34 extra training photos. Replication reweighted existing groups. Generic COCO initialization, 640 px inputs, batch 16, seed 42, 150 maximum epochs, patience 30 and mosaic 0.5 were specified. The saved run completed 80 epochs. Notebook 14.48 tests transfer initialization.

## Notebook inventory

The numbers preserve the repository's experiment sequence. Each link opens the actual notebook. The table identifies the task from the notebook heading. Execution evidence for reported metrics is linked in stage 4.

| Notebook | Task |
|---|---|
| [13_1_calculus_source_audit](../../../notebooks/calculus/13_1_calculus_source_audit.ipynb) | 13.1 Calculus source audit |
| [14_1_calculus_baseline](../../../notebooks/calculus/14_1_calculus_baseline.ipynb) | 14.1 Visible calculus detection baseline |
| [14_2_calculus_split_audit](../../../notebooks/calculus/14_2_calculus_split_audit.ipynb) | 14.2 Calculus split audit |
| [14_3_calculus_yolo26n](../../../notebooks/calculus/14_3_calculus_yolo26n.ipynb) | 14.3 Calculus detection: YOLO26n comparison |
| [14_4_calculus_yolov8n_960](../../../notebooks/calculus/14_4_calculus_yolov8n_960.ipynb) | 14.4 Calculus detection at 960 pixels |
| [14_5_calculus_yolov8s](../../../notebooks/calculus/14_5_calculus_yolov8s.ipynb) | 14.5 Calculus detection: YOLOv8s capacity comparison |
| [14_7_calculus_yolov10s](../../../notebooks/calculus/14_7_calculus_yolov10s.ipynb) | 14.7 Calculus YOLOv10s paper-inspired comparison |
| [14_8_calculus_grouped_split](../../../notebooks/calculus/14_8_calculus_grouped_split.ipynb) | Conservative source-image grouping |
| [14_9n_calculus_grouped_yolov8n](../../../notebooks/calculus/14_9n_calculus_grouped_yolov8n.ipynb) | YOLOv8n controlled grouped baseline |
| [14_9s_calculus_grouped_yolov8s](../../../notebooks/calculus/14_9s_calculus_grouped_yolov8s.ipynb) | YOLOv8s controlled grouped baseline |
| [14_10_calculus_grouped_yolov8s_p2](../../../notebooks/calculus/14_10_calculus_grouped_yolov8s_p2.ipynb) | YOLOv8s with a P2 detection head |
| [14_11_calculus_grouped_yolov8s_960](../../../notebooks/calculus/14_11_calculus_grouped_yolov8s_960.ipynb) | YOLOv8s grouped calculus at 960 px |
| [14_12_calculus_grouped_yolo11s](../../../notebooks/calculus/14_12_calculus_grouped_yolo11s.ipynb) | YOLO11s grouped calculus comparison |
| [14_13_calculus_yolo11s_mosaic_half](../../../notebooks/calculus/14_13_calculus_yolo11s_mosaic_half.ipynb) | 14.13 half - YOLO11s mosaic augmentation comparison |
| [14_13_calculus_yolo11s_mosaic_none](../../../notebooks/calculus/14_13_calculus_yolo11s_mosaic_none.ipynb) | 14.13 none - YOLO11s mosaic augmentation comparison |
| [14_14_calculus_yolo11s_repeat](../../../notebooks/calculus/14_14_calculus_yolo11s_repeat.ipynb) | 14.14 repeat - YOLO11s calculus follow-up |
| [14_14_calculus_yolo11s_threequarter](../../../notebooks/calculus/14_14_calculus_yolo11s_threequarter.ipynb) | 14.14 threequarter - YOLO11s calculus follow-up |
| [14_15_calculus_sliced](../../../notebooks/calculus/14_15_calculus_sliced.ipynb) | Sliced training for small calculus regions |
| [14_16_calculus_yolo26s](../../../notebooks/calculus/14_16_calculus_yolo26s.ipynb) | YOLO26s calculus detector comparison |
| [14_17_calculus_sahi_inference](../../../notebooks/calculus/14_17_calculus_sahi_inference.ipynb) | SAHI sliced inference on fixed calculus validation |
| [14_18_oralhygiene_data_audit](../../../notebooks/calculus/14_18_oralhygiene_data_audit.ipynb) | Oral hygiene calculus data audit |
| [14_19_oralhygiene_data_preparation](../../../notebooks/calculus/14_19_oralhygiene_data_preparation.ipynb) | Screen and prepare additional calculus training images |
| [14_20_calculus_oralhygiene_mixed](../../../notebooks/calculus/14_20_calculus_oralhygiene_mixed.ipynb) | 14.20 mixed - Screened calculus source experiment |
| [14_20_calculus_oralhygiene_transfer](../../../notebooks/calculus/14_20_calculus_oralhygiene_transfer.ipynb) | 14.20 transfer - Screened calculus source experiment |
| [14_21_oralhygiene_benchmark_preparation](../../../notebooks/calculus/14_21_oralhygiene_benchmark_preparation.ipynb) | A grouped close-up calculus benchmark |
| [14_22_calculus_crop_yolo11s](../../../notebooks/calculus/14_22_calculus_crop_yolo11s.ipynb) | Close-up calculus source-specific detector |
| [14_23_calculus_crop_v8s_p2](../../../notebooks/calculus/14_23_calculus_crop_v8s_p2.ipynb) | Close-up calculus with a P2 small-region detector |
| [14_24_calculus_weighted_box_fusion](../../../notebooks/calculus/14_24_calculus_weighted_box_fusion.ipynb) | Weighted box fusion for calculus |
| [14_25_additional_calculus_preparation](../../../notebooks/calculus/14_25_additional_calculus_preparation.ipynb) | Prepare additional calculus-positive training images |
| [14_26_calculus_additional_mixed](../../../notebooks/calculus/14_26_calculus_additional_mixed.ipynb) | Additional calculus sources: mixed |
| [14_27_calculus_additional_continued](../../../notebooks/calculus/14_27_calculus_additional_continued.ipynb) | Additional calculus sources: continued |
| [14_28_calculus_rtdetr](../../../notebooks/calculus/14_28_calculus_rtdetr.ipynb) | Calculus detection with rtdetr |
| [14_29_calculus_yolov9c](../../../notebooks/calculus/14_29_calculus_yolov9c.ipynb) | Calculus detection with yolov9c |
| [14_30_calculus_inner_ciou](../../../notebooks/calculus/14_30_calculus_inner_ciou.ipynb) | Calculus detection with inner_ciou |
| [14_31_calculus_wise_iou_v1](../../../notebooks/calculus/14_31_calculus_wise_iou_v1.ipynb) | Calculus detection with wise_iou_v1 |
| [14_32_pknu_data_preparation](../../../notebooks/calculus/14_32_pknu_data_preparation.ipynb) | Prepare a PKNU calculus image-label development set |
| [14_33_calculus_pknu_negative](../../../notebooks/calculus/14_33_calculus_pknu_negative.ipynb) | PKNU calculus adaptation: negative |
| [14_34_calculus_pknu_weak](../../../notebooks/calculus/14_34_calculus_pknu_weak.ipynb) | PKNU calculus adaptation: weak |
| [14_35_calculus_source_yolo11s](../../../notebooks/calculus/14_35_calculus_source_yolo11s.ipynb) | Source-specific grouped calculus benchmark: yolo11s |
| [14_36_calculus_source_yolo26s](../../../notebooks/calculus/14_36_calculus_source_yolo26s.ipynb) | Source-specific grouped calculus benchmark: yolo26s |
| [14_37_calculus_focused_yolo11s](../../../notebooks/calculus/14_37_calculus_focused_yolo11s.ipynb) | Bounded source-specific calculus benchmark: yolo11s |
| [14_38_calculus_focused_yolo26s](../../../notebooks/calculus/14_38_calculus_focused_yolo26s.ipynb) | Bounded source-specific calculus benchmark: yolo26s |
| [14_39_calculus_dual_validation_yolo11s](../../../notebooks/calculus/14_39_calculus_dual_validation_yolo11s.ipynb) | Two-domain calculus validation: yolo11s |
| [14_40_calculus_dual_validation_yolo26s](../../../notebooks/calculus/14_40_calculus_dual_validation_yolo26s.ipynb) | Two-domain calculus validation: yolo26s |
| [14_41_calculus_crop_dual_validation_yolo11m](../../../notebooks/calculus/14_41_calculus_crop_dual_validation_yolo11m.ipynb) | Two-domain calculus validation: yolo11m |
| [14_42_calculus_crop_dual_validation_yolo26s](../../../notebooks/calculus/14_42_calculus_crop_dual_validation_yolo26s.ipynb) | Two-domain calculus validation: yolo26s |
| [14_43_calculus_mixed_dual_validation_yolo26s](../../../notebooks/calculus/14_43_calculus_mixed_dual_validation_yolo26s.ipynb) | Two-domain calculus validation: yolo26s |
| [14_44_calculus_mixed_dual_validation_yolo11s](../../../notebooks/calculus/14_44_calculus_mixed_dual_validation_yolo11s.ipynb) | Two-domain calculus validation: yolo11s |
| [14_45_calculus_balanced_yolo26s](../../../notebooks/calculus/14_45_calculus_balanced_yolo26s.ipynb) | Two-domain calculus validation: yolo26s |
| [14_46_calculus_balanced_transfer_yolo26s](../../../notebooks/calculus/14_46_calculus_balanced_transfer_yolo26s.ipynb) | Two-domain calculus validation: yolo26s |
| [14_47_calculus_extra_coco_yolo26s](../../../notebooks/calculus/14_47_calculus_extra_coco_yolo26s.ipynb) | Two-domain calculus validation: yolo26s |
| [14_48_calculus_extra_transfer_yolo26s](../../../notebooks/calculus/14_48_calculus_extra_transfer_yolo26s.ipynb) | Two-domain calculus validation: yolo26s |
