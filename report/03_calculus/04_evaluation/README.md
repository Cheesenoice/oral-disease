# 4. Selection and reproduction

| Model and evaluation view | Images | mAP50 | mAP50–95 |
|---|---:|---:|---:|
| YOLOv8n, grouped D3 full photos | 239 | 49.25% | 21.08% |
| YOLOv8s, grouped D3 full photos | 239 | 49.33% | 22.15% |
| YOLO26s extra-COCO, close-ups | 127 | **81.11%** | 33.80% |
| YOLO26s extra-transfer, same close-ups | 127 | 79.83% | **35.39%** |
| YOLO26s extra-COCO, small full-photo view | 26 | 52.26% | 24.93% |
| YOLO26s mixed-dual, small full-photo view | 26 | 54.50% | 24.60% |

![Grouped detector learning curves](../../../docs/reports/calculus_grouped/grouped_learning_curves.png)

*Figure 3.2. Actual grouped baseline learning curves. The final table uses saved-checkpoint revalidation, which may differ slightly from epoch logs.*

The extra-COCO checkpoint achieved 77.79% precision and 70.87% recall on close-ups. Tighter IoU requirements lowered its average precision to 33.80%. Extra-transfer produced stronger localization under that stricter metric. Close-up validation selected the checkpoint and was reused during development. These measurements do not establish performance on independent phone photos.

## Reproduce the selected run

1. Open [14.47](../../../notebooks/calculus/14_47_calculus_extra_coco_yolo26s.ipynb) on Kaggle. Attach the Singh868 D3 source and derived inputs containing the screened crop manifest (or `calculus_crop_benchmark.zip`) and the additional-source manifest (or `calculus_additional_sources.zip`).
2. Run the input and checksum cells first. The full-image manifest starts with `831e8768` and the crop manifest with `4978269c`. The notebook embeds the exact manifests or verifies their full hashes. Check all four split counts against the run summary.
3. Run training or recover the saved checkpoint to repeat validation only. The archived checkpoint SHA-256 is `fe444c5929aa9b03f2076c043bebfcf4c61aae87af434a08695e04a6295e7387`. The repository has no verified remote kernel version receipt for this run. Results from fresh training may differ.
4. Evaluate both views at 640 px. Present input type, image count, metric and checkpoint together. Before claiming performance on ordinary mobile captures, evaluate a separate labeled phone-photo cohort with positive and negative examples.

[14.47 recorded summary](../../../data/runs/calculus_extra-coco-26_v1/summary.json) · [14.48 recorded summary](../../../data/runs/calculus_extra-transfer-26_v1/summary.json) · [Mixed-dual summary](../../../data/runs/calculus_mixed_dual_yolo26s_v1/summary.json) · [Grouped baseline results](../../../docs/reports/calculus_grouped/RESULTS.md) · [Artifact recovery notes](../../../docs/FINAL_METRIC_SELECTION_2026-11-24.md)
