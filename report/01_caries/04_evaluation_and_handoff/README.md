# 1.4 What improved and what remained difficult

| Clean source validation | mAP50 | mAP50–95 | Matched / 1,054 at confidence 0.25 |
|---|---:|---:|---:|
| YOLOv8n | 93.54% | 72.73% | 1,002 |
| YOLO26n | 94.12% | 73.01% | 906 |

Select YOLO26n for the ranked detection metrics. At a fixed confidence cutoff, it missed 148 annotations versus 52 for v8n. Blur reduced its matched count to 845 even though mAP50 remained 93.74%. The operating threshold therefore matters to a live capture demo. The experiment measures source-image performance under synthetic degradation. Performance on independent phone photographs remains unknown.

![Clean and degraded validation and threshold trade-off](../../figure/06_caries_robustness_and_operating_point.png)

[Evaluation protocol and matching counts](../../../docs/reports/post09/FINDINGS_2026-10-22.md) · [Checkpoint recovery](../../../docs/FINAL_METRIC_SELECTION_2026-11-24.md)
