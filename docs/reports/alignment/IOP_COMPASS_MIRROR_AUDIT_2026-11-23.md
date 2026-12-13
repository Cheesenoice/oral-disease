# IOP-Compass Kaggle Mirror Audit - 2026-11-23

## Result

CPU-only Kaggle audit completed on `hngphc73/ds-spacing-iop-compass-audit-20261123` version 3. It scanned the attached public mirror and materialized a manifest for frontal `IOP_Center` view pairs.

| Check | Result |
|---|---:|
| Center PNGs | 1,000 |
| Matching JSON annotations | 1,000 |
| Unique patient IDs | 1,000 |
| Images with both FDI 11 and 21 masks | 968 |
| Invalid tooth boxes | 0 |
| Source diastema/spacing annotations | 0 |
| Source test split opened | The split was not reconstructed during the initial scan; later exploratory review included mixed partitions. See the correction below. |

Kaggle output: `.venv/work/kaggle/iop_audit_output_v3/iop_center_audit/summary.json`, `center_manifest.csv`, and the version-pinned kernel log. The output manifest preserves per-file SHA-256 values and source-relative paths.

## Decision

The mirror provides an image and tooth-mask resource for a **new, narrow maxillary midline diastema task**. It is not a ready-made spacing detection dataset. The original broad 477-image spacing validation remains unchanged and must be reported separately. The new benchmark requires a predeclared patient-group split and manual gap annotations with reviewed negatives. Do not use automatic FDI masks as diastema labels.

## Next step

Select a seeded, patient-disjoint visual review sample from center-view images. Finalize the gap-box rubric, then annotate enough train and validation cases to establish a meaningful pilot. Retain ambiguous photos as uncertain. Only after annotation audit should two matched Kaggle GPU arms be prepared.

## Geometry-ranking diagnostic - 2026-11-23

A CPU-only pass ranked the 968 images with both central-incisor masks using three mask-derived features: maximum gap-to-tooth-width ratio, median ratio, and fraction of rows above 2%. The output is saved in `.venv/work/kaggle/iop_geometry_output/iop_spacing_geometry_audit/`; the notebook is `notebooks/alignment/16_58_iop_spacing_geometry_review_queue.ipynb`.

The top-ranked 24 images were downloaded as a review-only sample and inspected in `data/pilot/spacing_iop_geometry_top24/top24_geometry_review.jpg`. The queue contains some visibly open midline gaps, but also cases where large ratios arise from inconsistent mask contours, camera/view geometry, unusual tooth presentation, or a questionable denominator. The ratio is therefore useful only to prioritize human review; it is not a spacing label, a validated proxy, or a basis for selecting validation cases. In particular, neither a low score nor a missing source box proves a negative.

The initial 200-image screen and the initial manual-box CSV remain draft records. Source-resolution review identified 15 visible-gap candidates. Their source-split membership is unverified; this review does not approve the remaining candidate rows or create negative labels. Do not use geometry-ranked cases or unreviewed draft rows for training or metric reporting. No benchmark split is created from this screening sample.


## Source-resolution annotation pilot - 2026-11-23

A source-resolution pass reviewed the 16 prior positive candidates using central-tooth crops and box overlays. Fifteen images show a visible open inter-incisor region; `IOP_Center_849` was excluded as uncertain because the central teeth appear to contact and the proposed box covers a contact seam. Under the earlier unverified all-folder reconstruction, seven candidates were assigned to a presumed train partition, six to presumed validation and two to presumed test. These assignments are not verified against the official post-audit eligible-patient list and must not be used as source split evidence. Seven boxes were staged under `.venv/work/kaggle/iop_spacing_addon_v1/` under the earlier split assumption; quarantine this package pending split verification or an explicit training-only transfer protocol. The annotations had one AI review, no independent dental reviewer, and are not expert ground truth or a benchmark.

A dHash audit compared these 15 images against all 15,989 images in the existing `Dental.v1-dataset-version-2.yolov8.zip` archive. No pair had Hamming distance <=4. This rules out obvious near-identical image reuse under that hash check; it does not establish patient independence across sources. The attached Kaggle mirror metadata reports CC0-1.0 (`.venv/work/kaggle/iop_metadata/dataset-metadata.json`).

The 7-image add-on is positive-only; source-train membership is unverified. Existing project training negatives remain in place; this tiny candidate set cannot estimate or improve false-positive control by itself. A CPU Kaggle notebook, `hngphc73/ds-spacing-iop-train-review-20261123`, is preparing a review atlas from IDs selected by the unverified all-folder reconstruction. It was submitted without GPU and was last observed running. Treat its output as quarantined until exact eligibility/split membership is verified or the source is explicitly reclassified as training-only transfer data.

## Superseding split-mapping correction - 23 November 2026

A direct source-code inspection found that the official split shuffles the post-audit **eligible** patient IDs, not all numeric folder IDs. The local reconstruction instead shuffled `P0001..P1000` and mapped those ordinals directly to `Patient_1..Patient_1000`; the exact eligibility list and official split hash are not available locally. Therefore the stated “seven seed-1 train / six validation / two test” assignment and the train-only claim for notebook 16.59 are **unverified**. Quarantine the seven-image add-on and any output from notebook 16.59; do not train from or describe them as verified source-train examples. This does not undo the earlier fact that mixed IOP source partitions were opened; none of the IOP source holdouts can be reported as evaluation.

Recovery path: first obtain the released split/eligibility artifact and match its hash. If that cannot be obtained, use IOP only as an explicitly training-only external source, abandon its source partition labels, preserve the project's frozen 477-image validation untouched, and screen the complete IOP source against that validation for exact/perceptual duplicates before creating training annotations.

## Split-exposure correction

The source paper and official code/config specify fixed patient-level 700/200/100 splits and seed 42. Reconstructing that algorithm from the numeric `Patient_1..Patient_1000` folders maps the 200-image exploratory sample to 140 seed-1 train, 42 validation, and 18 test patients. The geometry-ranking features had also been computed across the full 968-case set before this partition was recovered. Therefore IOP-Compass source validation/test images and masks were accessed during exploratory review; the earlier `source_test_opened: false` statement was not a verified claim and is superseded. The source's own held-out partitions are compromised for this project and must not be used for model selection or reported metrics. The current add-on membership was derived from the unverified reconstruction; source-train membership is not established. Do not use IOP source holdouts as evaluation. The released split hash and eligible-patient list have not been independently matched.
