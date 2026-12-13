# Spacing visible specialist - YOLO26s v1

## Experiment

Notebook 16.37 trains a one-class YOLO26s detector for the source label `gap_or_spacing`, using the frozen visible-alignment manifest and source train/validation split. It completed 43 epochs. Source test was not used.

| Split | Images | Positive images | Boxes |
|---|---:|---:|---:|
| Train | 15,034 | 4,783 | 8,225 |
| Validation | 477 | 150 | 215 |

## Matched source-validation results

The baseline YOLO11s and YOLO26s specialist were evaluated with the same evaluator, device, source manifest, image size and validation set.

| Model | Precision | Recall | mAP50 | mAP50-95 |
|---|---:|---:|---:|---:|
| YOLO11s baseline | 65.48% | 53.49% | 55.10% | 22.62% |
| YOLO26s specialist | 70.77% | 53.67% | 59.02% | 24.02% |
| Difference | +5.29 pp | +0.18 pp | +3.92 pp | +1.40 pp |

The candidate improves precision and both aggregate AP metrics; recall is nearly unchanged. This is a useful but moderate method/model gain, not an 80% result. Checkpoint SHA-256: `339f1ddcd097f5da1b71d6e785f17f420d7ec049884fdbdadc799a9a30c4d298`; it matches the run summary.

## Limits and next evaluation

Four visually confirmed near-duplicate frames cross the source train/validation split. Therefore the 477-image result is a reused, leakage-affected development score, not an independent estimate. A 473-image sensitivity cohort excludes the four validation copies, but the specialist still trained on their four train counterparts; it is also not leakage-free. Patient independence is unverified, and source negative labels are not clinically verified. Do not describe these metrics as clinical accuracy or phone-camera performance.

Notebook 16.39 now explicitly reports this limitation and evaluates both checkpoints on the two fixed cohorts. It was submitted CPU-only as `trihuynhviprovcl/ds-spacing-clean-validation-eval` v1; status was RUNNING at submission check. Once quota refreshes, notebook 16.40 retrains the same YOLO26s recipe after removing the four confirmed train-side copies, followed by the same matched evaluation.
