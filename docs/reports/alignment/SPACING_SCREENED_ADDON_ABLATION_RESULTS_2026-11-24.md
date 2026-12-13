# Spacing screened GHQWDO train add-on ablation

## Result

Notebook 16.72 version 1 completed on Kaggle account `hngphc73`. The project-only control reproduces the current YOLO26s + CIoU-NWD reference exactly. Adding the 93-image screened train-only subset increases precision, but lowers recall and both AP metrics on both fixed project views. The screened add-on fails the predeclared promotion gate.

| Fixed evaluation view | Arm | Precision | Recall | mAP50 | mAP50-95 | Epochs |
|---|---|---:|---:|---:|---:|---:|
| Primary, 477 images | Project-only control | 66.34% | 59.53% | 60.68% | 24.29% | 59 |
| Primary, 477 images | Add screened 93 images ×4 | 69.58% | 53.49% | 58.13% | 24.03% | 45 |
| Primary delta | Add-on minus control | +3.24 pp | -6.04 pp | **-2.55 pp** | **-0.26 pp** | — |
| Sensitivity, 473 images | Project-only control | 65.85% | 59.62% | 60.33% | 24.10% | 59 |
| Sensitivity, 473 images | Add screened 93 images ×4 | 69.86% | 52.58% | 57.70% | 23.94% | 45 |
| Sensitivity delta | Add-on minus control | +4.01 pp | -7.04 pp | **-2.63 pp** | **-0.16 pp** | — |

The add-on trades recall for precision and does not improve AP. Keep the project-only NWD model as the reference; do not promote this source subset.

## Controlled setup

YOLO26s, shared tooth-anatomy initialization, CIoU-NWD, seed 42, 640 px, batch 16, AdamW, augmentations, schedule, and evaluators were matched. The data arm adds 93 unique external train images / 165 boxes repeated four times. Its source-manifest SHA-256 is `672caf0182dd9b2479dcc3f1ef0ec7cc956bff0e02f68cd0a8780612020bc0bc`. The locked project-manifest SHA-256 is `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`. External validation/test were not used for AP; source test was not opened.

## Interpretation

Screening obvious out-of-scope images did not fix the source shift. The stronger precision with much lower recall suggests the extra examples make the model more conservative; this is not an overall gain. Together with raw add-on 16.67, it supports requiring an effective data transformation or better target-compatible annotations before accepting external examples.

Notebook 16.70 has since completed and is reported separately in `SPACING_CONTEXT_CROP_ABLATION_RESULTS_2026-11-24.md`. Notebook 16.73 also completed; filtering 2,265 malposition-only training images reduced AP and recall, so it was not promoted. The next distinct experiment is 16.74 auxiliary-class training, with the same full training membership and unchanged spacing validation views.

## Artifact verification

- Kaggle kernel: `hngphc73/ds-spacing-screened-add-on-ablation`, version 1, `COMPLETE`.
- Downloaded comparison SHA-256: `40ca6be70673ecc926161b578bd8d3bf486789ba60379fe12e1172f72f0baef4`.
- Both best checkpoint hashes match the version-pinned comparison JSON; each result JSON matches its arm metrics.
- Core artifacts (best weights, histories, worker logs, comparison and result JSONs) are saved under `data/runs/spacing_screened_addon_ablation_20261123/` with SHA-256 receipt.
