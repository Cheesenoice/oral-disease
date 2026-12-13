# Cleanlab ObjectLab train-only review - 23 November 2026

## Purpose and scope

This run evaluates whether an out-of-sample detector can provide a useful **train-only annotation-review ranking** for the 119-image external teeth-gap add-on. It is not a validation experiment and does not estimate detection performance or clinical label accuracy.

## Frozen inputs and safeguards

| Item | Evidence |
|---|---|
| External data | 119 train images from 57 visual groups; source manifest SHA-256 `9c413bc2f2e811c22fb3e31f46f7ce584840fca75c5d6b99372ce17f1cb94036` |
| Detector | Project-only YOLO26s checkpoint; SHA-256 `339f1ddcd097f5da1b71d6e785f17f420d7ec049884fdbdadc799a9a30c4d298`; external images were out-of-sample |
| Predictions | Confidence floor 0.001; ObjectLab/Cleanlab ranking |
| Protected data | External source validation and test were not opened |
| Changes | No labels were edited and no images were automatically excluded |

## Results

| Measure | Result |
|---|---:|
| Images scored/ranked | 119 / 119 |
| Default ObjectLab issue flags | 0 |
| Label-quality score: min / median / mean / max | 0.6665 / 1.0000 / 0.9526 / 1.0000 |
| Existing visual triage: retain / review / exclude candidates | 9 / 84 / 26 |
| Spearman: ObjectLab score vs earlier detector-disagreement score | 0.016 (p=0.861) |
| Overlap between lowest-quality and highest-disagreement image queues | 2/10, 3/20, 4/24 for queue sizes 10, 20 and 24 |

## Interpretation

Cleanlab’s default rule flagged no image, while its label-quality scores span 0.6665 to 1.0 and are concentrated at 1.0 (median 1.0). Its ranking has essentially no association with the earlier detector-disagreement ranking in this sample (Spearman rho 0.016, p=0.861), and the top-ranked queues overlap only modestly. These are different signals and should not be treated as interchangeable. A high score is not proof of a correct annotation; the detector and the source differ in image domain and box conventions.

The earlier visual triage remains the more actionable evidence: 26 images are exclusion candidates, 84 need image/box review, and 9 are retain candidates. Those labels are provisional, AI-assisted review decisions—not clinical adjudication. Empty annotations must not be treated as verified negatives.

## Decision

Do not use automatic Cleanlab flags or scores to filter the dataset. Keep the current submitted add-on run unchanged so it answers the predeclared broad data-addition question. If a later clean-data arm is justified, apply the written train-only rubric to source images and boxes, retain exclusion reasons, and compare it on the same locked project validation. Do not alter the validation cohort to improve the metric.

## Artifacts

- [Ranked train-only review CSV](base_detector_train_review/cleanlab_objectlab_train_review.csv)
- [Machine-readable run summary](base_detector_train_review/cleanlab_objectlab_summary.json)
- [Earlier detector disagreement queue](base_detector_train_review/disagreement_queue.csv)
- [Visual triage protocol and findings](IMAGE_LEVEL_TRAIN_TRIAGE_2026-11-23.md)
- [Paper/method applicability note](SPACING_NOISY_LABEL_FOLLOWUP_NOTE_2026-11-23.md)
