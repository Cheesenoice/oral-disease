# Spacing source manifest EDA

## Frozen data and scope

This summary uses the published source manifest only (SHA-256 `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`). No image/label files or test entries were read for this EDA. Counts describe source labels, not clinician-verified disease status.

| Split/cohort | Images | Target-positive images | Target boxes | Source-negative images | Other-class boxes |
|---|---:|---:|---:|---:|---:|
| Original train | 15,034 | 4,783 (31.81%) | 8,225 | 10,251 | 4,161 malposition |
| Clean train for 16.40 | 15,030 | 4,782 (31.82%) | 8,223 | 10,248 | 4,159 malposition |
| Full validation | 477 | 150 (31.45%) | 215 | 327 | 149 malposition |
| Known-pair-excluded sensitivity | 473 | 149 (31.50%) | 213 | 324 | 147 malposition |

The clean-train set excludes exactly four visually adjudicated train images and their two `gap_or_spacing` boxes. Target prevalence is similar in train and validation. The clean-train counts are what notebook 16.40 asserts before training.

## Target-label density

| Split | 25th percentile boxes per positive image | Median | 75th percentile | 90th percentile | Maximum |
|---|---:|---:|---:|---:|---:|
| Train | 1 | 1 | 2 | 3 | 13 |
| Validation | 1 | 1 | 2 | 2.1 | 5 |

Most positive images have one annotated `gap_or_spacing` box; 25% or more have multiple. The source task is a broad box label and should not be conflated with a standardized orthodontic measurement or patient diagnosis.

## Grouping and limits

The manifest records 3,818 train group identifiers and 477 unique validation group identifiers, with no shared group IDs across splits. These identifiers are not verified patient IDs. The manual cross-split visual audit nevertheless found four same-frame pairs across splits, showing that group IDs alone did not prevent every visually confirmed duplicate. The 473-image sensitivity cohort excludes their validation members; it does not prove there are no other overlaps.

The training groups have variable numbers of filename-derived variants: 2,944 groups have 3 rows, 276 have 5, 280 have 7, and 318 have 9. Validation remains one row per group. At group level, 1,214/3,818 train groups contain at least one source spacing box (31.80%), almost identical to the image-row prevalence (31.81%); group multiplicity alone therefore does not explain the low metric through a large positive/negative prevalence shift. Eight of the 1,214 positive groups contain one or more source rows with no spacing box (13 rows total). Since the archive documents random crops, these may be valid views where the target was cropped away, but this has not been verified visually and should not be relabeled as positive by group propagation. Treat them as a small unresolved annotation/augmentation edge case, not the primary performance bottleneck.

Validation contains 150 positive images / 215 boxes (149 / 213 after the four known validation images are excluded). This is a modest source-specific cohort; scores are development metrics, not patient-independent or clinical estimates. The held-out test is not part of this audit.


