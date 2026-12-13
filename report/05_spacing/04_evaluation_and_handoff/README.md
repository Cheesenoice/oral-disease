# 4. Evaluation, selection and reproduction

| Primary validation, 477 images | mAP50 | mAP50–95 | Recall |
|---|---:|---:|---:|
| Anatomy transfer + CIoU | 57.09% | 22.42% | 53.02% |
| **Anatomy transfer + CIoU–NWD** | **60.68%** | **24.29%** | **59.53%** |
| Same loss + GHQWDO crops | 62.29% | 24.75% | 57.67% |

The loss change gained 3.59 points of mAP50 and 6.51 points of recall. The crop candidate gained another 1.61 points of mAP50, but recall fell 1.86 points relative to the selected reference, exceeding the preset 1.5-point allowance. On the 473-image view the selected model reached 60.33% / 24.10%. The 22-image P2 pilot is a different benchmark.

Use the linked evidence for the checkpoint hash, source cohort and evaluator before attempting a rerun. Photo deployment also requires a separate device and capture evaluation.

- [Selected experiment evidence](../../../docs/reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md)
- [Additional comparison](../../../docs/reports/alignment/SPACING_CONTEXT_CROP_ABLATION_RESULTS_2026-11-24.md)
- [Kaggle primary input or selected experiment](https://www.kaggle.com/code/hngphc73/ds-spacing-ciou-nwd-ablation)
- [Kaggle additional input or candidate experiment](https://www.kaggle.com/code/hngphc73/ds-spacing-context-crop-ablation)
- [Project checkpoint and reproduction register](../../../docs/FINAL_METRIC_SELECTION_2026-11-24.md)
