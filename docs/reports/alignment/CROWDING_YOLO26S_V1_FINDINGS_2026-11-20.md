# Crowding YOLO26s v1 - 20 November 2026

## Result

| Model | Seed | Validation images | Precision | Recall | mAP50 | mAP50-95 |
|---|---:|---:|---:|---:|---:|---:|
| YOLO26s, 640 px | 42 | 1,357 | 71.04% | 65.52% | **68.75%** | **31.33%** |
| YOLO11s, prior seed-42 report | 42 | 1,357 | 65.48% | 66.15% | 67.26% | 31.24% |
| YOLO11s, matched seed-51324 reference | 51,324 | 1,357 | 64.18% | 65.07% | 66.63% | 30.70% |

The YOLO26s checkpoint hash is `296059d6710fce00674fc93813506a9c29600a8c51e6be2faf84a1c782454893`, verified against the Kaggle summary. It completed 37 epochs in 0.996 GPU-hours on T4 x2 allocation (the run used one GPU worker). Training used COCO initialization, 640 px, batch 32, AdamW, seed 42, and the fixed GigiKita train/validation split.

Against the prior seed-42 YOLO11s score, the visible gain is 1.49 percentage points mAP50 and 0.09 points mAP50-95. This is a small validation change, not evidence that the architecture is clearly better; evaluator settings can differ across the recorded runs. Notebook 16.38 completed as a CPU-only matched re-evaluation after Kaggle reported the account at 31.32/30.00 GPU-hours. Its matched results below supersede cross-run metric comparisons for model selection.

## Matched evaluation (notebook 16.38)

Both checkpoints were evaluated with the same Ultralytics version, inference settings and evaluator. Full validation is the headline; the predeclared pixel-quality subset is descriptive and is not an independent test.

| Model | Cohort | Images | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---:|---:|---:|---:|---:|
| YOLO11s, seed 42 | Full source validation | 1,357 | 65.48% | 66.15% | 67.16% | 30.86% |
| YOLO26s, seed 42 | Full source validation | 1,357 | 71.04% | 65.52% | **68.75%** | **31.33%** |
| YOLO11s, seed 42 | Quality subset | 765 | 62.03% | 66.50% | 63.01% | 29.72% |
| YOLO26s, seed 42 | Quality subset | 765 | 67.18% | 63.94% | **66.29%** | **31.18%** |

On the fixed full cohort YOLO26s gains **1.59 percentage points mAP50** and **0.47 points mAP50-95**, while recall is 0.62 points lower. This is a modest validation gain, not a demonstrated robust improvement across independent data. The quality subset scores lower for both models and must not be used to claim a better result.

The downloaded result has SHA-256 `ee4853bec285b80330a2a329585a2b3bce22878e056937cd57433e62721ef930`; the data manifest and subset-selection hashes are recorded in `summary.json`.

## Scope and limits

- The task is the source-defined `crowded` bounding box from GigiKita, not a clinically adjudicated diagnosis.
- The validation split was reused during model development. Patient independence is not verified, and source-defined unannotated cases are not confirmed healthy examples.
- The held-out source test was not opened. Neither metric estimates phone-camera or clinical performance.
- The user's 80% mAP50 aspiration is unmet. Do not select or present a smaller subset as the headline score; report the fixed full validation first and any quality-stratified result separately.

## Artifacts

- Training notebook: [`16_33_crowding_yolo26s.ipynb`](../../../notebooks/alignment/16_33_crowding_yolo26s.ipynb)
- Downloaded summary and checkpoint: `data/runs/crowding_yolo26s_v1/crowding_yolo26s_artifacts/`
- Matched evaluation notebook: [`16_38_crowding_matched_cohort_evaluation.ipynb`](../../../notebooks/alignment/16_38_crowding_matched_cohort_evaluation.ipynb)
- Matched evaluator output: `data/runs/crowding_matched_cohort_v1/summary.json`
- Checkpoint SHA-256: `296059d6710fce00674fc93813506a9c29600a8c51e6be2faf84a1c782454893`
