# Spacing Validation Integrity Audit - 23 November 2026

## Purpose

Check whether a higher validation score can be justified by correcting verifiable input or annotation-integrity problems. This audit does not select examples from model predictions, alter labels, or replace the locked evaluation cohort.

## Verified cohort

| Check | Result |
|---|---:|
| Locked validation manifest | 477 images; SHA-256 `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b` |
| Image byte hashes matched against the source archive | 477 / 477 |
| Source test split opened | No |
| Image dimensions | 512 x 512 for all 477 |
| Spacing target class in source labels | Class 6 (`gap_or_spacing`) |
| Images with at least one target box | 150 |
| Images with no target box | 327 |
| Target boxes | 215 |
| YOLO parsing / normalized-bound violations | 0 |

The target box width has median 12.5 px (range 2.5-55 px); height has median 13.5 px (range 2-71 px). The positive-image box-count distribution is 110 images with one target, 25 with two, 8 with three, 4 with four, and 3 with five target boxes. The class-6 count and per-image counts match the frozen manifest.

## What this establishes

- The archived validation images resolve to every image hash in the locked manifest.
- The source annotation files parse as YOLO boxes and stay within image bounds.
- The small target scale is real in the source annotations; it is not caused by a manifest/image mismatch.
- There is no integrity-based reason to remove examples or rebuild the existing 477-image validation.

## What this does not establish

The checks do not establish that each box marks the clinically intended gap, that every visible gap is annotated, or that empty target labels are clinically verified negatives. The source has no verified patient IDs or annotation protocol in the project records. Therefore the 477-image set remains a reused development validation, not an independent clinical test.

The image-only camera-ready review remains a nested exploratory cohort (167 images, 56 positives, 80 boxes, 111 empty labels). It was selected without labels or predictions, but its images are not a standardized acquisition set. Its metrics must remain separate from the full 477 results; they cannot be pooled or used to replace the primary score.

After freezing the image-only membership, a descriptive box-size join shows the camera-ready score is not explained by a meaningfully larger target-box distribution:

| Cohort | Boxes | Width <= 8 px | Width 8-15 px | Width > 15 px | Median width |
|---|---:|---:|---:|---:|---:|
| Full 477 | 215 | 54 | 88 | 73 | 12.5 px |
| Camera-ready 167 | 80 | 21 | 33 | 26 | 13.0 px |
| Remainder 310 | 135 | 33 | 55 | 47 | 12.5 px |

The three width-bin proportions are very similar across cohorts. Positive-image prevalence is also close (150/477 = 31.4%; 56/167 = 33.5%). Thus the subgroup's +2.37 pp AP50 is not a credible basis for creating a “better validation” by target-size or prevalence filtering. It is still an image-quality slice with fewer and different photos, and remains exploratory. The contact sheets in `.venv/work/spacing_val_label_review/` confirm that even the camera-ready slice contains heterogeneous selfie framing, rotations and screenshot-derived images; they are a triage aid, not a clinical label adjudication.

## Decision

Do not adjust validation membership to raise the headline metric. No objectively verifiable format or box-bound defect was found. Keep the 477-image primary cohort and the 167-image camera-ready diagnostic as-is. A stronger, defensible camera-ready estimate requires a new disjoint sample captured under a written protocol, independently labeled under the same box policy, and frozen before model evaluation. Until that exists, improve training data/methods and report the current validation limitations plainly.

## Reproducibility evidence

- Source archive: `data/raw/alignment/Dental.v1-dataset-version-2.yolov8.zip`
- Frozen manifest: `data/manifests/alignment_visible_v2_manifest.csv`
- Machine-readable audit: `data/runs/spacing_validation_integrity_20261123/summary.json`
- Temporary visual audit sheets: `.venv/work/spacing_val_label_review/` (positive boxes and camera-ready empty-target examples; not a new dataset or altered split)
