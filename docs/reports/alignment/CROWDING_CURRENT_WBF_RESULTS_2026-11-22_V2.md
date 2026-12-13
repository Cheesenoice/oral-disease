# Crowding YOLO26s vs WBF - results (22 November 2026)

## Fixed protocol

- Kaggle kernel: `trihuynhviprovcl/ds-crowding-current-yolo26s-wbf-20261122/2`
- Validation manifest SHA-256: `44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488`
- Validation: 1357 images / 1093 boxes; source test unopened.
- Compare the frozen YOLO26s base, the screened FIPDZ train-only add-on, and their equal-weight WBF ensemble.
- One COCO evaluator. Each model call uses confidence floor 0.001, Ultralytics IoU 0.70 and max_det 300; WBF uses IoU 0.55 and the same score floor. COCO summary uses its standard maxDets=100.
- This development validation has been reused; patient independence and clinical completeness of source-negative annotations are unverified.

## Results

| Method | mAP50 | mAP50-95 | Model inference seconds | Fusion seconds | Predictions |
|---|---:|---:|---:|---:|---:|
| YOLO26s base (seed 42) | 68.00% | 30.93% | 70.39 | 0.00 | 13226 |
| YOLO26s + screened FIPDZ add-on | 68.69% | 32.87% | 23.80 | 0.00 | 12861 |
| Equal-weight WBF ensemble | 69.73% | 31.31% | 94.18 | 1.32 | 10413 |

## Deltas versus the best single model

| Metric | WBF minus FIPDZ add-on |
|---|---:|
| mAP50 | +1.03 percentage points |
| mAP50-95 | -1.55 percentage points |

## Confidence-floor sensitivity (V1 to V2)

The only planned change between these two runs was lowering the prediction/WBF score floor from 0.01 to 0.001; checkpoints, validation manifest, image size, IoU settings, and COCO evaluator were fixed. This is a protocol sensitivity comparison, not an independent test.

| Method | mAP50 change | mAP50-95 change |
|---|---:|---:|
| YOLO26s base | +0.71 pp | +0.55 pp |
| FIPDZ add-on | +0.74 pp | +0.55 pp |
| Equal-weight WBF | +0.25 pp | -0.05 pp |

## Protocol comparability note

All three arms are directly comparable within this run. The previously reported 69.76% / 32.76% single-model headline came from Ultralytics validation; this notebook uses `pycocotools.COCOeval` with standard `maxDets=100`. Version 2 aligns the prediction score floor to 0.001, but the evaluator implementation still differs, so do not treat the values as numerically interchangeable.

## Interpretation

Keep the FIPDZ add-on checkpoint as the best single model unless the measured ensemble offers a useful full-validation gain. WBF is an inference pipeline using two checkpoints, not a newly trained model; its latency and any stricter-IoU loss must be reported alongside mAP50.

This result describes the source-defined GigiKita validation only. It is not an independent patient-level or clinical estimate. Do not tune validation membership or claim the ensemble generalizes from this comparison.

## Artifacts

- Kaggle output and SHA-256 receipt: [`data/runs/crowding_current_wbf_20261122_v2`](../../../data/runs/crowding_current_wbf_20261122_v2/)
- Notebook: [`16_49_crowding_current_wbf_comparison.ipynb`](../../../notebooks/alignment/16_49_crowding_current_wbf_comparison.ipynb)
