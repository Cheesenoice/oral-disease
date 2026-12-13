# Crowding train-only visual review - 22 November 2026

## Purpose and limits

This is a reproducible audit of a random positive training sample, intended to inspect the source `crowded` box geometry and image presentation before any further data/model change. It does not inspect validation or test, select images using model outputs, or edit labels. The reviewer is not a dental annotator; visual observations do not decide whether a tooth is clinically crowded.

The data are from the public GigiKita v1 derivative, declared CC BY 4.0 by its source. The immutable deduplicated manifest SHA-256 is `44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488`. A fixed seed (`20261124`) selected 48 positive images from 48 distinct observable groups. The one earlier pilot ID was excluded. All 48 image SHA-256 values match the manifest; the 80 class-0 YOLO boxes match each row's target count and are finite, normalized and within image bounds. Only train files were downloaded; source test was not included.

## Sample geometry

| Measure | Result |
|---|---:|
| Positive training images | 48 |
| Distinct observable groups | 48 |
| `crowded` boxes | 80 |
| Median box width at 640 px | 133 px |
| 10th-90th percentile box width | 88.9-218.7 px |
| Median box area | 5.13% of the image |

These boxes are much larger than the median spacing boxes in the separate spacing source audit. P2/tiny-object architecture changes are therefore not the first crowding hypothesis.

## Visual findings

The sampled frames are mostly close intraoral photographs with upper/lower occlusal and frontal views. The red boxes often cover one or several teeth or an arch segment, and their spatial extent varies across the sample. This visual check suggests box-policy variation that can affect IoU-based metrics; it is not a clinical judgment that any particular box is wrong. It also means the currently trained detector's target is the source-defined `crowded` box policy, not a verified orthodontic diagnosis.

### Full-frame annotated sample

![Random group-distinct crowding training images with source boxes.](random48_fullframe_boxes.jpg)

### Box-region review

![Enlarged training target regions with boxes.](random48_box_zoom_gallery.jpg)

## Modeling implication

The best verified full GigiKita validation result remains the screened FIPDZ train-add-on YOLO26s at **69.76% mAP50 / 32.76% mAP50-95**, a +1.01 / +1.43 percentage-point change versus the matched YOLO26s reference. YOLO11m's paper-recipe transfer did not improve the 640 px reference. Given the box-size distribution, another high-resolution small-object head is not currently supported for crowding.

The evidence-backed next block should focus on a predeclared, train-only box-policy/label-quality ablation or a larger compatible training-source intervention, while keeping the complete 1,357-image primary validation unchanged. Because this sample alone cannot adjudicate boxes clinically, do not auto-correct or discard examples based on model predictions. Report the source-defined annotation policy and limits; keep the 765-image quality cohort secondary.

## Artifacts

- [`manifest.csv`](manifest.csv) - sampled image IDs, source groups, source hashes and box counts.
- [`box_stats.csv`](box_stats.csv) - per-box geometry.
- [`summary.json`](summary.json) - machine-readable verification and summary.
- Both galleries are included above.
