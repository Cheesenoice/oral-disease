# Spacing source-data audit and next experiment

## Decision

The current benchmark is held back by small boxes, inconsistent photo presentation and broad source labels. The next controlled model block is a full-data YOLOv8s vs YOLOv8s-P2 comparison on the same locked split. P2 adds a stride-4 high-resolution detection head, a reasonable architecture hypothesis for the tiny target boxes. This method is also used in small-object detection papers, including a recent dental-radiograph study, but that modality and class differ from this intraoral-photo spacing task; it motivates the hypothesis, not a target score. The prior P2 score on 22 images is not used as evidence of a 70-80% result.

## Dataset integrity and support

| Split | Images | Filename-derived groups | `gap_or_spacing` positive images | Target boxes | `malposition_present` boxes |
|---|---:|---:|---:|---:|---:|
| Train | 15,034 | 3,818 | 4,783 | 8,225 | 4,161 |
| Locked validation | 477 | 477 | 150 | 215 | 149 |

The immutable package contains 8,225 target train boxes. The paper-recipe run 16.43 excluded four known duplicate train frames containing two target boxes, so its effective input had 8,223 target boxes. The package has no test split. File groups are derived from filenames; they do not establish patient independence.

- Kaggle dataset: `trihuynhviprovcl/dentalselfie-visible-alignment-v2`, declared CC BY 4.0, source [Roboflow project](https://universe.roboflow.com/okasha/dental-ktzqf).
- Downloaded archive SHA-256: `0afa2a24013fff8d2262788ad87d0680f81d4c786e4911a015eb9bc83f76edb8`.
- Frozen manifest SHA-256: `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`.
- Every image and label was hash-checked against the manifest; all YOLO boxes were verified as finite, normalized, in-bounds class-0/class-1 boxes. Source test remained unopened.
- The source card says `gap_or_spacing` is broad and not limited to midline diastema; `malposition_present` is not a confirmed crowding diagnosis. Empty class-0 labels are not confirmed healthy cases and source annotations may be incomplete.

## Why the detector struggles

All 15,511 images are square 512 x 512 exports. The class-0 target box median width is **2.73%** of image width in train and **2.44%** in validation; median target area is **0.077%** and **0.064%** of the full image, respectively. At 640-pixel inference, a median validation box is about **16 px** wide; at 960 px it is about **23 px**. This supports testing a P2 stride-4 head rather than only changing optimizer values.

The fixed 20-image visual sample shows variation from close mouth views to full-face selfies, social-media screenshots and side angles. The train sharpness proxy median is 544.4, versus 957.3 in validation; this descriptive difference suggests the split is not perfectly exchangeable. It is not justification to filter primary validation. The validation stays all 477 images.

![Fixed random validation label sample; red rectangles show source `gap_or_spacing` boxes.](spacing_fixed_validation_box_sample.jpg)

## Proposed experiment 16.47

| Arm | Architecture | Initialization | Image size | Data / schedule |
|---|---|---|---:|---|
| A | Standard YOLOv8s | COCO-pretrained YOLOv8s | 960 | Same 15,030 clean train images, same seed/augmentations/optimizer/epochs |
| B | YOLOv8s-P2 with stride-4 head | Same YOLOv8s checkpoint, compatible tensors transferred | 960 | Exactly the same split and training recipe |

Run both simultaneously on separate T4 GPUs, one process per device, with periodic checkpointing and a bounded session guard. Compare both on the complete 477-image validation at the same inference resolution; report the predeclared 473-image duplicate-sensitivity set only as secondary. The 16.43 YOLO11m run remains its own paper-recipe result, not part of the controlled architecture contrast.

**Promotion rule:** P2 is preferred only if it improves primary mAP50 without a substantial mAP50-95 loss; otherwise keep the simpler/full-source reference and treat the result as a negative finding. No validation membership changes to target a desired number.

## Limits

The fixed validation has only 150 positive images and 215 target boxes, has been reused during development, and is not patient-verified. No 70-80% metric has been achieved on the full validation. These results describe the source label policy and do not establish clinical diagnostic accuracy.

Notebook 16.46: `notebooks/alignment/16_46_spacing_source_data_audit.ipynb`. Experiment 16.47 is prepared and published to Kaggle as public version 1: `trihuynhviprovcl/ds-spacing-yolov8s-p2-full-split`; it is currently `QUEUED` behind the running 16.43 job. The notebook hash is `570778073cebfb46d23bb506fe193bc1fc2becc307bd7b7219c8f86483569947`.