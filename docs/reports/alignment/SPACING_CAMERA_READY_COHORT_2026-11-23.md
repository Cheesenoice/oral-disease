# Spacing Camera-Ready Cohort Review - 23 November 2026

## Frozen evaluation views

| View | Images | Positive images | Empty-label images | Boxes | Reporting role |
|---|---:|---:|---:|---:|---|
| Locked validation | 477 | 150 | 327 | 215 | Primary; unchanged |
| Camera-ready subgroup | 167 | 56 | 111 | 80 | Secondary, post-hoc exploratory |
| Remaining validation images | 310 | 94 | 216 | 135 | Descriptive remainder only |

The subgroup membership was chosen from the image-only atlas using visibility, focus and framing. The full review decision file has SHA-256 `5f97eed124e05d0617f31e08819edf313105488cc26304e3109529a7e4c9e713`; the parent manifest is unchanged at `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`.

## Metric integrity

The 167 images are nested inside the same 477-image validation and that parent set has already been reused during model development. The subset is not a fresh test set, cannot support generalization claims, and cannot replace or be pooled with the full-set metric. Its potentially higher score would describe performance on a narrower, clearer intended-capture view; it would not mean the detector improved. The 477-image metric remains the primary score.

The image atlas showed no labels or predictions during review. The decision table was joined to labels only after the image-quality decisions were frozen, to obtain cohort counts and prepare evaluation. No cases were selected based on label presence, predictions, confidence, or model metrics. No labels were modified.

## Evaluation run

Notebook [16.66](../../../notebooks/alignment/16_66_spacing_full_vs_camera_ready_evaluation.ipynb) re-evaluates the hash-pinned CIoU control and CIoU-NWD checkpoints on both the complete 477-image validation and the 167-image subgroup using the same Ultralytics version, image size and evaluator. It performs no training or threshold tuning. Both checkpoints and both cohorts are reported in one table; the run requires two visible GPUs and keeps the source test unopened.

Kaggle kernel `hngphc73/ds-spacing-full-camera-ready-eval-20261123` version 1 completed in about 94 seconds on two Tesla T4 GPUs. Its execution log confirms both expected checkpoint hashes, the decision-file hash, the unchanged manifest and `source_test_opened: false`.

| Checkpoint | Cohort | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---:|---:|---:|---:|
| CIoU control | Full 477 | 66.14% | 53.02% | 57.09% | 22.42% |
| CIoU control | Camera-ready 167 | 69.88% | 55.10% | 58.92% | 22.06% |
| CIoU-NWD | Full 477 | 66.34% | 59.53% | 60.68% | 24.29% |
| CIoU-NWD | Camera-ready 167 | 68.60% | 65.00% | 63.04% | 24.92% |

The subgroup delta versus the parent full validation is +1.83 pp AP50 / -0.36 pp AP50-95 for CIoU, and +2.37 pp / +0.63 pp for CIoU-NWD. It does not reach 70% AP50. The non-uniform AP50-95 direction means the image-quality slice is not a general metric shortcut. Retain NWD as the stronger matched method on the primary full set, and present the subgroup only as a separate user-capture slice. The subgroup score is not evidence that the model improved.

Pinned run evidence and a parsed summary are saved under `data/runs/spacing_camera_ready_eval_20261123/`; the downloaded Kaggle execution logs are the source for the reported metric values.

## Next decision

Use the full validation to compare the two methods. Present the camera-ready view only as a separate operational subgroup. For an independent headline estimate, acquire and annotate a new disjoint sample under the same capture instructions, then freeze it before any evaluation.
