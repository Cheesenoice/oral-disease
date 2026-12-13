## APPENDIX D. METRIC VERIFICATION

### Archived evaluator outputs

The values below were read from collected Kaggle result files or the explicitly identified local re-evaluation. Each percentage is the recorded fractional value multiplied by 100 and rounded to two decimals. Detector columns are mAP at IoU 0.50 and mean AP across IoU 0.50–0.95. All five headline measurements are development-validation results.

**Table 50. Archived evaluator outputs.**
| Target and evaluation view | Notebook | mAP50 | mAP50–95 | Scope |
|---|---|---:|---:|---|
| Caries, clean full images | 04 and 10.2 | 94.12% | 73.01% | 327 images, saved-weight CPU re-evaluation |
| Gingival regions | 15.2n | 95.45% | 55.78% | 160 images, 1,870 boxes, no fully annotation-negative image |
| Calculus, close-ups | 14.47 | 81.11% | 33.80% | 127 crops; same weight on 26 hard full photos yields 52.26% / 24.93% |
| Crowding, GigiKita | 16.42 and 16.44 | 69.76% | 32.76% | Full 1,357-image validation; screened FIPDZ data added to training |
| Spacing, primary view | 16.64 and 16.70 | 60.68% | 24.29% | 477 images; reference recall 59.53% |

#### Tracing a result from the notebook to the output

The paths below are relative to the repository root. Kaggle training notebooks can be stored without cell output. In that case the collected JSON identifies the measured result. The version and input register in Appendix A describes how to recover each experiment.

1. Caries. Notebook 04 trained YOLO26n. Its Kaggle v4 output, `data/runs/E1_full_v4/experiments/E1_caries_seed42.result.json`, gives 94.16% / 73.20%. Notebook `10_2_caries_full_image_audit.ipynb` evaluated the saved checkpoint on clean images. Its output, `docs/reports/post09/caries/YOLO26n_clean/audit_receipt.json`, gives 94.12% / 73.01%. These distinct evaluations explain the small difference.
2. Gingival regions. The final checkpoint evaluation from notebook `15_2n_binary_gingival_yolov8n.ipynb` is recorded in `data/runs/gum_binary_v8n_v4/runs/gum_binary_v8n/metrics.json`. The separate region-classification branch uses a different endpoint. Notebook `09_2_imbalance_ablation.ipynb`, R2, gives 57.40% macro-F1 and 69.11% accuracy across 1,920 ROIs in `data/runs/ROI_09_2_v1/dentalselfie-09-2-imbalance-ablation/full/R2_raw_CBCE/metrics.json`. The confusion matrix contains 1,327 correct ROI predictions.
3. Calculus. Notebook `14_47_calculus_extra_coco_yolo26s.ipynb` reports both views in `data/runs/calculus_extra-coco-26_v1/summary.json`. The close-up metric applies to the crop input presented to the detector. Use the full-photo row from the same file when describing this weight on that secondary cohort.
4. Crowding. Notebook `16_42_crowding_fipdz_addon_yolo26s.ipynb` produced `data/runs/crowding_fipdz_addon_yolo26s_20261121/summary.json`. Notebook `16_44_crowding_dual_validation_final.ipynb` evaluates the saved weight on the primary and diagnostic cohorts. A separate checkpoint from `16_3_occlusal_source_baseline.ipynb` gave a two-class mean of 70.01% / 32.89% across 38 occlusal images (`data/runs/alignment_occlusal_v1/runs/occlusal_yolo11n/metrics.json`). In its class-wise breakdown, crowding alone achieved 57.0% / 24.5% and midline diastema 83.0% / 41.3%, the latter with six annotated boxes.
5. Spacing. Notebook `16_64_spacing_ciou_nwd_ablation.ipynb` established the CIoU–NWD reference. Notebook `16_70_spacing_context_crop_ablation.ipynb` compared the reference with the context-crop arm. The primary rows of `data/runs/spacing_context_crop_ablation_20261123/comparison.json` give 60.68% / 24.29% and 62.29% / 24.75%, respectively. Recall fell from 59.53% to 57.67%. The 1.86 percentage-point decrease exceeded the predefined 1.5-point allowance, so the reference remained selected.

This verification used archived outputs. It did not rerun training, obtain independent clinical annotations, or evaluate held-out test photographs.
