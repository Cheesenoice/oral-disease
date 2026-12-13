# Spacing train-only negative filter ablation

**Outcome:** completed and failed the predeclared promotion gate. See [verified results](SPACING_NEGATIVE_FILTER_ABLATION_RESULTS_2026-11-24.md). Do not repeat the same filter rule.

## Question

The project detector has one target class, but the source annotations also include a separate `malposition_present` class. A project train image can therefore contain a box around the teeth while carrying no spacing box. If the current single-class task treats such an image as a full negative, a gap-like feature could receive a false-negative training signal.

This experiment tests that concern by changing **train membership only**. It is not a label correction or a claim that every filtered image is mislabeled.

## Matched arms

| Arm | Training images | Spacing boxes | Method |
|---|---:|---:|---|
| Control | 15,030 | 8,223 | YOLO26s + shared tooth-anatomy initialization + CIoU-NWD |
| Filtered | 12,765 | 8,223 | Same recipe; exclude 2,265 train images where spacing boxes = 0 and malposition boxes > 0 |

The intervention retains every spacing-positive image and all 8,223 target boxes. The rule is deterministic from the locked train manifest; excluded sample IDs are summarized by SHA-256 in the notebook output. Validation membership and annotations do not change.

## Evaluation and decision

Both best checkpoints are evaluated on the fixed 477-image primary cohort and the predeclared 473-image sensitivity view. Promote the filtered arm only if primary mAP50 improves by at least 1 percentage point, mAP50-95 does not decrease on either view, and recall does not decrease by more than 1.5 points. Otherwise retain the control.

This is a development comparison: the validation has been reused, patient independence is not verified, and no independent clinical result is claimed. Source test data remain unopened.

## Reproduction

- Notebook: `notebooks/alignment/16_73_spacing_negative_filter_ablation.ipynb`.
- Kaggle input: frozen visible-alignment v2; common initialization: `hngphc73/ds-spacing-iop-anatomy-transfer` version 2.
- The code cells calculate counts from the frozen manifest, verify label hashes while building both arms, run one arm per T4, and save per-arm logs, histories, checkpoints, and fixed-cohort metrics.
- This is a train-data filtering experiment. It does not tune the model configuration, modify labels, select validation images, or open test.
