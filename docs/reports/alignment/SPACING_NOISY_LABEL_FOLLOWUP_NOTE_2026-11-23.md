# Spacing add-on follow-up: annotation-noise method

## Decision boundary

Notebook 16.67 is the current experiment. Do not change its training recipe or validation while it is queued/running. This note records a conditional next block if the external add-on does not improve both fixed project validation views.

## Candidate from literature

Li, Xiong and Hoi (2021), *Towards Noise-resistant Object Detection with Noisy Annotations*, proposes alternating detector training with two-step annotation correction: class-agnostic box correction, then label correction and class-specific box refinement. It reports experiments on PASCAL VOC and MS-COCO with synthetic and machine-generated annotation noise. The paper is relevant because the screened external `teeth_gap_v1` source contains heterogeneous images and boxes that may be less consistent than the locked project labels. [SciSpace paper record](https://scispace.com/papers/towards-noise-resistant-object-detection-with-noisy-5gqu505pnv)

## Train-only visual screen (all 57 source groups)

A deterministic, first-image-per-group atlas of all 57/57 train groups was reviewed at original aspect ratio with YOLO boxes overlaid: [atlas part 1](teeth_gap_v1/teeth_gap_unique_groups_1_of_3_20261123.jpg), [part 2](teeth_gap_v1/teeth_gap_unique_groups_2_of_3_20261123.jpg), [part 3](teeth_gap_v1/teeth_gap_unique_groups_3_of_3_20261123.jpg). The reviewed sample visibly includes a mix of close intraoral photos, full-face/distant captures, collages, before/after panels and infographic-style images. Some boxes appear to mark plausible gaps; others are difficult to interpret at this thumbnail scale or may correspond to a different morphology. This supports treating the source as heterogeneous and the four-repeat add-on as a hypothesis test, not as a clean gold-standard expansion.

This was a group-level visual screen, not a full box-by-box adjudication. No examples were removed after looking at project validation scores. The current run remains unchanged; any future train filtering must use a written image/box quality rubric on source train only and preserve exclusion reasons.

## Quantitative train-only geometry screen

The 119 external train images are stored as square 512-pixel images. Across their 216 boxes, widths after aspect-preserving resize to 640 have p10/median/p90 of 15.6/30.0/65.0 px; heights are 30.0/61.3/113.8 px. The median geometric-mean box scale is 40.95 px, about 2.30 times the project-only NWD normalizer (17.79 px). Groups contain a median of 2 images and a maximum of 16. These measurements do not prove annotation error, but together with the visual mix they show the add-on has a substantially different box-scale/domain distribution. Notebook 16.67 deliberately holds `C=17.79` fixed so it isolates the source-data intervention; any gain or loss must be interpreted as a combined source-domain and annotation-style effect, not a pure model improvement.

## Applicability and limitations

This project has one target class, so class-label correction is not the main issue; the transferable hypothesis is box-quality correction. The paper's results are not evidence of dental improvement, and its published setup is not a plug-in YOLO26 loss. A full reproduction would require a carefully matched implementation and would add considerable complexity. It should not be adopted just because its reported gains are large.

## Model-assisted train-only triage run

I used the verified project-only YOLO26s spacing checkpoint (`339f1ddc...`) to create a one-to-one IoU disagreement queue on the 119 external train images only. At confidence 0.25 and matching IoU 0.50, 102/119 images had at least one unmatched GT or prediction; the per-image disagreement score median was 2, p90 3, max 14. This is **not** an estimate that 86% of labels are wrong: the detector is cross-domain and the source contains collages, unusual views and different box scales. It is a review prioritization signal only. No automatic edits or exclusions were made. The audit is pinned to the project checkpoint and add-on manifests in [summary.json](teeth_gap_v1/base_detector_train_review/summary.json), with full queue [CSV](teeth_gap_v1/base_detector_train_review/disagreement_queue.csv) and [GT-red/prediction-blue review gallery](teeth_gap_v1/base_detector_train_review/top24_disagreement_gt_red_pred_blue.jpg). Source validation and test images were not opened.

### Case review: source group 64

A full-resolution overlay of all three images in group 64 shows a promotional “Braces & Invisalign” image and boxes drawn over several individual teeth, rather than consistently isolating inter-tooth spacing regions. This is a strong task/box-definition mismatch candidate. Preserve the source rows but quarantine group 64 from any future spacing add-on until a reviewer can confirm box intent; do not change the already submitted 16.67 run. See [group 64 detail](teeth_gap_v1/group64_detail_20261123.jpg).

### Case review: source group 125

The 16 images in group 125 resolve visually into a small number of repeated scenes/variants: close smiling-mouth photos, a “space between teeth” instructional image, dental before/after panels, and one presentation-slide image. Some boxes appear to mark a plausible gap, while others are ambiguous or use different crop/box conventions. This group should be balanced by scene/representative during a later training-only data experiment rather than counted as 16 independent examples. The group is not fully box-adjudicated; no edits were made to the current run. See [group 125 detail](teeth_gap_v1/group125_detail_20261123.jpg).

### Additional high-score cluster review

A file-level triage list is now available at [train image review candidates](teeth_gap_v1/train_image_review_candidates.csv) (38 images / 94 boxes across groups 20, 38, 64, 100, 110 and 125). Groups 20/64/110 are marked quarantine candidates; groups 38/100/125 are per-image review because the visual cluster mixes potentially usable and unsuitable views. This is a review proposal only; `changed_in_current_run=false` for every row.

- **Group 20 (2 images / 12 boxes):** two near-identical frontal scenes show crowded teeth; the six boxes in each are centered on tooth surfaces/contacts rather than clearly isolating inter-tooth gaps. Quarantine candidate.
- **Group 38 (6 images / 10 boxes):** mixes close photos with a graphic titled “Misaligned or Rotated Teeth”; box semantics are not consistent enough for the gap class. Quarantine candidate.
- **Group 100 (6 images / 14 boxes):** includes before/after composites with a box on the “before” gap, plus lower-arch images with boxes near posterior teeth. Retain only after per-image review; not cleanly comparable to a single phone photo.
- **Group 110 (5 images / 13 boxes):** repeated frontal views show crowded/overlapping anterior teeth; several tall boxes cover tooth regions rather than a compact visible gap. Quarantine candidate.

These are data-quality triage decisions based on visible image/box alignment. They do not claim clinical diagnosis, and none changes the submitted experiment. Overlays are saved as `group20_detail_20261123.jpg`, `group38_detail_20261123.jpg`, `group100_detail_20261123.jpg`, and `group110_detail_20261123.jpg` beside the group-64/125 figures.

## More implementable audit method: ObjectLab

A group-level summary of that queue shows 49/57 visual groups have some disagreement, and the six groups with the highest total disagreement account for 47.4% of the summed triage score. The highest are groups 64 (3 images, score 30), 125 (16 images, score 27), 100 (6, score 17), 110 (5, score 14), 20 (2, score 11), and 38 (6, score 9). Several of these visibly contain collages, crowded views or repeated visual material. This concentration supports reviewing clusters as units; it still cannot distinguish label errors from domain-shift errors.

Tkachenko, Thyagarajan and Mueller (2023), *ObjectLab: Automated Diagnosis of Mislabeled Images in Object Detection Data*, uses a trained detector to score image/annotation quality and prioritize missed objects, misplaced boxes and wrong labels for human review. Its key benefit here is data triage without changing the detector architecture; its reported evaluation is on general object-detection data, not dental images. [SciSpace paper record](https://scispace.com/papers/objectlab-automated-diagnosis-of-mislabeled-images-in-object-tghidgfhwc)

For this single-class task, use the trained 16.67 control only to rank **external train** images/boxes by prediction-label disagreement. Treat disagreement as a review queue, never as an automatic proof of a bad label. Review against a fixed rubric, save every keep/correct/quarantine decision and reason, then compare one cleaned/group-balanced add-on against the unfiltered add-on under the same fixed validation. Do not apply the ranking to validation or choose examples based on their effect on validation metrics. This is the preferred practical follow-up over reproducing a complex noisy-label correction architecture.

## Conditional next step

If 16.67 shows the add-on is harmful or neutral, first inspect a fixed, label-blind sample of external train boxes against source images, with reasons recorded before looking at validation predictions. Then test one predeclared box-quality intervention: either exclude only objectively invalid boxes/images using the audit rubric, or prototype a box-noise correction objective on train data. Keep the existing 477/473 evaluation unchanged, preserve all rejected records and do not use the external positive-only validation for model selection.

## Current evidence

The current model reference is the paired CIoU-NWD result on the locked project cohort: 60.68% AP50 / 24.29% AP50-95 on 477 images, versus 57.09% / 22.42% for its matched CIoU control. Those are previously observed development metrics, not independent clinical performance. The 16.67 add-on result is not available while its Kaggle kernel remains queued.

## Refine the duplicate groups before future sampling

The 57 existing visual groups were built by transitive union of same-source stems, strict pHash candidates and SIFT matches. A follow-up graph audit found 25 SIFT-only edges. Group 125 illustrates over-merging: it connects multiple different source stems/images by SIFT and spans promotional slides, smiles and posterior views; it must not be interpreted as one patient or one underlying scene. Recomputing components using only same-source stem, exact SHA and pHash-flip distance <=4 yields 86 conservative components across train/valid (72 train components for 119 images and 14 validation components for 22 images); the largest component has 4 images. The 72 train components consist of 29 singletons, 41 pairs and 2 four-image components. A reproducible audit script now writes the per-image crosswalk and pinned summary: [script](../../../src/scripts/audit_spacing_strict_duplicate_components.py), [CSV](teeth_gap_v1/strict_duplicate_components_train.csv), [summary](teeth_gap_v1/strict_duplicate_components_train_summary.json).

Therefore a future dedup/balance ablation should use strict duplicate components to suppress exact/flip/near-identical variants, not equalize all 57 SIFT-connected components. Keep SIFT-only edges as review candidates rather than automatic merge/exclusion. This preserves distinct tooth-spacing images that merely share dental texture.

## Within-source group concentration

The 119 train images form 57 visual groups. Six groups contain at least three images (39 images total); the ten largest groups account for 39.5% of all images, and the largest group contains 16 images / 25 boxes. The groups are deduplication clusters, not verified patient IDs. Fourfold repetition therefore also repeats some near-duplicate visual clusters more heavily than others. If the current run is neutral or harmful, a sampler balanced across strict duplicate components (not the broader transitive SIFT clusters) is a more informative next data block than another global repeat multiplier.

## Newer method candidate: ELDET early-learning distillation

Choi et al., *ELDET: Early-Learning Distillation with Noisy Labels for Object Detection*, NeurIPS 2025, directly studies noisy **box localization and class** labels. It monitors separate class-agnostic localization and ground-truth-box-allocation classification metrics to estimate when each task starts memorizing noise, then uses an early-phase teacher, cross-head distillation, and EMA teacher updates. The paper evaluates on PASCAL VOC, COCO, and the medical VinDr-CXR dataset. In the VinDr-CXR synthetic 40% combined-noise experiment, FCOS AP50 is reported as 25.32 without ELDET versus 32.74 with ELDET (+7.42 points); this is a paper-specific CXR result, not an expected dental gain. [Official NeurIPS paper](https://proceedings.neurips.cc/paper_files/paper/2025/hash/6460e378f24da3a79f20ac2640732a00-Abstract-Conference.html) · [PDF](https://proceedings.neurips.cc/paper_files/paper/2025/file/6460e378f24da3a79f20ac2640732a00-Paper-Conference.pdf).

This method is a better future *method* block than another small change to image size or confidence thresholds, but it is not a drop-in Ultralytics YOLO26 feature. The paper experiments with RetinaNet, FCOS, Faster R-CNN and GFL. The OpenReview submission checklist says code was not included with the submission; I could not verify a public official ELDET repository in this search. Therefore any project version must be called **ELDET-inspired**, with the exact departure from the paper stated. Its published results are single runs without error bars, and its main noise study uses controlled synthetic corruption; it does not establish performance on messy dental web images.

### Staged decision for the next GPU block

1. Finish and collect 16.67 first; it already occupies the two T4 devices. Compare both arms on the locked 477-image primary and 473-image overlap-excluded sensitivity cohorts, with checkpoint hashes.
2. If the all-data add-on helps, prepare a train-only data ablation using the predeclared visual screen and one representative per strict duplicate component. Keep the paired base control, model, initialization, seed, schedule, and validation fixed. The available candidate is 60 images / 104 boxes after these operations; 51 representatives remain unresolved and this must not be marketed as clean labels.
3. If all-data addition is neutral/harmful, prioritize an ELDET-inspired detector method comparison on the larger project training split, not another low-sample external-data run. First implement and smoke-test the task-specific metrics and early-learning transition detector locally; if they cannot be computed correctly from the pinned YOLO outputs, do not launch a GPU run. The T4x2 experiment would be a matched standard CIoU-NWD control versus the adapted method with the same initialization, seed, data, epochs and locked evaluation.
4. Report AP50 and AP50-95 on both fixed views, plus curves for class-agnostic localization and the early-teacher transition. The 477 validation has been repeatedly used and is development evidence only; do not inspect the source test or select easier validation images.

**Current state:** 16.67 is still the active all-data source-adaptation experiment. No ELDET implementation or training has been started, and there are no 16.67 metrics while Kaggle reports `QUEUED`.

## Reproducibility and compute check - 23 November 2026

I re-read the official NeurIPS 2025 paper and its reproducibility checklist. At submission, the authors answered **No** to open access to code/data and said anonymized code was intended for the camera-ready version. The paper reports single-run results without error bars. Its algorithm is concrete enough to adapt, but an official public implementation was not verified in this audit. [Official paper and checklist](https://papers.neurips.cc/paper_files/paper/2025/file/6460e378f24da3a79f20ac2640732a00-Paper-Conference.pdf).

The method needs per-epoch training-set measurements for both class-agnostic localization AP and GT-box-allocation classification AP, curve fitting for separate early-learning endpoints, and a teacher/student distillation phase with EMA. The paper explicitly notes that evaluating the entire training set every epoch adds substantial compute, and its experiments use MMDetection detectors (RetinaNet, FCOS, Faster R-CNN and GFL), not Ultralytics YOLO. Therefore a YOLO version would be an **ELDET-inspired adaptation**, not an exact reproduction, and requires a local metric/callback smoke before occupying a T4 slot.

**Updated gate:** do not launch ELDET by default immediately after a neutral 16.67 result. First use the existing training-only disagreement evidence and predeclared visual triage to identify whether annotation quality is a material failure mode; if enough examples can be reviewed consistently, compare the original vs reviewed training arm under identical initialization, schedule and locked validation. In parallel, the official [ObjectLab paper](https://dmlr.ai/assets/accepted-papers/112/CameraReady/objectlab_icml2023_lowerres.pdf) uses any trained detector to rank overlooked/mislocalized/swapped annotations for human review, and its authors provide the [Cleanlab implementation](https://github.com/cleanlab/cleanlab). Existing YOLO disagreement ranking is only an approximate queue, not a claim of running the full ObjectLab method. Keep all review and filtering confined to training data. Proceed to an ELDET-inspired smoke only if data review does not explain the errors and its two task-specific metrics can be implemented and benchmarked without excessive training overhead.

## Direct spacing/diastema paper found - 23 November 2026

Nebiaj et al. (2026), *Multi-Class Malocclusion Detection on Standardized Intraoral Photographs Using YOLOv11*, is directly relevant to visible spacing and diastema on routine oral photographs. The paper separates the targets: diastema is a distinct midline gap between the upper central incisors; spacing excludes midline diastema and describes absent contact with visible gingiva. Its box rules differ too: diastema boxes cover the upper central incisors, while spacing boxes cover the gap plus the two adjacent teeth. It reports held-out AP50 of 97.9% for diastema and 91.0% for spacing on standardized views. These are study-specific numbers and cannot be directly compared to this project's broad single-class `gap_or_spacing` metric.

This is a strong **label-protocol and benchmark-design reference**, but not a public training dataset: the authors say institutional rules prevent public release, although data may be available from the corresponding author on reasonable request. No code repository is listed in the availability statement. Practical implication: retain the locked project evaluation; only split diastema from non-midline spacing in train data when the source view and annotation can be mapped consistently. Otherwise keep the current broad target and interpret the external source as a domain-addition experiment.

Primary source: [open-access article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12839579/), including the annotation definitions, data availability statement and per-class metrics.

## Stronger methodological direction from recent spacing studies - 23 November 2026

SciSpace screening surfaced two recent studies that move from drawing a broad gap box toward measuring arch space from tooth geometry:

| Study | Pipeline and reported result | What transfers / what does not |
|---|---|---|
| Hatoum et al., 2026, *Maxillary Crowding and Spacing* | YOLOv8-Pose detects/segments teeth and tooth points in maxillary occlusal photos; TSALD is computed and compared with digital cast measurements. Reported 90% of 300 test cases were within 2 mm; spacing agreement ICC 0.920. Development used 832 images. | Strong direct method precedent for tooth-point geometry and a more clinically interpretable continuous/ordinal spacing outcome. It is not a bounding-box AP result, is maxilla-only, had no exact-zero controls, and the cohort is not public. [PubMed record](https://pubmed.ncbi.nlm.nih.gov/41483405/) · [SciSpace record](https://scispace.com/papers/maxillary-crowding-and-spacing-validation-of-an-artificial-ojxcug8vtbvp) |
| Abtahi et al., 2026, *Available Space Analysis* | Two-stage YOLOv8 tooth-arch segmentation plus SAM landmark detection and pixel-to-mm scaling on 1,428 maxillary/mandibular occlusal photos; reported ICC 0.89/0.93 and MAE 2.10/1.82 mm. | Supports an anatomy-first geometry pipeline, not a drop-in detector improvement. It assumes high-quality occlusal views and needs tooth/landmark supervision; it changes the endpoint from box AP to measurement agreement. [Full article](https://apospublications.com/designing-and-developing-a-two-stage-artificial-intelligence-model-for-available-space-analysis-in-the-dental-arch-a-comparison-with-manual-analysis/) · [SciSpace record](https://scispace.com/papers/designing-and-developing-a-two-stage-artificial-intelligence-evygo66ii1k5) |

**Decision for this project:** first collect the already-submitted matched source-addition and sliced-training runs; keep their fixed box task and validation untouched. If neither produces a reproducible gain, do not pretend a TSALD metric is an AP50 improvement. Treat tooth-point/arch-space analysis as a separate method track with its own labels and agreement metrics (MAE/ICC), contingent on acquiring compatible occlusal annotations. For the current AP50 objective, the most direct next step remains auditing an exact-label source such as DentalMate v3 or `clinical_photos_final_v8` and only then testing a predeclared train-only data revision.
