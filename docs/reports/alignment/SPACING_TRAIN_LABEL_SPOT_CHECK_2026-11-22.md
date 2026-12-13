# Spacing train-label spot check - 22 November 2026

## Scope and reproducibility

| Item | Value |
|---|---|
| Dataset | `trihuynhviprovcl/dentalselfie-visible-alignment-v2`, version 1 |
| Frozen manifest SHA-256 | `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b` |
| Sampling | 12 random positive train images, `pandas.DataFrame.sample(random_state=20261122)` |
| Split access | `train` only; validation and test were not downloaded or inspected in this audit |
| Target annotations | 22 `gap_or_spacing` boxes across the 12 images |
| Box width in source pixels | median 16 px; range 3-38 px (512 px source images) |

Sample identities and downloaded file hashes are recorded in `spacing_train_random12_manifest_2026-11-22.csv`. All 12 image and label SHA-256 values were verified against the frozen source manifest; all 12 images decode successfully. The visual overlay is kept in the ignored local workspace at `.venv/work/audit/spacing_train_random12_preview.png`; it is not a Kaggle artifact and must not be included in public packaging.

## Visual observations

- The random positive sample mixes frontal and lateral selfies, close crops, tilted views, and at least one photo containing a screen or other image in the scene.
- The target boxes occupy a very small area in the full frame. Their 3-38 px width range at 512 px means some targets are close to the image-grid limit before resizing.
- Photo scale, rotation, mouth visibility and surrounding background vary substantially. In several frames, a full-frame view makes the target difficult to judge without zooming.
- Some displayed boxes appear to mark narrow inter-tooth/tooth-edge regions, but this visual spot check cannot decide whether an annotation is clinically correct or whether a source label is complete.

This is a small sample, not a label-error estimate, and the reviewer is not a dental annotator. No label was edited or quarantined. It is evidence for investigating scale/context and annotation quality on train, not a reason to filter validation or claim that label noise is the sole cause of low mAP.

## Next experiment implication

Finish the active YOLO11m and YOLOv8s/P2 runs first. If neither improves the fixed full-validation result, compare the original full-frame baseline with a reproducible oral-region crop/scale pipeline on the same locked split. The oral ROI must be found without ground-truth target boxes and the same transform/fallback must run at training, validation and inference; predictions must map back to original image coordinates for evaluation. In parallel, visually review only train annotations using a fixed sampling rule and preserve a keep/correct/quarantine audit trail. Never use validation labels to tune crop generation or auto-correct target boxes.

### View-routing paper check

Ryu et al. (2022) classified four facial and five intraoral photo views. Their dataset contained 4,448 photos from 491 patients; an independent prediction set used 100 patient cases not present in training, and average view-classification success was 98.0%. The data are available from the authors on reasonable request, and the result is classification accuracy, not crowding/spacing detection mAP. This supports view recognition as a possible upstream gate, but it is not directly runnable from a public paper dataset here. [Primary paper](https://bmcoralhealth.biomedcentral.com/articles/10.1186/s12903-022-02466-x)

For this project, do not add a routing classifier ahead of the active detector comparison. Consider it only if train/validation images can be assigned consistent photo-view labels without patient leakage; evaluate routing accuracy on its own and then evaluate the end-to-end routed detector on the unchanged full validation.
