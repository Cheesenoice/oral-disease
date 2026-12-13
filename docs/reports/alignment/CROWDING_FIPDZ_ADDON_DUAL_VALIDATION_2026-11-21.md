# Crowding Add-on: Final Dual-Validation Report

## Decision

The screened FIPDZ add-on is a modest improvement over the locked YOLO26s reference on the full, fixed GigiKita development validation. It does not reach the aspirational 70% mAP50 threshold, so it should be reported as an incremental result, not a high-performing clinical detector.

## Experiment

| Item | Value |
|---|---|
| Detector | YOLO26s, COCO initialization |
| Input size / seed | 640 px / 42 |
| Training | 35 epochs; Kaggle T4 x2 |
| Base training set | 5,516 images |
| Screened add-on | 267 train images, 451 crowding boxes |
| Primary validation | Locked 1,357-image GigiKita development validation |
| Secondary validation | Frozen 765-image image-quality subset (305 positive, 460 source-negative) |
| Test split | Not opened or used |

The add-on's source manifest SHA-256 is `31612fb7b14d44bfb5c423b103a10c0e9ab304bf810c09eeecb6f9e2923c3782`. The base manifest SHA-256 is `44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488`. The verified checkpoint SHA-256 is `dadb715fa337c87093814733c5dd324e75306aeb52428c9536eec24460552753`.

## Results

| Evaluation cohort | Images | Precision | Recall | mAP50 | mAP50-95 |
|---|---:|---:|---:|---:|---:|
| Locked full validation (primary, Kaggle) | 1,357 | 68.46% | 65.87% | **69.76%** | **32.76%** |
| Same full validation (local CPU reproduction) | 1,357 | 68.46% | 65.87% | 69.76% | 32.76% |
| Frozen image-quality subset (secondary) | 765 | 65.81% | 67.96% | 68.45% | 33.82% |
| Locked YOLO26s reference | 1,357 | 71.04% | 65.52% | 68.75% | 31.33% |
| Add-on delta vs reference | - | -2.58 pp | +0.35 pp | **+1.01 pp** | **+1.43 pp** |

The local CPU reproduction matches the Kaggle primary values to numerical precision, which verifies the downloaded checkpoint, labels, manifest, and evaluator are aligned. The secondary subset does not inflate mAP50 and remains a diagnostic only.

## Data and evaluation controls

- The base manifest and quality-selection manifest were checked against their recorded SHA-256 hashes.
- Source image hashes and crowding box counts were verified while materializing exactly the fixed validation image paths from the source archive.
- The frozen quality subset was selected using image-only criteria before scoring. Membership was not selected by model confidence or errors.
- No source test images were extracted or evaluated.
- Collected Kaggle run artifacts and per-file SHA-256 receipt: `data/runs/crowding_fipdz_addon_yolo26s_20261121/`.
- Notebook: [`16_44_crowding_dual_validation_final.ipynb`](../../../notebooks/alignment/16_44_crowding_dual_validation_final.ipynb)
- Machine-readable result: [`crowding_fipdz_addon_dual_validation_2026-11-21.json`](crowding_fipdz_addon_dual_validation_2026-11-21.json)

## Limitations

The validation is reused development data, not an independent test cohort. Patient independence is not verified because reliable patient IDs are unavailable. Source-negative labels have not been clinically verified. The metric therefore describes performance on this dataset and label policy; it is not a clinical accuracy claim. mAP50 is still below 70%, and mAP50-95 remains low at about 33%, indicating localization quality degrades under stricter IoU thresholds.

## Next action

Keep these splits fixed. Finish and collect the already-running 16.43 spacing paper-recipe experiment before deciding on a major next block. Do not tune validation membership to cross a target threshold. If crowding needs another attempt, the next defensible change should be a new, audited training source or annotation-policy improvement, while the same primary validation remains locked.
