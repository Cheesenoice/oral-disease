# Crowding and spacing method decision - 20 November 2026

## Decision

The current crowding candidate is a paper-motivated YOLO11m recipe on the unchanged GigiKita train/validation split. The paper's data are private, so its reported AP is a research reference only; this project will not claim to reproduce its result. Notebook 16.41 was submitted as public Kaggle v1 on 21 November and is running.

## Closest high-performing detection study

Nebiaj et al. report YOLOv11 results on 5,854 standardized intraoral photographs and 15 malocclusion classes. On their held-out image set, class AP50 is 90.1% for crowding (133 images, 545 boxes) and 91.0% for spacing (66 images, 156 boxes). Their operational box rule marks the affected tooth and its two neighbors for crowding, and the gap plus its two adjacent teeth for spacing. They retained 1,220 background images. Their training used COCO-pretrained YOLOv11m, 960 px, 100 epochs, AdamW, batch 16, RandAugment, random erasing, mosaic and color/geometric augmentation.

The study says the dataset is stratified into train and test images, but does not state a patient-level split in the paper. Its data statement says images are not public under institutional rules and may be requested from the corresponding author. Thus its high class APs cannot be independently reproduced from the released artifact here and are not a target that can be guaranteed on GigiKita.

## Transferability to our data

| Component | Paper | This experiment | What it can tell us |
|---|---|---|---|
| Task | 15 standardized malocclusion classes | One source-defined `crowded` class | Same broad concept, different label convention and class complexity |
| Images | Five standard clinical views | Existing GigiKita source photos | Domain and capture differences remain |
| Split | 5,364 train / 490 test; patient grouping not reported | Locked 5,516 train / 1,357 validation; test unopened | No cross-paper metric equivalence |
| Model recipe | COCO YOLOv11m, 960 px, up to 100 epochs, AdamW and strong augmentation | Same principal model/resolution/training-budget block and RandAugment, evaluated with the pinned local release | Tests transfer of the recipe block, not exact reproduction |
| Primary output | AP50 on study data | mAP50 and mAP50-95 on full GigiKita validation | A matched within-project comparison only |

The local comparison reference is the completed YOLO26s seed-42 run: matched mAP50 68.75%, mAP50-95 31.33% on the full 1,357-image validation. Notebook 16.41 evaluates both models under the same runtime at 640 and 960 px. The 640 px result is the primary architecture/recipe comparison; 960 px is reported as an inference-resolution sensitivity. The declared useful next-stage target is 72% mAP50 with mAP50-95 no lower than 31.33%; 80% remains aspirational.

## Local target-box audit

Recomputed normalized box area from all rows in the retained 6,873-image manifest and verified each label count against the manifest; source test files were not opened. Median target-box area is 4.739% of the image in train and 4.609% in validation. The 10th-90th percentile is 2.59%-8.93% for train and 2.59%-8.89% for validation; only 0.05% and 0.18% of boxes respectively occupy under 1% of the image. Therefore, the data do not show that most crowding boxes are tiny; increasing resolution alone has no strong size-distribution justification. The 960-pixel arm is retained as one component of the paper-motivated recipe block and is separately evaluated against 640-pixel inference.

A deterministic visual spot-check of 12 positive examples (six each from source train and source validation) shows the source annotations may mark either individual teeth or a wider multi-tooth area in different frames. This is a small illustrative sample, not an estimate of annotation error or an orthodontic review. It confirms the paper's bounding-box protocol is not assumed identical to GigiKita.

## New direct crowding/spacing method found - 21 November

Hatoum et al. (online 3 January 2026) use a YOLOv8 Pose model on maxillary occlusal photos to segment teeth and locate tooth points, then calculate tooth-size/arch-length discrepancy (TSALD). The abstract reports 90% of 300 test cases within 2 mm of the manual result, with ICC 0.948 for crowding and 0.920 for spacing. The study is a strong method reference for a future landmark/measurement branch, but its 90% is not box mAP or detector accuracy. It uses a different output, maxillary occlusal capture, scans/manual space analysis as reference, and a single-center orthodontic cohort. The abstract does not provide a public data/model link; release status is unverified. This cannot be reproduced from our current box-only annotations without tooth-point/measurement labels. Do not present it as a result of the current detector.

Potential later method if the current experiments show insufficient gain: annotated tooth landmarks -> YOLO Pose -> geometric TSALD/crowding/spacing, evaluated against independently measured orthodontic references. This requires a new annotation protocol and a suitable validation cohort; it is not a small configuration adjustment and should not be mixed into the current mAP comparison.

## Other methods and why they are not the immediate detector experiment

- Hertig et al. (2025) train a CNN to segment teeth, detect anatomical contact points and estimate their displacements, then compare estimated Little Irregularity Index values against intraoral scans. On 125 patients, reported ICC is 0.900 with 0.36 mm MAD for anterior crowding and ICC 0.930 with 0.74 mm MAD for the index. This is a promising quantitative method, but requires matched scan/photo annotations and targets measurement, not box mAP. It is not directly trainable from our current box labels.
- DCC-Net (2026) combines tooth instance segmentation, ROI extraction and crown centroids to classify five measured crowding categories. Its internal/external classification F1 is around 0.70, so it is a different output from our box detector and does not support an expectation of 80% box AP.
- OMNI is a public multiview dataset with 4,166 images and dentist annotations, but its `tooth misalignment` category combines crowding, spacing and other malpositions. The repository page does not specify a data license. Do not upload it to Kaggle or train on it until reuse terms and the label mapping are confirmed. Its published multi-class detection baselines also do not report a clean standalone crowding/spacing result.

## Execution state

Notebook 16.41 is submitted as public Kaggle `trihuynhviprovcl/ds-crowding-paper-recipe-yolo11m/1` and reports RUNNING. It verifies the locked manifest, includes source-negative training examples, keeps the source test unopened, trains the recipe block for up to 100 epochs with `patience=100`, and writes resolved arguments, metrics, checkpoint hash and validation overlays. A nine-hour training-cell guard stays below Kaggle's 12-hour session limit. The rough wall-time estimate is about nine hours: the existing YOLO11m 640 px run took 1.492 hours for 37 epochs, and YOLO11s at 960 px took 1.536 hours for 37 epochs on T4 x2; scaling the larger model to 960 is an estimate, not a measured runtime. Local notebook cells compile. No 16.41 metric exists yet.

Notebook 16.40 is submitted as public Kaggle `trihuynhviprovcl/ds-spacing-clean-train-yolo26s/1` and reports RUNNING. It retrains after removing four visually adjudicated train-side near-duplicates, with per-manifest-row image symlinks, verified hashes and asserts that the excluded frames are absent. This clean training attempt uses the same fixed 477-image validation; it is not an independent test. The two T4 x2 sessions run in parallel. Their current logs are empty while RUNNING, so training progress and GPU visibility are not yet verified.

## Sources

- Nebiaj et al. (2026), [Multi-Class Malocclusion Detection on Standardized Intraoral Photographs Using YOLOv11](https://www.mdpi.com/2304-6767/14/1/60). The paper reports 90.1% AP50 crowding and 91.0% AP50 spacing, but its data are not publicly available.
- Hatoum et al. (2026), [Maxillary crowding and spacing: validation of an artificial intelligence model vs. digitally assisted human observer](https://pubmed.ncbi.nlm.nih.gov/41483405/). Its measurement-agreement metrics are not directly comparable to detection AP.
- Hertig et al. (2025), [Quantitative tooth crowding analysis in occlusal intra-oral photographs using a convolutional neural network](https://academic.oup.com/ejo/article/47/3/cjaf025/8139825).
- Zhang et al. (2026), [Dental Crowding Categorization Network (DCC-Net)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12849715/).
- Xue et al. (2025), [OMNI dataset and baselines](https://arxiv.org/abs/2505.15637); [official repository](https://github.com/RoundFaceJ/OMNI).
- SciSpace searches were used to locate crowding/spacing papers and then checked against publisher, PubMed and official dataset pages. Consensus was not available as an enabled tool in this session.
