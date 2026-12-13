# Crowding native inference vs TTA - 22 November 2026

## Fixed comparison

| Item | Value |
|---|---|
| Kaggle kernel | `trihuynhviprovcl/ds-crowding-tta-fixed-20261122` |
| Label | `crowded` |
| Validation manifest SHA-256 | `44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488` |
| Checkpoint SHA-256 | `dadb715fa337c87093814733c5dd324e75306aeb52428c9536eec24460552753` |
| Primary validation | 1357 images / 571 positive / 1093 boxes |
| Test split | Not opened |
| Patient independence | Not verified |
| Source-negative completeness | Not clinically verified |
| Evaluator | `pycocotools.COCOeval`, bbox, IoU 0.50:0.05:0.95, maxDets=100 |

Both arms used the same checkpoint, image list, image size, confidence and NMS thresholds, and evaluator. TTA is inference-time multi-scale/flip augmentation; it does not change training or annotations.

## Results

| Arm | mAP50 | mAP50-95 | AP75 | Total inference seconds | Predictions |
|---|---:|---:|---:|---:|---:|
| Native single pass | 68.69% | 32.87% | 27.10% | 63.59 | 12,861 |
| Multi-scale/flip TTA | 65.28% | 30.87% | 25.08% | 55.14 | 25,268 |
| TTA minus native | -3.41 pp | -2.00 pp | -2.02 pp | ratio 0.867x | - |

The single-run timing order was native first, TTA second. TTA appears faster despite producing more predictions; treat this timing as order/cache-sensitive and do not claim a speedup. Because TTA loses on both AP metrics, no repeat latency study is required for promotion.

## Decision and limits

TTA is **not promoted** because it lowers both primary AP measures on the complete locked validation. Keep the single-pass checkpoint as the current model for this label. This is a development-validation comparison, not a patient-independent test or clinical diagnostic result. Validation negatives are source annotations and were not independently adjudicated.

## Reproducibility

The summary and both per-image prediction sets were copied to `data/runs/crowding_tta_20261122_v1/`. Their sizes and SHA-256 values are in `download_receipt.json`. The local collector verified the frozen manifest/checkpoint hashes, cohort counts, held-out-test status, and prediction counts before writing this report.
