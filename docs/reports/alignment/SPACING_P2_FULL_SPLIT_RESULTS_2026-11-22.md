# Spacing YOLOv8s standard vs P2 - full split results (22 November 2026)

## Protocol and data provenance

- Kaggle kernel: `trihuynhviprovcl/ds-spacing-yolov8s-p2-full-split` (completed latest version).
- Locked manifest SHA-256: `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`; source test was not opened.
- Source manifest: 15,034 train / 477 validation images. Four known train counterparts (2 target boxes) were removed before training, leaving 15,030 train images / 8,223 target boxes; primary validation remains 477 images / 215 target boxes.
- Secondary sensitivity cohort: 473 validation images, excluding four known validation counterpart images; it is a subset of the same development validation, not an independent test.
- No patient IDs are available. Patient independence and clinical correctness/completeness of source-negative labels are unverified. Validation has been reused during model development.

## Matched architecture comparison

Both arms used the same YOLOv8s pretrained initialization, seed 42, image size 960, batch 8 per T4 GPU, AdamW, augmentation and training recipe. The P2 arm adds a stride-4 detection head (strides 4/8/16/32); the standard arm uses the default YOLOv8 detection heads. The standard arm stopped at epoch 41 through `patience=15` early stopping (best training epoch 26); the P2 arm reached the 8-hour epoch-boundary guard at epoch 42. Both ended below the 50-epoch cap. Parallel training time in the saved summary is 8.182 hours. Both best checkpoints were re-evaluated with the same Ultralytics 8.4.183 evaluator/settings on both cohorts.

| Cohort | Model | Images | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---:|---:|---:|---:|---:|
| Primary fixed validation | YOLOv8s standard | 477 | 66.54% | 51.63% | 53.48% | 20.95% |
| Primary fixed validation | YOLOv8s-P2 | 477 | 59.02% | 54.26% | 49.15% | 20.10% |
| Known-pair sensitivity subset | YOLOv8s standard | 473 | 65.81% | 51.17% | 53.03% | 21.05% |
| Known-pair sensitivity subset | YOLOv8s-P2 | 473 | 58.53% | 53.99% | 48.72% | 19.95% |

## Effect of the P2 head on primary validation

| Metric | P2 minus standard |
|---|---:|
| Precision | -7.52 pp |
| Recall | +2.63 pp |
| mAP50 | -4.33 pp |
| mAP50-95 | -0.85 pp |

On the sensitivity subset, P2 minus standard is -4.31 pp mAP50 and -1.10 pp mAP50-95, the same direction as the primary cohort.

## Decision and limits

Do not promote the P2 head: on the unchanged 477-image primary cohort it is lower by 4.33 pp mAP50 and 0.85 pp mAP50-95. It raises recall by 2.63 pp but loses 7.52 pp precision. The result is a negative architecture ablation, not evidence that all P2 designs fail.

The current project reference remains YOLO11s@640 at 55.10% mAP50 / 22.62% mAP50-95 on the same full validation (see `SPACING_PAPER_RECIPE_RESULTS_2026-11-22.md`). The standard YOLOv8s@960 arm scored 53.48% / 20.95%, and P2 scored 49.15% / 20.10%; the higher-resolution P2 architecture did not beat the existing reference. These are research-set metrics, not clinical or patient-independent performance.

## Artifacts

- Collected checkpoints, training curves/logs, summary and SHA receipt: [`data/runs/spacing_p2_full_split_20261122_v1`](../../../data/runs/spacing_p2_full_split_20261122_v1/)
- Notebook: [`16_47_spacing_yolov8_p2_full_split.ipynb`](../../../notebooks/alignment/16_47_spacing_yolov8_p2_full_split.ipynb)
