# Spacing: fixed image-quality cohort audit

## Decision

The predeclared image-quality subset does not provide evidence of a large metric gain. Keep the complete locked validation as the primary score. Do not tune or replace validation membership to meet a target.

## Protocol

- Task: one-class YOLO detection, `gap_or_spacing`.
- Primary cohort: all 477 images and 215 boxes in the locked development validation.
- Secondary cohort: apply the already documented crowding image-only thresholds before evaluating this checkpoint: minimum image side >= 320 px; mean grayscale in [40, 215]; Laplacian variance >= 100.
- Model: recovered YOLO26s `spacing_clean_train_26s/weights/best.pt`, 640 px evaluation, CPU reproduction. Checkpoint SHA-256: `8bfa07e7b2388bcf0afc62305f7d953dcf76278b800fea35393395a141d15295`.
- Validation manifest SHA-256: `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`. Selection manifest SHA-256: `a65e6a9ca20c0907d9afe0d5f0741b354476c1bff7bdcd488bca47245f8844ff`.
- Prediction scores did not affect subset membership. Source test was not opened.

## Results

| Cohort | Images | Positive images | Boxes | Precision | Recall | mAP50 | mAP50-95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full locked validation (primary) | 477 | 150 | 215 | 55.76% | 55.81% | **52.64%** | **22.40%** |
| Image-quality subset (secondary) | 467 | 145 | 206 | 56.95% | 56.31% | 54.25% | 22.90% |

The secondary mAP50 difference is +1.61 percentage points; mAP50-95 difference is +0.50 points. Since the filter retains 467/477 images, it barely changes the cohort.

![Fixed-cohort metric comparison](spacing_quality_cohort_metric_comparison.png)

## Interpretation and limits

This is a secondary diagnostic on reused development data, not a new independent validation or test. Patient independence is unverified; source-negative labels have not been clinically adjudicated. Brightness and Laplacian variance are crude technical proxies and do not ensure easy, representative, or clinically usable photos. Report the full-cohort result as the headline. The secondary value may be shown only with its cohort definition and this caveat.

The 70-80% target is not reached. The next defensible improvement is a major training-data/method change supported by an auditable source, not further selection of validation images. Notebook: `notebooks/alignment/16_45_spacing_dual_validation_quality_audit.ipynb`; raw manifest and summary remain under ignored `.venv/work/kaggle/spacing_quality_audit/`.
