# Spacing scale-preserving context-crop ablation

## Result

Notebook 16.70 version 1 completed on Kaggle account `hngphc73`. The matched project-only control reproduces the verified YOLO26s + CIoU-NWD reference. Adding deduplicated, target-centered context crops from the train-only GHQWDO source raises both AP metrics on both fixed project views, but reduces recall by more than the predeclared 1.5-point limit. The crop arm therefore **does not pass the promotion gate**. Keep the project-only checkpoint as the official reference; retain the crop model as a promising research candidate for another data-only study.

| Fixed evaluation view | Arm | Precision | Recall | mAP50 | mAP50-95 | Epochs |
|---|---|---:|---:|---:|---:|---:|
| Primary, 477 images | Project-only control | 66.34% | 59.53% | 60.68% | 24.29% | 59 |
| Primary, 477 images | Add context crops | 70.82% | 57.67% | 62.29% | 24.75% | 51 |
| Primary delta | Crop minus control | +4.48 pp | -1.86 pp | **+1.61 pp** | **+0.46 pp** | — |
| Sensitivity, 473 images | Project-only control | 65.85% | 59.62% | 60.33% | 24.10% | 59 |
| Sensitivity, 473 images | Add context crops | 70.65% | 57.75% | 62.11% | 24.67% | 51 |
| Sensitivity delta | Crop minus control | +4.80 pp | -1.87 pp | **+1.78 pp** | **+0.57 pp** | — |

This is the strongest of the recent train-data interventions on mAP, and the first external-data arm to improve both AP measures on both views. The method does not reach the full promotion gate because recall falls 0.36–0.37 pp beyond its limit. The gains are measured on a reused development validation, not an independent clinical test.

## What changed

| Item | Value |
|---|---|
| Control | 15,030 project train images / 8,223 spacing boxes |
| Source input | 572 train-only images / 917 boxes |
| Crop construction | One 320 x 320 target-centered crop per eligible source image, placed at native scale on a 640 x 640 black canvas; translation-only box transform |
| Partial-target crops excluded | 13 |
| Duplicate crop copies removed | 23, confirmed from reviewed pHash candidates with SIFT/aligned-pixel checks |
| Final added data | 536 unique context crops / 662 boxes |
| Crop-arm train total | 15,566 images / 8,885 boxes |
| Model and loss | YOLO26s + common tooth-anatomy initialization + 50/50 CIoU-NWD |
| Validation | Frozen project cohorts: primary 477; sensitivity 473 |
| Source validation/test | Not used; test was not opened |

No model architecture or optimizer settings changed between arms. No validation membership or label changed. This specifically tests whether removing irrelevant panels and duplicate scenes makes this external source more compatible with the project photos.

## Interpretation

The raw GHQWDO addition and the screened raw add-on both lowered AP. Context crops reverse that trend: mAP50 improves 1.61 pp and mAP50-95 improves 0.46 pp on the primary cohort, with similar sensitivity results. The experiment supports a concrete data-processing hypothesis: restricting mixed images to local tooth context helps ranking and localization on the project distribution.

The crop model is more precise but has lower recall. Do not hide this tradeoff or claim it passed the predeclared rule. Notebook 16.73 has since completed and failed its gate: dropping malposition-only negatives lowered both AP measures and recall. The next distinct study is notebook 16.74, which uses those existing malposition boxes as an auxiliary class while preserving all eligible train images. Its smoke is running; do not start full training until the smoke and quota checks pass. Do not tune the fixed validation cohort or thresholds to erase the recall decrease.

## Artifact verification

- Kaggle kernel: `hngphc73/ds-spacing-context-crop-ablation`, version 1, `COMPLETE`.
- The downloaded `comparison.json` SHA-256 is `f6e7cc7e3f3671553da776e50893e6e3302929fea8593f623148d85e77437758`.
- Both best-checkpoint hashes match the version-pinned comparison; both arm `result.json` files match the stored primary metrics.
- Core artifacts, logs, full crop manifests and reviewed duplicate evidence are collected under `data/runs/spacing_context_crop_ablation_20261123/` with a SHA-256 receipt.
- The train-only Kaggle input manifest is pinned to `e26e774ed356d22c8a7b11d9d2425d6e2ed132cd7377643dce9cc1453899f229`; the notebook verifies each source image and label hash.
