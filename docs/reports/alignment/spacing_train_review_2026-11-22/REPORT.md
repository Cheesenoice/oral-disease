# Spacing train-only visual review - 22 November 2026

## Purpose and limits

This review checks a reproducible sample of training annotations and image scale after the matched YOLOv8s/P2 experiment was submitted. It does not inspect validation or test, edit labels, estimate clinical correctness, or select examples based on model predictions. The reviewer is not a dental annotator.

The source is the public `dentalselfie-visible-alignment-v2` dataset, declared CC BY 4.0. The frozen source manifest SHA-256 is `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`. The sample uses seed `20261123`, one positive image per observable source group, and excludes the previously reviewed 12 sample IDs. All 96 downloaded image/label files match their manifest SHA-256. The source test split was not attached or opened.

## Sample and box scale

| Measure | Result |
|---|---:|
| Positive train images | 48 |
| Distinct filename-derived groups | 48 |
| `gap_or_spacing` boxes | 82 |
| Median box width at 512 px | 15 px |
| 10th-90th percentile width | 7.6-31.9 px |
| Boxes narrower than 8 px | 9 / 82 |
| Boxes narrower than 16 px | 44 / 82 |
| Median box area | 0.090% of the image |

At the submitted 960-pixel training resolution, these source boxes are enlarged by interpolation; no new image detail is created. The small-object P2 hypothesis is therefore relevant, but not guaranteed to improve the model.

## Visual findings

The full-frame and zoom galleries show broad capture variation: close oral crops, off-axis views, face selfies, and images embedded in screen or social-media captures. Several targets are only a thin inter-tooth or tooth-edge region. This is consistent with the source data card's broad `gap_or_spacing` definition and helps explain why localization is difficult. It does **not** establish that any specific box is clinically wrong or that the same patterns occur at the same rate in validation.

### Full-frame context and target boxes

![Random, group-distinct positive training sample with source boxes.](random48_fullframe_boxes.jpg)

### Zoomed target regions

![Every target box in the fixed train-only sample, enlarged with context.](random48_box_zoom_gallery.jpg)

## Data decision

No image or box was changed, removed, or relabeled. The review supports keeping full-frame model results as the benchmark and testing a scale-aware inference method on the unchanged 477-image validation only after the currently running matched P2 comparison is collected. A train-only label-cleaning ablation is justified only if it can use objective, auditable rules; no clinical relabeling should be inferred from this review.

A previously prepared sliced-inference research note is [`SPACING_SLICED_INFERENCE_RESEARCH_2026-11-20.md`](../SPACING_SLICED_INFERENCE_RESEARCH_2026-11-20.md). Its next step remains conditional on the active P2 result and checkpoint availability. Any tile/crop transform must run without ground-truth boxes at inference, map detections back to original coordinates, and evaluate all 477 primary validation images. The 473-image known-pair sensitivity cohort remains secondary.

## Reproducibility artifacts

- [`manifest.csv`](manifest.csv): sampled IDs, source groups and source hashes.
- [`box_stats.csv`](box_stats.csv): per-box geometry for the sample.
- [`summary.json`](summary.json): machine-readable protocol and aggregate statistics.
- Generated galleries are included above; all source images remain traceable to the cited dataset and are not personal pilot photos.
