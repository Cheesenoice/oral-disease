# Spacing auxiliary-class detection ablation

## Decision

Run one matched comparison of the current one-class spacing detector against a shared two-class detector trained on the same images and existing `malposition_present` boxes. This is the next substantive train-data/objective change after external additions, context crops, and negative filtering produced mixed or negative tradeoffs.

**Hypothesis:** the 2,607 train images containing malposition annotations (4,159 boxes after removing four known overlap rows) provide related tooth-alignment supervision. Training both classes may improve the shared features for `gap_or_spacing`, while retaining the spacing-negative images as explicit auxiliary examples. The 16.73 filtering result motivates testing this representation signal; it does not establish causality.

## Frozen data contract

| Split/view | Images | Spacing boxes | Auxiliary boxes | Role |
|---|---:|---:|---:|---|
| Train, overlap-excluded | 15,030 | 8,223 | 4,159 | Training only |
| Primary validation | 477 | 215 | 149 | Main spacing endpoint; labels exposed to development comparisons previously |
| Sensitivity validation | 473 | 213 | 147 | Predeclared sensitivity view |
| Source test | unopened | - | - | Keep locked |

Frozen manifest SHA-256: `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`. Four known train-overlap IDs remain excluded; no new rows are removed. Both validation views retain exactly the existing membership and spacing annotations. Candidate training uses class 0 = `gap_or_spacing`, class 1 = `malposition_present`; control training uses only spacing. For both models, early stopping and reported primary metrics use validation labels containing spacing class only. A separate two-class validation result is descriptive and cannot trigger promotion.

## Matched method

| Control | Candidate |
|---|---|
| YOLO26s, one spacing class | Same YOLO26s backbone/neck and shared initialization, two-class head |
| 15,030 project train images; spacing boxes only | The identical images; spacing plus existing malposition boxes |
| CIoU-NWD, train-derived spacing scale | Same CIoU-NWD calculation and scale, spacing class only in NWD normalizer |
| Seed 42, 640 px, batch 16, AdamW, mosaic .5, close mosaic 10, patience 10 | Same |

The common tooth-anatomy initialization is pinned to the already verified IOP segmentation checkpoint. Shape-compatible backbone/neck tensors are transferred; no task head is copied. A 600-image, three-epoch two-GPU smoke checks label mapping, the changed head, loss, evaluation class indexing and artifact saving. Smoke metrics are excluded. Full training is permitted only after the smoke passes and a fresh quota check shows enough capacity for both concurrent workers plus validation and a safety margin.

**Runtime budget from the latest matched run:** 16.73 training histories record 15,068 s (4.19 h) for the slower control worker and 12,079 s (3.36 h) for the filtered worker. The full 16.74 pair therefore needs roughly 8.4 GPU-hours for two concurrently allocated T4s, plus startup, validation, and margin. Plan on at least 10 GPU-hours available; the currently observed 1.16 GPU-hours is smoke-only and cannot support full training.

## Endpoints and predeclared decision

Main endpoint: class-0 spacing `mAP50` and `mAP50-95` on the fixed 477-image primary cohort. Also report spacing precision/recall, the 473-image sensitivity view, epochs, initialization/checkpoint hashes, and the auxiliary-class metric separately.

Promote the two-class checkpoint only if all are true:

1. Primary spacing mAP50 improves by at least 1 percentage point.
2. Primary and sensitivity spacing mAP50-95 do not decrease.
3. Primary spacing recall does not fall by more than 1.5 percentage points.

This is a screening rule, not a significance or clinical-usability threshold. The validation cohort is reused and patient independence is unverified; no generalization or clinical claim follows from passing it. If the rule fails, retain the one-class YOLO26s + CIoU-NWD model. Do not relabel based on model predictions or choose a new validation subset.

## Research basis and limits

Lee et al., CVPR 2019, show that existing bounding-box annotations can be recycled to form auxiliary supervision for object detection. This project uses a simpler, supervised two-class shared detector as an adaptation, not as a paper reproduction: [CVF paper](https://openaccess.thecvf.com/content_CVPR_2019/papers/Lee_Multi-Task_Self-Supervised_Object_Detection_via_Recycling_of_Bounding_Box_Annotations_CVPR_2019_paper.pdf).

The auxiliary label is only useful if its annotation semantics and boxes are consistent enough to provide a related task. The current data audit verifies class IDs, counts, coordinates, and hashes, not clinical correctness. Any score change is a one-seed exploratory comparison on an extensively reused development cohort.

## Execution

1. Completed: pushed `hngphc73/ds-spacing-auxiliary-detection` v1 in smoke mode (T4 x2, one arm per GPU, 600 deterministic train rows, 3 epochs). The notebook passed local compile and ASCII checks before submission.
2. Check terminal state and class-0 evaluator output on the 20-minute status cadence; smoke scores are not research results.
3. At submission, `hngphc73` had 1.19 GPU hours remaining; at the subsequent live check it had 1.16 GPU hours while the smoke was starting. Do not start full training until a fresh quota check shows at least 10 GPU-hours for the paired full run and validation.
4. Once quota is sufficient, change only `RUN_MODE` to `full`, regenerate/stage the notebook, and submit. Pin the new Kaggle version, compare both fixed views, verify checkpoint hashes, and update `docs/STATUS.md` and a result report.
