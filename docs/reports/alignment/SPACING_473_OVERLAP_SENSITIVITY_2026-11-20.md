# Spacing overlap sensitivity - CPU evaluation v2

## Setup

Kaggle notebook 16.39 v2 completed on CPU with Ultralytics 8.4.183. It evaluates the same SHA256-verified YOLO11s baseline and YOLO26s specialist on two fixed views of the source validation: all 477 images and a 473-image sensitivity cohort excluding the four manually adjudicated validation counterparts of known train duplicates. Source test was not used. The 473 cohort is clean with respect to those four adjudicated pairs, but other undetected overlap and patient/session dependence remain unknown. Both are reused development validation, not an independent test.

Manifest SHA256: `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`. Baseline checkpoint SHA256: `d238b1fa2496648c08e4aae42dce655df7087d55d1c4795fd3f51aaa130720a1`; specialist checkpoint SHA256: `339f1ddcd097f5da1b71d6e785f17f420d7ec049884fdbdadc799a9a30c4d298`.

## Results

| Cohort | Model | Images | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---:|---:|---:|---:|---:|
| All source validation | YOLO11s baseline | 477 | 65.48% | 53.49% | 55.10% | 22.62% |
| All source validation | YOLO26s specialist | 477 | 69.17% | 54.26% | 59.96% | 24.03% |
| Known-pair-excluded sensitivity | YOLO11s baseline | 473 | 65.25% | 53.52% | 54.70% | 22.50% |
| Known-pair-excluded sensitivity | YOLO26s specialist | 473 | 68.98% | 54.30% | 59.72% | 23.89% |

On the 473-image sensitivity cohort, YOLO26s is +5.02 percentage points mAP50 and +1.38 points mAP50-95 over YOLO11s under the same CPU evaluator. Removing the four known validation copies changes mAP50 by -0.40 points for YOLO11s and -0.24 points for YOLO26s. The known pairs therefore have only a small effect on these aggregate metrics in this sensitivity check; this does not rule out other overlap or repeated-validation selection bias.

## Comparison caveat

The prior GPU matched result for YOLO26s on all 477 images was 59.02% mAP50 / 24.02% mAP50-95. This CPU rerun gives 59.96% / 24.03%, while YOLO11s remains essentially unchanged at 55.10% / 22.62%. Because the YOLO26s mAP50 differs by 0.95 points across device/evaluator runs, do not combine CPU and GPU metrics as if identical. Use future same-device matched comparisons; notebook 16.40 is configured to compare the clean-trained candidate and baseline on one GPU.

## Evidence and limitations

Downloaded summary: `data/runs/spacing_clean_validation_eval_v2/summary_clean_evaluation.json`; SHA256 `EBD28271A37EC458867AC832EA9D4DF04F2E3F8C9C82379500ADC4E63249078B`. The evaluation used checkpoint hashes verified in notebook logs. No independent patient IDs are available, labels are source-defined, and neither validation cohort estimates clinical phone-photo performance.
