# 4. Evaluation, selection and reproduction

| Locked full validation | mAP50 | mAP50–95 | Recall |
|---|---:|---:|---:|
| YOLO26s | 68.75% | 31.33% | 65.52% |
| YOLO26s + FIPDZ | **69.76%** | **32.76%** | **65.87%** |

The local CPU evaluation reproduced the selected Kaggle values. Precision fell from 71.04% to 68.46%. The secondary quality subset scored 68.45% / 33.82%. On 38 OCCLSAL images the two-class mean was 70.01% / 32.89%. Crowding alone scored 57.0% / 24.5%. FIPDZ validation reached 72.57% mAP50, but 78 of 147 images were flagged for possible overlap with GigiKita train. Keep those source-specific figures apart from the main result.

Use the linked evidence for the checkpoint hash, source cohort and evaluator before attempting a rerun. Photo deployment also requires a separate device and capture evaluation.

- [Selected experiment evidence](../../../docs/reports/alignment/CROWDING_FIPDZ_ADDON_DUAL_VALIDATION_2026-11-21.md)
- [Additional comparison](../../../docs/reports/alignment/CROWDING_CURRENT_WBF_RESULTS_2026-11-22_V2.md)
- [Kaggle primary input or selected experiment](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-crowding-gigikita-v1/versions/1)
- [Kaggle additional input or candidate experiment](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-fipdz-crowding-train-addon-v1/versions/2)
- [Project checkpoint and reproduction register](../../../docs/FINAL_METRIC_SELECTION_2026-11-24.md)

The multi-scale checkpoint exported to Android scored 69.80% / 32.92% on 1,357 primary images. Its matched fixed-size arm scored 68.31% / 32.04%. The run did not qualify for a seed repeat. [Run receipt](../../../data/runs/crowding_multiscale_v1/summary_from_version_1_log.json).
