# Spacing native inference vs TTA - 22 November 2026

## Fixed comparison

| Item | Value |
|---|---|
| Kaggle kernel | `trihuynhviprovcl/ds-spacing-tta-fixed-20261122` |
| Label | `gap_or_spacing` |
| Validation manifest SHA-256 | `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b` |
| Checkpoint SHA-256 | `339f1ddcd097f5da1b71d6e785f17f420d7ec049884fdbdadc799a9a30c4d298` |
| Primary validation | 477 images / 150 positive / 215 boxes |
| Test split | Not opened |
| Patient independence | Not verified |
| Source-negative completeness | Not clinically verified |
| Evaluator | `pycocotools.COCOeval`, bbox, IoU 0.50:0.05:0.95, maxDets=100 |

Both arms used the same checkpoint, image list, image size, confidence and NMS thresholds, and evaluator. TTA is inference-time multi-scale/flip augmentation; it does not change training or annotations.

## Results

| Arm | mAP50 | mAP50-95 | AP75 | Total inference seconds | Predictions |
|---|---:|---:|---:|---:|---:|
| Native single pass | 59.38% | 23.90% | 15.68% | 23.98 | 2,765 |
| Multi-scale/flip TTA | 58.68% | 23.48% | 14.55% | 18.42 | 4,510 |
| TTA minus native | -0.69 pp | -0.42 pp | -1.12 pp | ratio 0.768x | - |

The single-run timing order was native first, TTA second. TTA appears faster despite producing more predictions; treat this timing as order/cache-sensitive and do not claim a speedup. Because TTA loses on both AP metrics, no repeat latency study is required for promotion.

## Decision and limits

TTA is **not promoted** because it lowers both primary AP measures on the complete locked validation. Keep the single-pass checkpoint as the current model for this label. This is a development-validation comparison, not a patient-independent test or clinical diagnostic result. Validation negatives are source annotations and were not independently adjudicated.

## Reproducibility

The summary and both per-image prediction sets were copied to `data/runs/spacing_tta_20261122_v1/`. Their sizes and SHA-256 values are in `download_receipt.json`. The local collector verified the frozen manifest/checkpoint hashes, cohort counts, held-out-test status, and prediction counts before writing this report.
