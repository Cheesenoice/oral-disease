# Spacing Raw GHQWDO Train Add-on Ablation

## Result

Notebook 16.67 version 2 completed on Kaggle account `hngphc73`. The control reproduced the previously verified YOLO26s + CIoU-NWD reference exactly. Adding the 119-image GHQWDO train-only source without the context-crop transform reduced both AP metrics on both fixed project views.

| Fixed evaluation view | Arm | Precision | Recall | mAP50 | mAP50-95 | Epochs |
|---|---|---:|---:|---:|---:|---:|
| Primary, 477 images | Project-only control | 66.34% | 59.53% | 60.68% | 24.29% | 59 |
| Primary, 477 images | Add 119 GHQWDO train images ×4 | 63.70% | 55.35% | 57.29% | 23.46% | 44 |
| Primary delta | Add-on minus control | -2.64 pp | -4.19 pp | **-3.39 pp** | **-0.83 pp** | — |
| Sensitivity, 473 images | Project-only control | 65.85% | 59.62% | 60.33% | 24.10% | 59 |
| Sensitivity, 473 images | Add 119 GHQWDO train images ×4 | 63.75% | 55.40% | 56.99% | 23.35% | 44 |
| Sensitivity delta | Add-on minus control | -2.11 pp | -4.23 pp | **-3.34 pp** | **-0.76 pp** | — |

The run therefore fails the predeclared promotion gate. Keep the project-only NWD model as the current reference; do not promote the raw source add-on.

## Controlled setup

| Item | Value |
|---|---|
| Detector | YOLO26s |
| Initialization | Shared tooth-anatomy transfer; SHA-256 `f8b3aee19a6f60d0daa177753f686d7e3f97fc5e8bee32c28ae766461f43ae6f` |
| Box regression | 50/50 CIoU-NWD; project-train-derived `C=17.7878` pixels |
| Common protocol | Seed 42, 640 px, batch 16, AdamW, same augmentations and early stopping |
| Control data | 15,030 project train images, 8,223 boxes |
| Add-on | 119 unique external train images / 216 boxes repeated four times |
| Primary / sensitivity views | Frozen project validation: 477 / 473 images |
| External validation/test | Not used for AP; source test was not opened |
| Locked project manifest SHA-256 | `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b` |

This is a controlled project-specific experiment. The validation has been reused during development and patient independence is unverified; it is not an independent clinical test.

## Interpretation and next step

The raw external examples do not improve the project result. This is consistent with the source audit: the source contains mixed panels and a different box-scale/domain profile. The result motivates the already staged 16.70 experiment, which applies deduplicated target-centered context crops to the same source while preserving pixel scale and comparing against the same project-only control. That notebook was pushed as `hngphc73/ds-spacing-context-crop-ablation` v1 when the completed 16.67 session released a Kaggle slot; it was `RUNNING` at the initial status check. The screened-source sibling 16.72 remains running and must still be collected.

The positive/negative result comparison is useful even if 16.70 also misses its gate: external data should not be added merely for volume. Promote only a predeclared data intervention that improves both fixed evaluation views.

## Artifact verification

- Kaggle kernel: `hngphc73/ds-spacing-train-add-on-ablation`, version 2, `COMPLETE`.
- Downloaded `comparison.json` SHA-256: `12ad330e8158296f9547660fdbde88b15409572343dc96844594ac5d0c180c53`.
- Both downloaded best checkpoints exactly match their SHA-256 values in `comparison.json`.
- The final validation metrics are also in each arm's `result.json`; histories, worker logs, and checkpoints are collected under `data/runs/spacing_train_addon_ablation_20261123/`.
- The output collector returned a Windows console encoding error while printing a Unicode completion glyph. The run itself is `COMPLETE`; the comparison, both best checkpoints, result files, histories and worker logs were downloaded and hash-checked.
