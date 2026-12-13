# Crowding mosaic comparison

Notebook 16.53 version 1 completed 35 epochs per arm. Both arms used YOLO26s with the same initialization, 5,516 GigiKita training images plus 267 screened FIPDZ training images, and one T4 per arm. [Kaggle run](https://www.kaggle.com/code/trihuynhviprovcl/ds-crowding-mosaic-ablation-20261122)

| Validation | Mosaic | mAP50 | mAP50–95 |
|---|---:|---:|---:|
| Full, 1,357 images | 0.5 | 68.31% | 32.04% |
| Full, 1,357 images | 0.0 | 69.07% | 31.75% |
| Quality subset, 765 images | 0.5 | 65.57% | 32.63% |
| Quality subset, 765 images | 0.0 | 67.69% | 32.18% |

Removing mosaic gained 0.76 percentage points in mAP50 and lost 0.29 points in mAP50–95 on the full validation. Keep the historical FIPDZ checkpoint at 69.76% / 32.76%. The new candidate fails the predefined repeat criteria. The historical and current experiments used different batch and GPU layouts.

The summary was recovered from the version 1 execution log. Local GigiKita and quality selection manifest hashes match that summary. Downloaded both checkpoints and training histories. Both checkpoint SHA-256 values and 35-epoch counts match the version-pinned Kaggle summary.
