# SECOND PROGRESS REPORT
## Graduation Thesis

## ACKNOWLEDGEMENTS

We thank our supervisor Nguyen Minh Tuan, Ph.D., the dataset creators and the open-source research community for supporting this work. The project team performed the research and prototype development described in this report.

## LIST OF FIGURES AND DIAGRAMS

1. Figure 1.1. Research workflow.
2. Figure 2.1. Original data partitions.
3. Figure 2.2. Bounding box and extracted gingival region.
4. Figure 3.1. Source-validation detector results.
5. Figure 4.1. Caries detector predictions on a source image.
6. Figure 4.2. Offline application workflow.

## LIST OF TABLES

1. Table P.1. Team work plan.
2. Table 2.1. Data sources and research roles.
3. Table 3.1. Experimental progression.
4. Table 4.1. Validation results and study populations.
5. Table 4.2. Selected experiments and notebook roles.

## ABBREVIATIONS

| Term | Meaning |
|---|---|
| AI | Artificial intelligence |
| AP | Average precision |
| CNN | Convolutional neural network |
| IoU | Intersection over union |
| mAP | Mean average precision |
| ONNX | Open Neural Network Exchange |
| ROI | Region of interest |
| T4 | NVIDIA Tesla T4 accelerator |

## TEAM WORK PLAN

The work was completed collaboratively. Existing records do not establish individual contributions by percentage.

**Table P.1. Team work plan.**

| Work package | Team status |
|---|---|
| Collect and audit annotated images | Completed for the reported experiments |
| Establish detector and ROI classifier baselines | Completed and compared |
| Investigate calculus, crowding and spacing | Completed experiments and documented limitations |
| Integrate five detectors in an Android prototype | Prototype implemented and exercised on emulator |
| Independent phone-image evaluation | Remaining work |

# INTRODUCTION

DentalSelfie investigates visual findings in photographs of teeth and gingiva. A patient selects dental health or smile alignment and captures or uploads a photograph. Separate object detectors identify visible regions and display bounding boxes for review. This report describes the research, the controlled comparisons and the current Android prototype through 29 November 2026.

The results are validation estimates for individual source datasets. Image views, labels, split construction and evaluator differ across tasks, so their numerical scores should not be compared as a common benchmark. Final patient-independent clinical performance and real-phone accuracy remain unmeasured.

## 1. RESEARCH SCOPE AND WORKFLOW

The team selected caries, visible gingival regions, calculus, crowding and spacing because the target can be expressed as a box in an oral image. Separate specialists reflect differences in source annotation. The three-class gingival appearance classifier is an exploratory crop-level study and has a different observation unit from full-image detection.

![Research workflow](figure/01_research_pipeline.png)
**Figure 1.1. Research workflow from data inspection to an offline prototype.**

The research pipeline examines original files and annotations, maps classes, groups repeated images, prepares split manifests and compares models on fixed validation data. Kaggle T4 GPUs supported training. Local scripts and notebooks document preparation, inference and analysis.

## 2. DATASETS AND IMAGE PREPARATION

**Table 2.1. Data sources and research roles.**

| Source | Research role | Important qualification |
|---|---|---|
| Zenodo 14827784 Dataset.zip | Visible caries detection | Grouped source split; independent patients not established |
| Mendeley 3253gj88rr v1 | Gingival boxes and appearance grades | Binary region and crop grading have different targets |
| Multi-class Oral Disease Detection Dataset | Calculus source and grouped benchmark | Repeated scenes required split review |
| GigiKita and screened FIPDZ | Crowding detector and train-only addition | Patient independence is not verified |
| Prepared gap_or_spacing and GHQWDO | Spacing localization and train-only context crops | Fixed 477-image primary validation was reused |

Annotations were read in their source formats and converted to consistent image and box coordinates. The team inspected overlays and recorded quarantines. Exact hashes, filename stems and visual similarity helped identify candidate repeated scenes. Where linked patient identifiers were unavailable, image groups were used as an approximation and no patient independence claim was made.

![Prepared source split](figure/supervisor_splits.png)
**Figure 2.1. Caries and gingival image membership in the original prepared split manifest. Reserved test images were not used for the reported validation comparisons.**

For calculus, an early 78.03% validation result led to inspection of repeated-looking scenes. Connected duplicate groups were reviewed and training members associated with validation groups were removed. The grouped full-image benchmark retained 350 training and 239 validation images. Close-up evaluation uses a separate crop view of 127 validation images. Source and view need to accompany every reported metric.

![Source box and crop](figure/02_bbox_crop.png)
**Figure 2.2. A source annotation defines a gingival region that can be extracted for a crop-level model.**

ROI preparation preserves the source split and extracts local and context views. Images are resized, augmented on training only and normalized for the classifier. Model inputs and detection boxes are transformed consistently. Some sources do not annotate every disease, so an absent cross-disease box is not assumed to be a confirmed negative.

## 3. MODELS AND EXPERIMENTAL METHOD

The caries baseline used pretrained YOLOv8n and a matched YOLO26n comparison. The team then examined clean and synthetically degraded validation images, and measured localization and operating-point errors. This established a source-domain baseline for later mobile feasibility work.

For gingival appearance, the sequence started with a small custom CNN and a manually implemented ResNet18 trained from scratch. ImageNet initialization, local/context fusion, ordinal targets, source-resolution crops, class-balanced cross-entropy and DINOv3 representations were compared. The best observed crop classifier achieved 57.40% macro-F1 and 69.11% accuracy. The minority no-visible category remained difficult, so this classification result was not promoted as a reliable clinical grade.

**Table 3.1. Experimental progression.**

| Task | Research change | Decision supported by the observation |
|---|---|---|
| Caries | YOLOv8n baseline to YOLO26n | Compare source validation and threshold-specific precision/recall |
| Gingiva | Scratch CNN and ResNet to transfer, context and class balancing | Retain crop classification as exploratory; localize visible regions separately |
| Calculus | Duplicate grouping and close-up detector development | Report crop and full-image validation separately |
| Crowding | GigiKita baseline plus screened train-only FIPDZ and multi-scale training | Compare on the same 1,357-image validation view |
| Spacing | CIoU–NWD localization and additional context crops | Consider AP improvement together with recall |

Detection average precision summarizes the precision–recall curve over confidence thresholds. mAP50 uses an IoU match threshold of 0.50. mAP50–95 averages AP over thresholds from 0.50 to 0.95. The stricter metric penalizes imprecise box boundaries more heavily. Classifier macro-F1 averages class F1 scores and should not be compared numerically to detector AP.

## 4. RESULTS AND ANDROID PROTOTYPE

**Table 4.1. Recorded source-validation results.**

| Task and model | Validation view | mAP50 | mAP50–95 |
|---|---|---:|---:|
| Caries YOLO26n | 327 full source images | 94.12% | 73.01% |
| Gingival-region YOLOv8n | 160 source images | 95.45% | 55.78% |
| Calculus YOLO26s extra-COCO | 127 close-up crops | 81.11% | 33.80% |
| Crowding YOLO26s + FIPDZ | 1,357 GigiKita images | 69.76% | 32.76% |
| Spacing YOLO26s + CIoU–NWD | 477 primary images | 60.68% | 24.29% |

![Detector results](figure/supervisor_detectors.png)
**Figure 3.1. Selected detector scores shown with their own validation views; datasets are not matched across tasks.**

The calculus close-up checkpoint reached 52.26% mAP50 on a secondary set of 26 full photographs. The small full-image sample and possible overlap between views limit generalization. The grouped 239-image full-image YOLOv8s reference scored 49.33% mAP50. These different protocols motivate careful camera framing and a future independent phone-image study.

Crowding multi-scale training produced a checkpoint used by the Android prototype. Its run receipt records 69.80% mAP50 and 32.92% mAP50–95 on the same 1,357-image primary view. The 70.01% OCCLSAL pilot result is a two-class mean on 38 occlusal images; crowding alone was 57.0% AP50. These are separate evaluation cohorts.

For spacing, adding train-only context crops increased mAP50 from 60.68% to 62.29%, while recall decreased from 59.53% to 57.67%. The 1.86-point reduction exceeded the prespecified 1.5-point limit. The CIoU–NWD checkpoint remained the research reference. The Android manifest must be consulted to distinguish the deployed checkpoint from subsequent candidates.

![Caries prediction](figure/06_caries_demo.png)
**Figure 4.1. Example source-image inference used to inspect caries detector localization.**

The ARM64 Android prototype groups five specialist ONNX models into dental-health and smile-alignment routes. It processes an image locally, presents detected regions and stores a local photo history. The research export receipt documents fixed-size FP32 graphs and parity comparisons on five approved demo photographs. An Android 15 emulator exercised both routes. The application remains a prototype and physical camera behavior, target-phone speed and independently labelled phone-domain accuracy remain open measurements.

![Offline workflow](figure/05_android.jpg)
**Figure 4.2. Offline Android inference routes and local review workflow.**

**Table 4.2. Selected notebooks and their roles.**

| Notebook | Purpose |
|---|---|
| 01, 02 and 02b | Source audit, preparation and Kaggle publication |
| 03 and 04 | YOLOv8n baseline and YOLO26n comparison |
| 05 and 6.1–6.3 | ROI construction and scratch/pretrained classifiers |
| 07–09 | Context, ordinal, resolution, imbalance and representation comparisons |
| 10.1–10.2 | Gingival error audit and caries full-image audit |
| Calculus 14.47 and 14.48 | Additional-source close-up detector comparisons |
| Alignment 16.42, 16.44 and 16.54 | Crowding train addition, evaluation and multi-scale study |
| Alignment 16.64 and 16.70 | Spacing localization-loss and context-crop comparisons |

## 5. CONCLUSIONS AND REMAINING WORK

The project assembled auditable datasets, trained and compared detector and classifier baselines, investigated data and localization changes, and integrated five specialist models in an Android prototype. Source-validation performance varies materially by target and input view. In particular, the calculus close-up result does not characterize general full-mouth performance, and gingival crop grading remains weak for the minority class.

Next, the team should freeze model selection and evaluation settings, collect a consented phone-photo sample, obtain appropriate reference annotations, and evaluate end-to-end performance and latency on the target device. The resulting evaluation should report uncertain or incomplete labels, view conditions and box-level failure modes. Existing notebook and dataset receipts support reproduction of the reported validation experiments.

## REFERENCES

1. Zenodo dataset 14827784, Dataset.zip, original caries source.
2. Mendeley Data, dataset 3253gj88rr, version 1, intraoral gingival images.
3. Project final metric selection and reproduction map, docs/FINAL_METRIC_SELECTION_2026-11-24.md.
4. Project training playbook, docs/TRAINING_PLAYBOOK.md.
5. Project calculus grouped results, docs/reports/calculus_grouped/RESULTS.md.
6. Project crowding and spacing experiment records, docs/reports/alignment/.
7. Android model manifest and ONNX export receipts, clinic-system/android-app/models/.
8. Project notebook register, report/06_notebook_register/README.md.
