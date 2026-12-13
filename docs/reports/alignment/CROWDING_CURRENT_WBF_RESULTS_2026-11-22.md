# Crowding YOLO26s vs WBF - results (22 November 2026)

## Fixed protocol

- Kaggle kernel: `trihuynhviprovcl/ds-crowding-current-yolo26s-wbf-20261122/1`
- Validation manifest SHA-256: `44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488`
- Validation: 1357 images / 1093 boxes; source test unopened.
- Compare the frozen YOLO26s base, the screened FIPDZ train-only add-on, and their equal-weight WBF ensemble.
- One COCO evaluator. Each model call uses confidence floor 0.01, Ultralytics IoU 0.70 and max_det 300; WBF uses IoU 0.55. COCO summary uses its standard maxDets=100.
- This development validation has been reused; patient independence and clinical completeness of source-negative annotations are unverified.

## Results

| Method | mAP50 | mAP50-95 | Model inference seconds | Fusion seconds | Predictions |
|---|---:|---:|---:|---:|---:|
| YOLO26s base (seed 42) | 67.29% | 30.38% | 69.72 | 0.00 | 4828 |
| YOLO26s + screened FIPDZ add-on | 67.96% | 32.32% | 22.57 | 0.00 | 4940 |
| Equal-weight WBF ensemble | 69.48% | 31.37% | 92.29 | 0.47 | 4060 |

## Deltas versus the best single model

| Metric | WBF minus FIPDZ add-on |
|---|---:|
| mAP50 | +1.52 percentage points |
| mAP50-95 | -0.95 percentage points |

## Protocol comparability note

Version 1 used a 0.01 prediction confidence floor and WBF skip threshold. The previously reported best single-model score (69.76% / 32.76%) came from Ultralytics validation defaults, which retain predictions down to 0.001 and use Ultralytics' metric implementation. V1 instead used a 0.01 floor and `pycocotools.COCOeval` with standard `maxDets=100`; its three arms are matched internally, but neither V1 nor a lower-threshold rerun should be treated as numerically interchangeable with that historical headline. V2 is queued with a 0.001 floor so the prediction threshold matches; the evaluator difference will still be disclosed. Preserve V1 as executed; do not overwrite its result.

## Interpretation

Keep the FIPDZ add-on checkpoint as the best single model unless the measured ensemble offers a useful full-validation gain. WBF is an inference pipeline using two checkpoints, not a newly trained model; its latency and any stricter-IoU loss must be reported alongside mAP50.

This result describes the source-defined GigiKita validation only. It is not an independent patient-level or clinical estimate. Do not tune validation membership or claim the ensemble generalizes from this comparison.

## Artifacts

- Kaggle output and SHA-256 receipt: [`data/runs/crowding_current_wbf_20261122_v1`](../../../data/runs/crowding_current_wbf_20261122_v1/)
- Notebook: [`16_49_crowding_current_wbf_comparison.ipynb`](../../../notebooks/alignment/16_49_crowding_current_wbf_comparison.ipynb)
