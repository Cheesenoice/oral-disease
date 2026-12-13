# 2.4 Selection and limits

| Question | Selected model | Validation result |
|---|---|---|
| Grade a known ROI | Raw crop, ResNet18 with class-balanced cross entropy (09.2 R2) | 57.40% macro-F1, 69.11% accuracy across 1,920 ROIs |
| Locate source-positive regions | YOLOv8n v4 | 95.45% mAP50 and 55.78% mAP50–95 across 160 photos and 1,870 boxes |

The ROI result narrowly exceeded ordinary cross entropy at 57.26% macro-F1. For localization, YOLOv8s v3 reached 95.19% / 56.33% with a 22.50 MB checkpoint versus 6.23 MB for v8n. At confidence 0.25, both detectors overlapped all 49 no-visible validation regions. Every validation image contained at least one positive region, preventing estimation of whole-image specificity. Present the selected detector as a localization demonstration. A clinical severity prediction or image-level healthy verdict requires additional evidence.

![ROI comparison including minority recall](../../figure/03_roi_results_and_minority_recall.png)

[Detector v4](https://www.kaggle.com/code/trihuynhviprovcl/dentalselfie-gum-binary-v8n-20261117/versions/4) · [Detector v3](https://www.kaggle.com/code/trihuynhviprovcl/dentalselfie-gum-binary-v8s-20261117/versions/3) · [Binary error audit](../../../docs/reports/gingivitis_binary/ERROR_AUDIT.md) · [ROI evidence](../../../docs/reports/training/ROI_09_COMBINED_FINDINGS_2026-10-22.md)
