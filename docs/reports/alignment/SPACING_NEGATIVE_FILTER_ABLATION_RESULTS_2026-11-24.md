# Spacing train-only negative-filter ablation

## Result

Notebook 16.73 version 1 completed on Kaggle account `hngphc73`. The data filter raises precision but lowers recall and both AP metrics on both fixed project views. It fails the predeclared promotion gate; retain the project-only model as the reference.

| Evaluation view | Arm | Precision | Recall | mAP50 | mAP50-95 | Epochs |
|---|---|---:|---:|---:|---:|---:|
| Primary, 477 images | Project-only control | 66.34% | 59.53% | 60.68% | 24.29% | 59 |
| Primary, 477 images | Exclude malposition-only images | 69.30% | 56.69% | 60.04% | 23.95% | 52 |
| Primary delta | Filter minus control | +2.96 pp | -2.84 pp | -0.64 pp | -0.34 pp | - |
| Sensitivity, 473 images | Project-only control | 65.85% | 59.62% | 60.33% | 24.10% | 59 |
| Sensitivity, 473 images | Exclude malposition-only images | 68.94% | 56.28% | 59.55% | 24.05% | 52 |
| Sensitivity delta | Filter minus control | +3.09 pp | -3.34 pp | -0.78 pp | -0.05 pp | - |

The result does not support dropping these negatives. The direction is consistent with them providing useful background supervision, although this one-seed comparison does not establish why. It also does not prove that all spacing-empty labels are complete.

## Controlled setup

Both arms used YOLO26s, the same tooth-anatomy initialization (`7d3b16ca...bc2a5e`), CIoU-NWD loss, seed 42, image size 640, training schedule and fixed project evaluation manifests. The filtered arm removed only training rows with zero spacing boxes and one or more malposition boxes: 2,265 images. All 8,223 target boxes and every spacing-positive training image were retained. The primary cohort remained 477 images; the sensitivity cohort remained 473. Validation membership and labels did not change. Patient independence is unverified; source test data were not opened.

## Reproduction and artifacts

- Notebook: `notebooks/alignment/16_73_spacing_negative_filter_ablation.ipynb`.
- Kaggle: `hngphc73/ds-spacing-negative-filter-ablation`, version 1, `COMPLETE`.
- Frozen project manifest SHA-256: `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`.
- Comparison JSON and both checkpoints, histories, args and result JSONs are stored in `data/runs/spacing_negative_filter_ablation_20261123/`.
- Control checkpoint SHA-256: `247bd781429c779e4a6aa8f037261c5d249b4fd5fc87c02a72f63398476e1a6b`.
- Filtered checkpoint SHA-256: `0c9cba25ace7f9efccb722caf18b4a87858e9aa366c8cffb7e1b8a07bba8b37b`.
- Comparison JSON SHA-256: `6a0b8400f4493f8f51321dec08c89c45e7bea8b0e059c276df721682b6a6d50a`.

This remains exploratory development validation, not an independent clinical test.
