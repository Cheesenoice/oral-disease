# Evaluating Scale-Calibrated Box Regression for Dental Spacing Detection in Intraoral Photographs

DentalSelfie Research Team
Posts and Telecommunications Institute of Technology, Ho Chi Minh City, Vietnam
Supervisor review draft · Author order and affiliations to be confirmed

**Abstract—** Visible interdental gaps occupy a small fraction of many dental photographs. We evaluated whether a training-calibrated normalized Wasserstein distance (NWD) term improves gap localization under a matched one-stage detector setup. The two YOLO26s arms shared anatomy-transfer initialization, training images, seed, augmentation, assignment and evaluation. The control used native complete intersection over union (CIoU). The second arm blended CIoU and NWD with equal weights. On 477 development-validation photographs, the hybrid increased AP50 from 57.09% to 60.68%, AP50–95 from 22.42% to 24.29%, and recall at the evaluator-selected operating point from 53.02% to 59.53%. A separate train-only context-crop arm reached 62.29% AP50, while recall fell to 57.67% at its evaluator-selected operating point and exceeded the prespecified recall-loss allowance. Results describe this source and training protocol. The single-seed design, differing stopping epochs and reused development validation limit inference about stability on new patients.

**Index Terms—** Bounding box regression, dental spacing, intraoral photography, object detection, Wasserstein distance.

## I. Introduction

Gap localization in an RGB photograph asks where a visible opening between teeth appears in the image. A box detection could support visual review in the DentalSelfie prototype. Variability in framing and acquisition makes this difficult. On our development-validation split, the median target box width is 2.44% of the image width, about 16 pixels at a 640-pixel detector input. Errors of a few pixels can therefore have substantial effects on overlap.

The study evaluates two design decisions. The first concerns replacing half of the box-overlap loss with a distance term while retaining the underlying detector and training protocol. The second concerns selecting a model when adding external context crops improves AP at the cost of recall. We report the changes on the same validation images and document the decision under a fixed recall allowance.

This setting creates two separate evaluation problems. A ranking metric asks whether the detector orders correct boxes ahead of competing predictions over a range of score thresholds. A deployment decision also needs to consider how often annotated targets are missed at a given operating point. We therefore report AP together with precision and recall. The study uses a development-validation protocol and reports the implementation details needed to repeat the comparison.

The scope is visible localization in individual photographs. Box coordinates describe the location and extent of the source annotation. They do not encode millimeters of separation, clinical severity, treatment need, or any diagnosis based on the patient's broader orthodontic record. This matters when interpreting the bounding box output from unconstrained imagery.

## II. Related Work

YOLO-based work on standardized intraoral photography has reported class-specific localization for both diastema and spacing [1]. That study uses acquisition views and categories defined through a different annotation protocol. Our endpoint is localization of the broader source-defined gap_or_spacing class, under a mixed-view dataset. The studies use distinct cohorts and label definitions.

Complete IoU incorporates overlap, center distance and aspect ratio [2]. NWD represents boxes as Gaussian distributions and provides a distance-based similarity for tiny object detection [3]. This is relevant when the target is narrow and small coordinate offsets change overlap substantially. We adopt the distance in regression, using its scale estimated from training box dimensions. Task-aligned assignment stays fixed throughout the primary comparison.

### A. Geometry of narrow targets

For two equal-width boxes with perfect alignment in the vertical direction and horizontal separation d, their IoU is (w − d)/(w + d) when 0 ≤ d < w. Once d reaches w their horizontal overlap disappears. With d = 4 pixels, a 16-pixel-wide box has IoU 0.60 and an 8-pixel-wide box has IoU about 0.33. These are illustrative calculations. Real cases also vary in vertical alignment and estimated dimensions.

CIoU can still penalize differences in center and aspect ratio when overlap vanishes. The empirical question is whether blending that regression term with NWD, which rescales distance using a training-derived constant, changes the resulting detector. The same loss weight is used for all positive assignments. We did not sweep weights or scales in this comparison.

## III. Materials and Methods

### A. Dataset and evaluation views

The project used the DentalSelfie Visible Alignment v2 dataset [4], derived from the published Roboflow Dental project. The original prepared train split contained 15,034 images. Four train frames flagged as overlapping validation frames were excluded, producing 15,030 training images with 8,223 target boxes. The primary validation retained all 477 images, including 150 annotated positive images and 215 boxes. A 473-image sensitivity view omits four affected validation frames. Filename and image overlap checks operate at image or group level. Patient identifiers were unavailable for confirming independence.

The one-class task uses the source gap_or_spacing boxes. This broad annotation class can include gaps beyond the midline. Images without this annotation can include other findings and incompletely labeled gaps. Validation membership remained fixed between arms. Archived runs did not open the held-out source test.

The train and validation exports have a nominal 512 × 512 pixel image size. This export size does not imply that each visible gap occupies a similar area. The audited median validation box area is 0.064% of image area. The source includes photographs with different framing conventions. When the mouth occupies less of the whole frame, the same target may reach the detector at a much smaller scale.

Exact-image hashes identify the archive bytes. The preparation manifest also records label hashes and stable sample identifiers. The experiment excluded known train frames involved in overlap checks and retained the full validation view for the primary analysis. The reduced view omits the four corresponding validation frames to assess the contribution of those cases. This procedure addresses documented overlap, while remaining unverified for unknown repeated patients or visual near-duplicates that escaped review.

[[DATA_TABLE]]

### B. Matched loss intervention

Both arms start from a COCO-pretrained YOLO26s state with 468 compatible tensors transferred from an FDI 11/21 tooth-mask model. The notebook transfers only tensors before the detector head and verifies that the copied tensors cover at least 90% of the corresponding values by element count. The archived notebook records the reconstruction and the initialization hash [5]. Fig. 1 illustrates the two arms.

[[FIG1]]

For a predicted box and its assigned reference, let Δx and Δy denote center differences and Δw and Δh denote dimension differences in input pixels. The implemented distance and per-pair NWD penalty are

D = √(Δx² + Δy² + (Δw² + Δh²)/4 + ε),     (1)

L_NWD = 1 − exp(−D/C),     (2)

where ε = 10⁻⁹ and C = 17.7878 pixels. The scale is the median of √(wh) over the 8,223 train boxes after conversion to the 640-pixel input scale. The notebook weights the penalties by the assigned target scores and divides the sum by the total target score. The hybrid overlap term averages the CIoU loss and this weighted NWD loss. The class loss, native L1 term and assignment remain fixed.

Both arms used seed 42, 640-pixel input, batch 16 and AdamW with initial learning rate 0.001 and weight decay 0.0005. The schedule allowed up to 60 epochs with patience 10. The detector used mosaic probability 0.5, with mosaic disabled for the final ten scheduled epochs. The corresponding best checkpoints produced the recorded validation metrics. One Tesla T4 ran each arm.

### C. Implementation checks

The input-pixel conversion uses each assigned prediction location's stride before comparing center and dimension coordinates. Consequently, one common scale C applies to boxes from different feature resolutions. The Gaussian distance penalizes differences in width and height using the half-dimensions. As D grows relative to C, the exponential similarity decreases smoothly. This construction combines information from the two regression terms under one assignment rule.

The implementation uses the same empty-foreground behavior as the base loss and retains the native auxiliary L1 term. The foreground score normalizer matches the base regression weighting. The training comparison therefore evaluates a change inside the box loss. It does not evaluate a new detection head or an alternative label-assignment algorithm.

### D. Context-crop extension

Notebook 16.70 starts a separate two-arm comparison between a project-only hybrid control and a hybrid with additional GHQWDO training images [6]. The two arms share one initialization within that run. The project-only control reproduces the numerical results of the 16.64 hybrid on both views. The serialized initialization and best-checkpoint hashes differ between notebooks, so the controls have separate artifact provenance. A target-centered 320 × 320 crop was placed on a 640 × 640 canvas at native scale. Box coordinates were translated. Partial-target crops and reviewed duplicates were removed. Of 572 initial source records, 13 crops were excluded for partial targets and 23 for confirmed duplicate crop copies. The duplicate review combined perceptual hash candidates with aligned visual evidence. The resulting crop set is train-only. The 477 primary validation images retain their original field of view. Crop construction therefore changes the training distribution, while evaluation retains the input conditions of the reference detector.

The final addition contained 536 crops with 662 boxes. The crop arm used 15,566 images and 8,885 target boxes in total. This arm combines new training data with different framing. The comparison describes the observed change under that combined intervention for this run.

### E. Endpoints and model selection

The archived Ultralytics evaluator reported AP at IoU 0.50 and AP averaged over IoU 0.50 to 0.95 in 0.05 increments. The detector has one class, so the evaluator's reported mAP equals AP for this class. Ultralytics 8.4.183 reports precision and recall at the confidence index that maximizes its smoothed F1 curve. Because that index is selected for each arm, the reported values can correspond to different confidence thresholds. The context-crop protocol required at least a 1.0-point increase in primary AP50, stable or improved AP50–95 on both views, and a recall decline of at most 1.5 points. This development-stage gate compares archived evaluator summaries. A fixed-threshold deployment decision would need separate calibration.

## IV. Results

[[TABLE]]

The hybrid increased AP50 by 3.59 percentage points and AP50–95 by 1.87 points on the primary view. Recall increased by 6.51 points, while precision changed by 0.20 points. The nested 473-image view yielded similar differences. 

[[FIG2]]

Relative to its own project-only control, the context-crop arm increased precision by 4.48 points and AP50 by 1.62 points. Deltas are calculated before rounding the displayed metrics. Recall decreased by 1.86 points, exceeding the allowance by 0.36 points. The project therefore selected the hybrid trained with project data alone. The sensitivity view agreed with the selection decision: the context arm's AP50 rose from 60.33% to 62.11%, and recall fell from 59.62% to 57.75%.

### A. Training trajectories

[[CURVES]]

The archived training histories provide one trajectory per arm. Each trajectory reflects that arm's own optimizer updates and stopping outcome. The table reports the separate saved-checkpoint evaluation. It should be read alongside the trajectories because an AP value at an intermediate epoch measures a different model state. The curves cannot quantify seed-to-seed variation.

### B. Matched prediction audit

For this diagnostic, we used the first 40 annotation-positive validation entries in ascending stable sample-ID order. We verified the image bytes and remapped label bytes against the locked manifest. We regenerated predictions from the two hash-verified notebook 16.64 checkpoints on the full images using Ultralytics 8.4.183, input size 640 and confidence 0.25. Both saved models used the non-end-to-end prediction path in the local runtime. We used an IoU threshold of 0.70 for non-maximum suppression and IoU ≥ 0.50 between prediction and annotation to define a match. The fixed display threshold is separate from the archived validation evaluator's operating point.

We selected the first case with one annotated target in each of three outcome categories. The three rows in Fig. 5 show a target matched only by the hybrid, a target matched only by the control and a target missed by both. The hybrid-only match had IoU 0.814 and confidence 0.592. The control-only match had IoU 0.756 and confidence 0.264. For display, we identically cropped the three panels in each row around the annotation. The examples illustrate failure diversity. They provide no estimate of how frequently each event occurs in the cohort.

Of the 40 entries, 30 had exactly one annotated target and qualified for figure selection. Within these 30 cases, both models matched the target on 16 images, the hybrid alone matched on three, the control alone matched on one, and both missed on ten. These counts describe an ordered, annotation-positive subset with exactly one box. Interpret these counts within the positive, single-target subset. The archived 477-image evaluator separately captures false positives and recall. The cases have no patient-level sampling design.

The comparison uses identical display coordinates for reference and model outputs. Confidence is reported as emitted by each model at the chosen settings. No confidence recalibration or model-specific threshold was applied. Boxes outside the displayed crops are omitted from the figure. Outcome categories were determined in original image coordinates before cropping. Exact labels, predicted boxes, image hashes and crop coordinates for displayed cases are saved for inspection.

[[QUAL_PAGE]]

## V. Discussion

The observed result is consistent with the hypothesis that a distance penalty can aid regression of narrow regions. The experiment measured aggregate AP and recall. It provides no size-stratified evidence that the smallest boxes account for the gain. Both arms used the same training policy, but stopped after 36 and 59 epochs, respectively. A fixed-duration comparison and paired seed repeats would help distinguish learning dynamics from sensitivity to this particular run.

Higher AP and lower reported recall can coexist because AP integrates a ranking over operating points. The crop result shows why reporting the operating-point metrics matters when selecting a checkpoint for a visual review workflow. A separate comparison of external originals and crops of the identical source images would be needed to estimate the effect of framing itself.

The paired examples highlight the practical significance of retaining an adverse case. The hybrid can recover some annotated targets that the control misses, and the control can still match some targets the hybrid misses. A visible annotation with no accepted output at the configured score threshold may represent low confidence, inaccurate localization or both. Aggregate recall varies with operating-point selection.

The 477-image set was reused during model development and the 473-image view is nested. Annotation completeness and patient independence could not be verified. The measured results concern the source label and available views. They do not provide a clinical diagnosis, estimates of phone-photo generalization, or performance under patient-independent sampling. 

### A. What the paired design controls

Shared architecture and initialization reduce differences caused by model capacity or starting representations. Identical train and validation membership removes a major source of comparison ambiguity. These controls allow interpretation of the results as an observed difference between two training recipes applied to the specified data. The checkpoint selection procedure and resulting training lengths are part of those recipes. Separate checkpoint selection under the same policy can legitimately yield different stopping epochs, while leaving the equal-update causal question open.

A subsequent matched-duration experiment should specify the evaluation epoch before training and run both arms on multiple shared seeds. Recording per-image predictions for each seed would enable a paired uncertainty analysis with the same resampled units for both arms. If identifiers remain unavailable, resampling image groups estimates uncertainty over those groups. It does not establish independence among patients.

### B. Threshold choice and intended use

Comparing models at their individually selected maximum-F1 points gives each model a summary of the precision–recall tradeoff on development validation. It leaves open which model performs best at a shared threshold, at equal precision or at an agreed false-positive budget. Before using the detector to mark photographs for review, a protocol could define the desired precision or recall operating point, calibrate it on development images, then freeze it for evaluation on an independent set. The three figure examples show predictions at confidence 0.25 for illustration. They are separate from those model-specific operating points.

[[COLUMN]]

The observed ranking gains are modest relative to the remaining localization errors. The hybrid attained 24.29% AP averaged over thresholds from 0.50 to 0.95. Placement becomes harder to credit as the overlap requirement tightens. This distinction matters in an interface that displays regions for visual review. Correct category output can still leave a poorly aligned box. The paper therefore reports AP50 and AP50–95 throughout.

### C. What the validation supports

The 477-image result is a fixed evaluation within the project, and the companion 473-image comparison changes only four validation frames. Agreement in direction is a local robustness observation. Broader replication requires fresh data covering capture angles, device variations and unlabeled or ambiguous gaps. A useful annotation protocol would specify the expected box boundary, examples of excluded openings and how occlusion or partial visibility is recorded. Multiple readers could adjudicate ambiguous cases before models are evaluated.

Spacing localization may eventually support a mobile capture workflow. Such a workflow also requires evaluating camera handling, latency and the effect of cropping or resizing in the app. This study measures offline predictions and archived source-validation results. Its numbers do not characterize handset latency or clinical benefit.

### D. Evaluation priorities for a follow-up

A follow-up can address two separate sources of uncertainty. First, compare the losses at a prespecified epoch across several paired seeds and report per-seed AP changes. Stratify by annotated box width at the 640-pixel input scale to test whether the improvement is concentrated in the narrowest gaps. Second, freeze the detection threshold before processing an independent, annotated photo set. Record precision, recall and false positives per image at that threshold alongside AP50 and AP50–95. With verified patient IDs, split and resample by patient. These measurements would help assess repeatability and performance under a fixed review setting.

[[FINAL_PAGE]]

## VI. Conclusion

Mixing native CIoU with train-calibrated NWD yielded higher AP and recall on the locked spacing validation view in this paired run. An external context-crop extension yielded higher AP and missed the recall criterion. The archived hybrid result provides a reference for paired seed repeats and evaluation on independently annotated photographs.

### Reproducibility

The main comparison uses Kaggle notebook 16.64, version 2 [5]. Notebook 16.70, version 1, contains the crop comparison [6]. The project records the manifest, source hashes, model initialization and checkpoint hashes with the collected result files. Supplementary evidence in the repository maps the values in Table II to their versioned outputs.

### Artifact workflow

A reproduction should retrieve the versioned outputs for both notebooks. First verify the SHA-256 of the prepared manifest and attach the matching dataset revision. Then assemble the one-class view, confirm the train exclusions and rebuild the shared initialization. Rerun the two arms with the archived training and evaluation settings. The stored results can also be traced without retraining by validating the checkpoint hashes and inspecting the versioned comparison JSON. A repeat under another environment may yield numerical differences, so record the evaluator version and hardware alongside the metrics.

### Reproduction record

[[ARTIFACT_TABLE]]

[[COLUMN]]

The minimum replay consists of checking the data and model hashes, opening the exact archived notebook versions and evaluating the four individual checkpoints against the corresponding validation view. Notebook 16.64 defines the loss and its scale. Notebook 16.70 defines crop construction, duplicate exclusion and the selection rule. Keep each result tied to its originating checkpoint even where the summary values coincide. The repository includes a script that recomputes the reported table values directly from the two archived comparison files.

### Dataset attribution

The visual examples are cropped and annotated adaptations from Okasha's Dental dataset, version 1, listed as CC BY 4.0 in the source archive metadata [7]. Images are displayed as tooth-area crops. The sample IDs and transformed coordinates are recorded in a companion receipt.

## References

[1] A. Nebiaj, M. Mühling, B. Freisleben, and B. Sayahpour, “Multi-Class Malocclusion Detection on Standardized Intraoral Photographs Using YOLOv11,” Dent. J., vol. 14, no. 1, art. 60, 2026. doi: 10.3390/dj14010060.

[2] Z. Zheng, P. Wang, W. Liu, J. Li, R. Ye, and D. Ren, “Distance-IoU Loss: Faster and Better Learning for Bounding Box Regression,” Proc. AAAI, vol. 34, no. 7, pp. 12993–13000, 2020. https://doi.org/10.1609/aaai.v34i07.6999

[3] J. Wang, C. Xu, W. Yang, and L. Yu, “A Normalized Gaussian Wasserstein Distance for Tiny Object Detection,” arXiv:2110.13389, ver. 2, 2022. https://arxiv.org/abs/2110.13389

[4] DentalSelfie, “DentalSelfie Visible Alignment v2,” Kaggle. https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-visible-alignment-v2

[5] DentalSelfie, “DS Spacing CIoU NWD Ablation,” Kaggle, ver. 2. https://www.kaggle.com/code/hngphc73/ds-spacing-ciou-nwd-ablation

[6] DentalSelfie, “DS Spacing Context Crop Ablation,” Kaggle, ver. 1. https://www.kaggle.com/code/hngphc73/ds-spacing-context-crop-ablation

[7] Okasha, “Dental,” Roboflow Universe, ver. 1, CC BY 4.0. https://universe.roboflow.com/okasha/dental-ktzqf




