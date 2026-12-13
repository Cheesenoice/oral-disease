# FIPDZ crowding training add-on audit - 21 November 2026

## Decision

Use a small, conservative FIPDZ **training-only** add-on as the next data intervention. Keep the GigiKita 1,357-image validation, labels, and all validation membership unchanged. Do not report FIPDZ's source-validation metric as independent performance; its overlap and annotation limitations remain.

## Screening steps

1. Start from the FIPDZ source training split (801 images). No source-validation or source-test image/label contents were opened.
2. Remove every train image flagged by the existing cross-source dHash/SIFT candidate audit against GigiKita train or validation (532 source training images excluded conservatively). This is a near-duplicate screen; it does not prove patient identity.
3. Inspect remaining training annotations and quarantine whole images with any box covering more than 55% of the image. Two examples were visually reviewed; both boxes covered nearly the entire photo rather than a localized crowding region. Do not clip or redraw these source labels.
4. Retain 267 positive training images with 451 boxes. The source is positive-only, so use it only as an addition to the full main training set, which retains its source-defined non-target images.
5. Store source paths, hashes, box counts and each exclusion in the published package manifest.

| Item | Count |
|---|---:|
| FIPDZ source train images | 801 |
| Near-duplicate candidate exclusions | 532 |
| Extreme whole-frame box exclusions | 2 |
| Kept training images | 267 |
| Kept crowding boxes | 451 |
| Added source validation/test images | 0 |

## Box-size comparison

Fractions below are normalized box area, using only train/validation labels from the public sources; no test split was read. The retained FIPDZ add-on has median area 6.69% and 90th percentile 12.14%. The GigiKita multi-label source's `crowded` boxes have median 4.72%, 90th percentile 8.94%, and maximum 53.85%. Central ranges overlap, but this is only a geometry check; it does not prove that annotators used the same clinical or localization policy. The retained add-on's largest area is 39.04% after excluding the two full-frame examples.

## Visual review and limitations

A deterministic 20-image training sample shows clear intraoral photos and visible crowded teeth, but box granularity varies between one tooth and a small tooth group. Some source photos have watermarks/crops. These annotations were not clinically adjudicated. The add-on is modest (+267 images, about 4.8% over the 5,516-image primary training set), positive-only and from one additional source; a gain is uncertain.

## Reproducibility

- Original source archive SHA-256: `81506f74f33086e680cc37b45d9bd726be0de27f569f5ae1aa6bdc5cb23213df`
- Cross-source candidate manifest SHA-256: `107fe6c73648a56de15c1bcdc06f82d9396716aaef9e78f10111312d2de3a5e8`
- Add-on manifest SHA-256: `31612fb7b14d44bfb5c423b103a10c0e9ab304bf810c09eeecb6f9e2923c3782`
- Reproduction script: `src/scripts/prepare_crowding_fipdz_addon.py`
- Staged package: `.venv/work/kaggle/crowding_fipdz_train_addon_v1_screened/`
- Source: [Crowded Teeth FIPDZ v1](https://universe.roboflow.com/dental-examination/crowded-teeth-fipdz-o7tqa/dataset/1), CC BY 4.0.

## Next controlled experiment

Train one YOLO26s candidate from the same COCO initialization, seed, 640-pixel resolution and augmentation recipe as the existing 37-epoch reference. Only the training data changes; use the same full 1,357-image GigiKita validation. Compare mAP50 and mAP50-95 against the matched reference. If the data intervention fails to help, do not tune around it; reject this source and move to the next method/data block.
