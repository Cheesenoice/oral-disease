# ACKNOWLEDGEMENTS

The team thanked Mr. Nguyen Minh Tuan for guiding the research and completion of the DentalSelfie prototype.

# DECLARATION

The student team implemented the DentalSelfie project under the guidance of Dr. Nguyen Minh Tuan. The report clearly records the data sources, reference works and experimental records used to synthesize the Deliverable. The indicators are presented according to the respective data sets and protocols.

# LIST OF ABBREVIATIONS

|Abbreviation|Full term|Meaning in this report|
|---|---|---|
| AI | Artificial Intelligence |Artificial intelligence.|
| AP | Average Precision |Area under the precision-recall curve under the specified evaluation protocol.|
| CIoU | Complete Intersection over Union |Bounding-box regression loss accounting for overlap, center distance and aspect ratio.|
| CNN | Convolutional Neural Network |Neural network using convolutional layers.|
| FP32 | 32-bit Floating Point |32-bit floating-point representation.|
| INT8 | 8-bit Integer |8-bit integer representation.|
| IoU | Intersection over Union |Ratio of the intersection area to the union area.|
| mAP | Mean Average Precision |Mean AP across the specified classes or thresholds.|
| NWD | Normalized Wasserstein Distance |Normalized Wasserstein distance.|
| ONNX | Open Neural Network Exchange |Format for representing machine-learning models.|
| ROI | Region of Interest |Image region selected for analysis.|

# LIST OF TABLES

# LIST OF FIGURES AND DIAGRAMS

# TEAM WORK PLAN

| No. | Work item | Owner | Stage | Deliverable |
|---|---|---|---|---|
| 01 | Share image batches to audit sources, labels and duplicates. Normalize formats and lock grouped splits. | All three members | Data | Dataset and branch manifests |
| 02 | Cross-check labels, invalid boxes and evaluation sets. Reconcile logs, metrics and checkpoint hashes. | All three members | Verification | Experiment records and result checks |
| 03 | Prepare demo images, test both modes on the emulator and assemble the report. | All three members | Handover | App screenshots, thesis and demo script |
| 04 | Review frontal and occlusal views; normalize **crowding** and **spacing** labels; screen additional sources. | Huynh Huu Tri | Data | Images grouped by view and label |
| 05 | Train YOLO baselines for **crowding** and **spacing**. | Huynh Huu Tri | Baselines | Epoch logs and checkpoints |
| 06 | Compare FIPDZ additions, multiscale training, CIoU-NWD and context crops on fixed splits. | Huynh Huu Tri | Improvements and evaluation | AP and recall tables; checkpoint selection |
| 07 | Develop photo capture and import, camera switching, preview and screening-mode selection. | Huynh Huu Tri | Application | Image input workflow |
| 08 | Review **caries** and **calculus** boxes; prepare full-image and close-up views. | Nguyen Viet Anh | Data | Images and corresponding manifests |
| 09 | Train YOLO baselines for **caries** and **calculus**. | Nguyen Viet Anh | Baselines | Epoch logs and checkpoints |
| 10 | Compare YOLO26 and additional data. Analyze **caries** errors by threshold and **calculus** results by image view. | Nguyen Viet Anh | Improvements and evaluation | Error, AP and protocol-specific recall tables |
| 11 | Integrate offline ONNX inference, box-coordinate mapping and scan history. | Nguyen Viet Anh | Application | Box-overlay results and local records |
| 12 | Normalize **gingival-region** detection labels and create paired local and context ROI crops for classification. | Dinh Tri Tai | Data | Binary labels and split-aware ROI dataset |
| 13 | Train the **gingival-region** detector, custom CNN and ResNet18 configurations. | Dinh Tri Tai | Baselines | Epoch logs and checkpoints |
| 14 | Compare class balancing, context fusion and DINOv3. Analyze macro-F1 and minority-class recall. | Dinh Tri Tai | Improvements and evaluation | ROI-classifier and detector comparison |
| 15 | Develop consent-based case sharing, clinic intake and replies, and appointment exchange. | Dinh Tri Tai | Application | Patient and clinic workflow |

The reported project work was completed on 2 December 2026. Submission was on 11 December 2026. Independent phone-image accuracy and target-device measurements remain follow-up evaluation.

# INTRODUCTION

DentalSelfie studies localization of visible oral findings in photographs and presents the results in an offline Android application. The project covers five detection targets: caries, the source-labelled gingival region, calculus, dental crowding and tooth spacing.

The team tests the label and evaluation key set before comparing the model. The main experiments replace components such as architecture, training data, input resolution, or frame regression functions. The team retains unimproved cases because they help explain the final choice. The sample takes photos from the camera or library, runs appropriate models on the device, and displays the frame for users to review. The test room uses illustrative data and asks users for consent before sharing the photo.

# CHAPTER 1. OVERVIEW AND THEORETICAL FOUNDATIONS

## 1.1. Math and scope

The application receives one photo at each test. The dental health mode runs three caries detectors, calculus and gingival region. The aesthetic mode runs two crowding detectors and tooth spacing. The detectors are rated by label and source respectively.

![The process of research from photo and source labels to prototypes](en/figures/flowcharts/research.png)

## 1.2. Detect the object and locate the photo area

The detector predicts the frame and point of the target layer. When shrinking, magnifying or buffering the input image, the system allows transformation to bring the predicted box into the original image coordinate. YOLOv8n was the compact base model for the first experiments. YOLO26n was compared on the same prepared data.

The DTU incorporates the overlay, center distance, and edge ratio into the frame regression. Deviations of several pixels on the narrow tooth spacing frame can cause the IoU to decrease significantly.

## 1.3. Classify ROI and pre-learning characteristics

The ROI classification receives clipped images from the known region. The CNN comparison team constructed itself, ResNet18 randomly initiated and ResNet18 initiated with ImageNet to survey the impact of the architecture and the previously learned weightings.

![Residual column in the ResNet18 experiment](en/figures/flowcharts/residual.png)

Context testing combines regionally cutting with adjacent cells. The secondary loss mode exploits the relationship between the expression levels. With DINOv3, the experimental team holds the encoder fixed and only learns the classification first, then tries to update a parameter part. ROI measurements and full-photo detection have different assessment units.

## 1.4. Index and reading method Deliverable

The accuracy of the data is measured by the accuracy of the data. The accuracy of the data is measured by the accuracy of the data. The accuracy of the data is measured by the accuracy of the data.

The architecture and characteristic flow of the YOLO detector

The detector receives the RGB image tensor and returns a list of rectangular regions with scores. The extract features a gradual decrease in spatial resolution, increasing the ability to represent from the edges or local colors to shape structures over a wider area. The unified feature features information from the rough to the smooth level and combines information between ratios. The forecaster reads these maps to locate the region and calculate the layer point.

Table 1. The components to distinguish when reading a detector.
|The department.|Change the way you look.|Role in the project.|
|---|---|---|
|Letterbox and standardization.|The rectangle is the square tensor of the selected size.|Keep the photo ratios and save the coordinate conversion.|
| Backbone |He created a series of characteristic maps in many proportions.|Learn the lines, structure and context from the train.|
| Neck |Combine high and low resolution maps.|Support both small and wide-signed areas.|
|Head position and subdivision.|From character to box coordinates and target points.|Each detector assigns a label of the corresponding source.|
|Process the output.|Pointing, processing the matrix box according to the graph and mapping of the image.|Display the frame on the photo used during the test.|

One floor in proportion.The 640-pixel image has 80 positions in each direction.It has 160 positions per direction and keeps the grid smoother. This is why the P2 head test for small or narrow boxes. Raising from 640 to 960 increases the pixel count by 2.25 times, but the efficiency also depends on the original image detail, the quality of the label, the training plan and the inference device. So the group runs the parallel above the same split before choosing the configuration.

YOLOv8n and YOLO26n are used to survey two families of compact detectors on prepared data. Each subsequent branch has its own architecture and resource level. The changes in both model and library versions are interpreted as comparing two complete configurations. Only when the data, model assignment, train schedule, and evaluation are kept equivalent does the basis for the point change for a particular component exist.

Learn to transfer and observe units

The numerical weight before starting the extractor is characterized by a wider task. When the fine-tune detector, output and layer mapping approach are to match the task prepared. With ResNet18, a pair of objects maintains the architecture and changes the start method. With DINOv3, holding the encoder fixed or opening the last two blocks are two ways to limit the parametric updates range. Each method has its own over-matching costs and risks.

Based on the landscape image, the crop gingiva knows location and the close-up image calculus are three different observation units. The ability to classify well on the crop depends on whether the crop already contains the area to be viewed; if the first location fails, the back floor has no data to correct. The system verification therefore monitors the locational ability, the correctness of the labeling in the region and the ability to maintain coordination on the interface.

Read the YOLOv8 and YOLO26 configurations by floor.

The standard configuration of Ultralytics passes through the stride 2 layers, creating levels P1 to P5. Backbone YOLOv8 uses C2f blocks between the decreases in size and SPPF at the deep level. YOLO26 uses C3k2 in the backbone and the merger section, adding C2PSA after SPPF at the standard configuration. C2f and C3k2 organize branches and unify characteristics at the same ratio.

**Table 2. Track the path of the multi-percentage characteristic at the input 640.**
|The scale.|Size per dimension.|How to connect in standard configuration.|
|---|---:|---|
| P1 | 320 |Hit the first two strides.|
| P2 | 160 |The P2 variants use this extra level to detect.|
| P3 | 80 |Get the characteristics from the backbone and upsample branch P4; put it in the Detect head.|
| P4 | 40 |Combine with the P5 level upsample, then merge back from P3 to reduce the sample.|
| P5 | 20 |Deep backbone and branches down from P4; adding wide-ranging context.|

The head part of the standard configuration reads P3, P4 and P5.A smoother layer has more locations, increasing computation and memory flow.P2 comparisons in the calculus and tooth spacing branches instead of the detected initial configuration should be recorded as a separate experiment.Ultralytics configuration code is the original chart identification document.

# CHAPTER 2. DATA COLLECTION, EXPLORATION AND PREPARATION

Source and label structure

Table 1. Data source by mission
|The source.|Use the label.|The role.|
|---|---|---|
| Zenodo 14827784, Dataset.zip |The box of caries.|Source D1 for the full-screen detection experiment.|
|Mendeley 3253gj88rr, version one|gingival region and expression.|Source D2 for region detection and ROI classification.|
|Singh868 D3 and Oral Hygiene.|The calculus box.|Review the whole mouth area and close-up image.|
|GigiKita v1 and FIPDZ v1|Crowded area.|GigiKita is the main comparison.|
| Alignment v2 and GHQWDO v2|The tooth spacing box.|Dental is the evaluation base.|

The framework convention and the extent of label coverage vary between sources. The fact that one source does not label another state is not enough to consider the image to be a negative sample of that state.

## 2.2. Check the data and split lock

The team examines the pair of images, the mismatches, the matching images and close-up scenes. Hash files, original names and photo fingerprints are used to find the applicant. The conflicting label groups are handled according to the rules written in the prepared profile. Crop derives holds the split of the mother photo. The source test group is reserved.

![Data stream and group](en/figures/flowcharts/data_split.png)

![The number of photos stored and the data sets](figure/08_01_data_retention_and_splits.png)

Table 2. Number of samples according to manifest locked.
|Mission to the South.| split |He is.|The team.|The box.|
|---|---|---:|---:|---:|
| caries | Train | 1.522 | 887 | 4.651 |
| caries | Validation | 327 | 189 | 1.054 |
| caries |The test is private.| 326 | 188 | 952 |
| gingiva | Train | 747 | 747 | 8.969 |
| gingiva | Validation | 160 | 160 | 1.920 |
| gingiva |The test is private.| 160 | 160 | 1.920 |

The table uses the manifest of the original gingiva task. After moving from three expression levels to binary position, the valid positive box number changes. Seed 42 uses the group split. The directory name of the source data set may differ in the role of the image in the project manifest.

## 2.3. Frame geometry and image processing

The YOLO tag focuses on standardization and standardization size. With a wide W, high H image, the horizontal limit of the frame is W(cx − ) and W(cx + ), the vertical limit using H(cy − ) and H(cy + The position and the rounded back edge are saved to track the cut.

![Sources, quotes and ROI](figure/10_technical_01_bbox_crop.png)

![It's my mother and two ways to take the local, the context.](figure/11_technical_02_context.png)

A resolution check found the image had shrunk before the cut was lost. Notebook 08 extracted 10,889 ROI from the original image. The samples kept the same identifier and split, then were given an input size of 224×224 in the classification branch.

![Compare the same area from the prepared photo and the original photo](figure/12_technical_03_resolution.png)

Table 3 - Cash settlement by stage
|Step up.| training set | evaluation set |
|---|---|---|
|Change the size.|According to the input size of the model.|Same protocol as the fixed size.|
|Turn, turn and change colors.|Use the configuration of each experiment.|The deflection simulations are self-assessed.|
|Tensor and standardization.|Keep the RGB sequence, use the parameters to match the previous model.|Use the same formula.|

Calculus and close-up images

The original deliverable calculus reached 78.03% mAP50 but had a repetition between sets. Notebook 14.8 maintained validation and sorted train patterns connected with validation through the matrix group. After filtering, D3 had 350 train images with 3,022 frames and 239 validation images with 1,498 frames.

![The pairs of calculus images are put into the vascular process.](figure/15_candidate_pairs.png)

Dental crowding and tooth spacing

The GigiKita series has locked 5,516 train photos and 1,357 photo validations. The FIPDZ supplement consists of 267 photos and 451 frames that are included in the train.

![For example, the crowding zone notation in the FIPDZ](figure/16_crowded_teeth_fipdz_v1_train_overlay.jpg)

The tooth spacing source has 15,034 train photos and 477 validation photos. After sorting four train photos with parallel links, there are 15,030 train photos with 8,223 frames. The main validation has 150 positive photos and 215 frames. The central validation frame width is about 16 pixels at the input 640. The gap_or_spacing tag includes slots seen off the middle line.

![For example, the tooth spacing note box by source label](figure/17_dental_app_v8_spacing_train_focus.jpg)

From the source note to the photo can be trained

Notebook 01 checks formats and labels for example. Notebook 02 standardizes images, boxes and manifests. Notebook 02b stores printed data and code to Kaggle. Keeping source and manifests helps identify errors from the original file, standardization step, or data attached to the notebook.

The process of processing a picture includes identification and versioning, reading the source label, checking the number and coordinate field, drawing the overlay of some examples, comparing the matching group, recording the split and then saving the derivative. The operator checks the overlay of the label in vertical, horizontal, marginal boxes and in cases of multiple boxes. If the image changes direction, the coordinate of the box must follow the same transformation permit. A horizontal flicker requires transforming the entire center of the box; the image provides the crop classification set with no same geometric label rules as the picture landscape detector.

Table 4 - Check each layer of data
|The floor.|Conditions to be checked.|Evidence to track down.|
|---|---|---|
|The source.|True version, class name, format, number and hash when available.|Source logs and upload logs.|
|Get organized.|It's readable, the coordinates are finite, the box is square, the label is right.|Notebook 0102, coating, type reason.|
|The parasite group.|Absolute hash, original name, visual similarity and label contradiction.|Manifesto, a collection of cases to be examined.|
| split |Direct inheritance of the mother's name, not adjusting the evaluation set while selecting the method.|Split and SHA-256 versions.|
|It's been announced.|The notebook has the correct data set and version, and enough pictures and boxes.|02b and the check log.|

![The stream generates two ROI angles from the box on the photo.](en/figures/flowcharts/roi_inputs.png)

Create a pair of ROI and check the imbalance

With an annotation box, the photo locally holds the center area. The context photo expands the window to hold the color and surrounding texture, while also buffering the overhead portion of the photo. Two inputs use the same center label. The important condition is that each crop holds a link to the mother photo and the Deliverable checks. Notebook 05 gives birth to 8.969 ROI train and 1.920 ROI validation, two angles of view for each ROI. Notebook 08 extracts from the original photo but still locks the identifier and split for meaningful comparison.

![Distribution of sample by gingiva and split](../report/figure/02_gingival_class_support.png)

|The expression class is based on the source.| ROI train | ROI validation |The role of judgment.|
|---|---:|---:|---|
|No sign of the gun.| 210 | 49 |Rare class, easy to recall despite high overall accuracy.|
|A slight expression.| 3.829 | 932 |It's easy to get confused with clear borderline expression.|
|It's very clear.| 4.930 | 939 |The biggest support in the train.|

Crops on the same image are often correlated. When using a bootstrap to compare two models, the group samples the cluster of images and holds the predictive pair of the same observation. This preserves the known dependence on the data.

Increase image, tensor and standardize input

The ROI branch reads RGB, resize the channel to a fixed size and arrange the channel to C × H × W. Transfer the pixel value to the float by between 0 and 1 and then standardize each channel to the mean value and standard deviation of the previous configuration. With the Android detector, the transformation step uses RGB split 255 and letterbox as a manifest instead of ImageNet standardization.

![Illustrate the transformation of training photos in the ROI branch](../report/figure/technical_04_augmentation.png)

![Three RGB channels and post-standardization tensor distribution](../report/figure/technical_05_tensor.png)

The rotation, spin and change of brightness are used to survey the variability of the train set. The random variable on the validation will make the Deliverable change with time and create additional elements when comparing the method. The durability test creates a decreased image set determined from the same validation images, including blurring, darkening, and JPEG compression. It measures the simulated decreasing condition rather than the domain transfer from the real phone camera.

# CHAPTER 3. BASELINE MODELS AND EXPERIMENTAL PROTOCOL

## 3.1. Conversational design

Each comparison records the source, version, evaluation set, input image size, seed and weight selection method. When surveying a change, the remaining elements are kept fixed within the experimental range.

![Number of images in sets of caries and gingiva data](figure/18_supervisor_splits.png)

YOLOv8n and YOLO26n for caries

Notebooks 03 and 04 set the YOLOv8n and YOLO26n parallels. Notebook 10.2 re-evaluates the weight on 327 source images and versions that darken, blur and compress JPEG. YOLO26n tops AP on clean images. At fixed confidence 0.25, YOLOv8n matches more boxes.

**Table 1: Reviewed on 327 clean caries photos.*
|The pattern.| mAP50 | mAP50–95 |The number of joints above 1.054 is 0.25.|
|---|---:|---:|---:|
| YOLOv8n | 93,54% | 72,73% | 1.002 |
| YOLO26n | 94,12% | 73,01% | 906 |

![Resilience with photo decay and Deliverable at an operating threshold](figure/19_06_caries_robustness_and_operating_point.png)

![Prefer the source and predict caries from two weights](../progress_report_02/figure/06_caries_demo.png)

CNN and ResNet18 for the gingival region

CNN built itself using four 3×3 positive blocks with BatchNorm, ReLU, and max pooling. The channel numbers are 32, 64, 128, 256, respectively. After the final block, global average pooling yields 256 characteristics. The classifier uses a 0.25 dropout and three logits. With ResNet18, the first class uses 7×7 positive blocks with a stride 2.

Table 2. The base model on the ROI of gingiva.
| Notebook |The pattern.|The way to start.|Watch the game.|
|---|---|---|---|
| 6.1 |CNN built it itself.|It was a coincidence.|48.32% macro-F1. Recall class not expressed as 0.|
| 6.2 |ResNet18 is self-deploying.|It was a coincidence.| 55,42% macro-F1 |
| 6.3 | ResNet18 | ImageNet | 55,76% macro-F1 |

CNN achieved 71.61% accuracy even though the class recall did not express itself as 0. The macro-F1 difference of 0.34 points between the two ResNet18 versions was not enough to conclude that the startup configuration was better stable when measured on a seed and a validation set was reused.

CNN's self-built architecture and a step up in gravity

A 3×3 kernel looks at the neighborhood of each pixel. After integration, BatchNorm standardizes the statistical activation when learning and the ratio parameter, the deviation has been learned. ReLU holds the positive, while max pooling reduces the space size. After four blocks, adaptive global average pooling takes an average on each map to leave a number for each channel. The final linear layer has three logits.

**Table 3** Measure each block of CNN using the crop 224 x 224.**
|Location.|I'm going to handle it.|Get out of here.|
|---|---|---|
|Get in there.| Crop RGB | 3 × 224 × 224 |
|Block one.| Conv, BatchNorm, ReLU, max pool | 32 × 112 × 112 |
|Block two.|Same processing chain, increase the number of channels.| 64 × 56 × 56 |
|Block three.|Same chain of treatment.| 128 × 28 × 28 |
|Block four.|Same chain of treatment.| 256 × 14 × 14 |
| Pool |The average adapts to the whole space.|256 characteristics.|
|The top of the list.|Dropout and linear class.| 3 logit |

In a mini-batch, the forward calculates logit and loss from the label. Backpropagation calculates the function according to the parameters that can be learned and then the optimizer updates the parameters. The batch-by-batch iteration creates an epoch. In validation, the forward uses the existing weight and does not calculate the gradient.

![One train step from the tensor through the loss function to the weight update](en/figures/flowcharts/training_step.png)

Residual block and prototype design

If x is an input, the branch of statistics F(x), the branch of the shutter transmits x or projects x through the integers 1 × 1 when the channel number changes. The output uses ReLU over the total of the two branches. The shutter connects create additional transmission lines for information and gradient. The four stages of ResNet18 have two blocks per Stage, reducing the space size approximately 56 → 28 → 14 → 7.

Notebook 6.2 and 6.3 use the same architecture to consider the startup. Scratch uses random parameters. ImageNet loads the compatible weight and replaces the final prediction. Deliverable 55.42% and 55.76% macro-F1 show a difference of less than one point. With a repeated seed and validation, the team sees this as an observation of the protocol running.

## 3.6. Deliverable Kaggle v4 and test the durability of caries

**Table 4. Original deliverable detector from the T4×2 v4 training**
|The job.|The pattern.|The Epoch is over.| mAP50 | mAP50–95 |
|---|---|---:|---:|---:|
| caries | YOLOv8n | 21 | 93,55% | 72,85% |
| caries | YOLO26n | 21 | 94,16% | 73,20% |
|gingiva in the original branch.| YOLOv8n | 22 | 53,52% | 29,29% |
|gingiva in the original branch.| YOLO26n | 19 | 54,37% | 28,70% |

The table above uses the Kaggle training and evaluation Deliverable. The table below uses the checkpoint saved and re-checked on the local machine. Each time it holds 327 photos and 1,054 boxes. The decay rate includes 1.5 radius blur, 0.65 brightness, and JPEG quality 35.

**Table 5. Re-evaluate two detectors on variations of the same image.**
|Conditions| YOLOv8n mAP50 | YOLOv8n mAP50–95 | YOLO26n mAP50 | YOLO26n mAP50–95 |
|---|---:|---:|---:|---:|
|She's clean.| 93,54% | 72,73% | 94,12% | 73,01% |
|It's dark.| 93,45% | 72,13% | 93,74% | 72,69% |
|It's getting dark.| 93,26% | 72,17% | 94,09% | 71,90% |
|Printed JPEG| 93,37% | 72,30% | 93,91% | 72,98% |

At confidence 0.25 and the IoU 0.50, YOLO26n achieved 87.62% accuracy and recall 85.96%, YOLOv8n achieved 78.71% and 95.07%, respectively. The two models alternated between the number of report frames and the number of missing reference boxes. With YOLO26n, the dimming of the number of inserts from 906 to 845 although mAP50 was 93.74%.

# CHAPTER 4. MODEL IMPROVEMENTS BY LABEL

4.1. Classify the expression and position of the gingival region

Context tests and secondary loss functions have not yet produced a stable improvement over the observers. The ROI taken from the original image and cross-entropy balance class reached 57.40% macro-F1 and 69.11% accuracy over 1,920 crop. The probe held the encoder fixed on notebook 09.3 v3 for 50.08% with ResNet18 and 47.83% with DINOv3.

Notebook 05 generated 10,889 pairs of ROI, respectively 21,778 local and context images from train and validation. Of the 8,969 train samples, the three classes had 210, 3,829 and 4,930 ROI. Of the 1,920 validation samples, the numbers were 49, 932 and 939, respectively. This data component explains why the monitoring team recalls each class in parallel with macro-F1.

![The comparative permits in the ROI classification branch of gingiva](en/figures/flowcharts/roi_experiments.png)

On the binary positioning mission, YOLOv8n achieved 95.45% mAP50 and 55.78% mAP5095 over 160 images containing 1,870 positive boxes. Each image in this set has at least one positive region by source label, which makes estimating the specificity on a completely negative image need additional data.

![Relate Deliverable ROI and recall of minorities](figure/20_03_roi_results_and_minority_recall.png)

## 4.2. calculus on close-up image and full image

The team tested architecture changes, resolution, P2 heads, slice photos, and training data sources. Notebook 14.47 used YOLO26s with COCO startup, input 640, batch 16 and seed 42.

![The angles used to evaluate the detector calculus](en/figures/flowcharts/calculus.png)

Table 1. Deliverable calculus from the point of view.
|Weight and evaluation set.|The number of the photo.| mAP50 | mAP50–95 |
|---|---:|---:|---:|
|YOLOv8n, full D3 after the inoculation.| 239 | 49,25% | 21,08% |
|YOLOv8s, full D3 after the inoculation.| 239 | 49,33% | 22,15% |
| YOLO26s extra-COCO, close-up image | 127 | 81,11% | 33,80% |
| YOLO26s extra-transfer, close-up image | 127 | 79,83% | 35,39% |
|YOLO26s extra-COCO, full footage.| 26 | 52,26% | 24,93% |
|YOLO26s mixed-dual, full-scale miniature.| 26 | 54,50% | 24,60% |

![The pathology of the base patterns after the photo group matches](figure/21_grouped_learning_curves.png)

Crowding and additional data

YOLO11s achieved 67.26% mAP50 on GigiKita. YOLO26s achieved 68.75% mAP50 and 31.33% mAP5095. After adding FIPDZ to the train on notebook 16.42, Deliverable on 1.357 photo validation reached 69.76% and 32.76%. Recall increased from 65.52% to 65.87%, while precision decreased from 71.04% to 68.46%.

Pilot OCCLSAL achieved 70.01% mAP50 when combining two labels over 38 images. When separated by layer, crowding reached 57.0% AP50 and the middle gap reached 83.0% AP50 over six reference boxes.The flagged rating image is likely to match the GigiKita train, so that Deliverable is considered a source test.

Tooth spacing and frame retraction

In notebook 16.64, the YOLO26s pair uses the same initiation, pattern assignment rules and training schedule. NWD ratio 17.79 pixels taken from the train boxes. Notebook 16.70 adds 536 context crops and 662 frames to the train and evaluates the top 477 images.

**Table 2. Refer to tooth spacing on the main validation set.**
|The method.| mAP50 | mAP50–95 | Recall |
|---|---:|---:|---:|
|Transfers and CIOs.| 57,09% | 22,42% | 53,02% |
|Transfers of anatomy and CLOUD.| 60,68% | 24,29% | 59,53% |
|CROWN and GHQWDO crop| 62,29% | 24,75% | 57,67% |

Compared to CIoU, CIoUNWD increased mAP50 by 3.59 percentage points and recall by 6.51 points. The crop-added model increased by 1.61 mAP50 points but lost 1.86 recall points, exceeding the 1.5 point maximum drop threshold set.

![Process of selecting weights for crowding and tooth spacing](en/figures/flowcharts/alignment.png)

The unification of local and contextual characteristics

Notebook 07.1 uses a ResNet18 ImageNet for local and context images. Each branch for a 512-dimensional vector. M1 connects two vectors and projects 1,024 → 512 before the subclass head. M2 connects the vector via MLP 1,024 → 256 → 512 with the sigmoid.

![The characteristic connectivity and port learning are to combine the two ROI vectors](en/figures/flowcharts/roi_fusion.png)

The common use of BatchNorm implies statistical analysis of each block seeing two types of images. It needs to separate its effects from context hypothesis when choosing the experimental layout. M1 reaches 53.60% macro-F1. M2 reaches 53.99%, under the Deliverable 55.76% of the base model 6.3.

Learn the rank and balance of gingiva

With three levels according to the source label, CORAL in notebook 07.2 encodes two binary questions. Level 0 has a goal (0,0), layer 1 has (1,0) and layer 2 has (1,1). The model head for q0 = sigmoid(s), q1 = sigmoid(s − d), with d = softplus(gap) + epsilon. When d, q0 ≥ q1.

From the same original photo ROI, notebook 09.2 usually compares CE, CE balance class and Balanced Softmax. The weight of the class in CE balances the ratio with (1 − β)/(1 − β^n), β = 0.999 and n is the sample number of the computing class on the train. Balanced Softmax puts the train frequency into the logit in the loss function. R2 is higher than R1 by about 0.14 percentage points, while Balanced Softmax is lower than R1 by about 3.90 points.

![Indicative differences in pairwise comparisons by clusters](../report/figure/04_matched_effects_and_uncertainty.png)

![The confusion matrix of the selected ROI classification configurations](../report/figure/05_selected_confusion_matrices.png)

DINOv3, patch token and first class learning

DINOv3 The vector projection of each patch into 384 elements. Each block Transformer exchanges information between the tokens through attention and then uses the feed-forward network. The output contains CLS, token register and 196 space tokens.

![The ROI image really illustrates how to split a 16-pixel patch grid.](figure/02_technical_06_patches.png)

![The characteristic characteristic of DINOv3 for the gingiva classification problem](en/figures/flowcharts/dino_features.png)

The probe freezes the encoder and only learns the front-end classification on the extract vector. The team uses StandardScaler fit from the train characteristic and logistic regression standard over three layers. In notebook 11.1, the CLS configuration reads 384 elements, the CLS + patch average configuration connects to 768 elements. The standard C is selected in the values of 0.01; 0.1; 1 and 10.

![Set the vector of the space tokens from the output DINOv3](figure/03_technical_07_recorded_patch_norm.png)

The image on the right reads the vector standard of each token in the grid. It indicates the size of the representation by position. Assessing the extent of the model's explainability requires additional measurements such as input changes or controlled interference.

Update part of the encoder and synthesize the entire ROI branch

Notebook 11.2 retains the data protocol and produces three layers. The frozen branch only updates the linear head 384 → 3. The adaptation branch opens the two final Transformer blocks, the final standardization layer and the classification head. Seed is 42, batch 32, AdamW optimizer, up to 30 epoch, patience 8.

![Frozen and updated sections in DINOv3](en/figures/flowcharts/dino_adaptation.png)

![The course from DINOv3 v8 has been collected](figure/05_technical_10_learning_curves.png)

**Table 3. Deliverable experimental ROI in the order of deployment.**
|Branch|The setting.| Accuracy | Macro-F1 |Recall class not showing.|
|---|---|---:|---:|---:|
| 6.1 | CNN scratch | 71,61% | 48,32% | 0,00% |
| 6.2 | ResNet18 scratch | 69,79% | 55,42% | 20,41% |
| 6.3 | ResNet18 ImageNet | 69,58% | 55,76% | 22,45% |
| 07.1 M1 |Local and context.| 69,53% | 53,60% | 18,37% |
| 07.1 M2 |Unite through the gate.| 67,03% | 53,99% | 42,86% |
| 07.2 M3 |Coral is local.| 63,28% | 51,46% | 65,31% |
| 07.2 M4 |The Gate and the Coral.| 63,65% | 49,48% | 40,82% |
| 09.1 R0 |Old crop, CE| 68,07% | 56,61% | 42,86% |
| 09.1 R1 |Crop origin, CE| 68,70% | 57,26% | 36,73% |
| 09.2 R2 |Crops are original, CE balanced.| 69,11% | 57,40% | 40,82% |
| 09.2 R3 |Original crop, balanced softmax.| 67,03% | 53,36% | 32,65% |
| 09.3 P0 | Probe ResNet18 | 66,67% | 50,08% | 14,29% |
| 09.3 P1 | Probe DINOv3 CLS | 67,97% | 47,83% | 4,08% |
| 11.1 |CLS + average patch| 68,54% | 52,21% | 12,24% |
| 11.2 | Frozen CE | 66,04% | 44,16% | 0,00% |
| 11.2 |Updated the last two blocks.| 70,57% | 47,64% | 0,00% |

The update configuration increased the macro-F1 by 3.48 points compared to the frozen CE branch, but still omitted the entire non-expression class. R2 holds the highest macro-F1 in the Deliverable storage. DINO CLS and CLS+ patch are the typical reading method counterparts; CLS of 09.3 and repeat proof of 11.1 are not counted as independent double-confirmation.

From Deliverable crop to gingival region position

The error analysis shows that the knot may lie in the slight and clear distinction or in the quality of the box suggestion. Branch 15 changes the problem to positive zone detection in full image. The photo collection contains 160 validation photos with 1,870 positive boxes. YOLOv8n v4 reaches 95.45% mAP50 and 55.78% mAP5095.

In the application, the weak-balanced gingiva checkpoint detector is recorded separately in the manifest. The weight of the ROI classification in branch 09 is not the packed detector.

The calculus, crowding and tooth spacing experiments.

**Table 4 **Great changes and gains**
|The mark.|The experimental team.|Lessons and decisions.|
|---|---|---|
| calculus |YOLOv8 and YOLO26, resolution, P2, slicing and SAHI.|The small box is sensitive to the way the image is taken.|
| calculus |Grouping, transferring and mixing resources.|Historical deliverables 78.03% were affected by repeat, recycled group split clean.|
| calculus |PKNU weak labels, RT-DETR, IoU functions and more data.|Comparing and output to select the method from both angles of view at the same time.|
| crowding |YOLO11, YOLO26, increased resolution and multiplication.|The reference.The same calendar that released Deliverable almost equals.|
| crowding |FIPDZ only includes trains, TTA and WBF.|The FIPDZ assessment is an infectious risk.|
| tooth spacing |P2, transfer, cutting, NWD.|The narrow box size makes the center slightly deviant leading to the deliverable change of the IoU.|
| tooth spacing |Adding raw data, screening data and crop context.|Keep validation, record recalls with AP, apply limit reduction recalls.|

Crowding WBF in the same COCO calculator goes from 68.69%/32.87% of a model to 69.73%/31.31% when combined with the box. The increase at IoU 0.50 goes along with a decrease at tighter thresholds.

Tooth spacing after adding raw images reached 57.29% and 23.46%. The screening scores reached 58.13% and 24.03%. Both were lower than the subjects 60.68% and 24.29%. The context crop addition reached 62.29% but exceeded the recall reduction limit.

Compare the resolution and interference testing of the training schedule

In the crowding branch, the old 640 session ran 25 epochs and used time limits. The 960 version completed 37 epochs. The direct comparison of the two sessions combined the effects of resolution and calendar. The 640 test set ran 37 epochs, the same learning rate and the same validation set.

The full set P2 tooth spacing test and the low-photo pilot test under different conditions. The Deliverable file distinguishes the session with the failed synthesis step, the weighted file obtained, and the Deliverable table that can be verified. The final CIoUNWD angle compares to the 477 set of images and the 473 view angles of the images with common origin. Additional data is included in the train, evaluation set key and separate positioning, recall, and precision recording.

The nature of the NPD and the conditions for selecting the checkpoint

In comparison 16.64, the two branches are generated from a transferred weight, the same pattern assignment and the same class number. The object uses the original CIoU. The variable replaces the loss of the return box with a mixed 50% CIoU and 50% NWD ratio. The standardized number is derived from 8,223 train boxes and approximately 17,79 pixels. The validation boxes are used to measure the Deliverable, while the ratio values are calculated on the train.

**Table 5. The two angles and epoch number are 16.64.**
|Look at that.|The setting.| Precision | Recall | AP50 | AP50–95 | Epoch |
|---|---|---:|---:|---:|---:|---:|
|477 photos.| CIoU | 66,14% | 53,02% | 57,09% | 22,42% | 36 |
|477 photos.| CIoU–NWD | 66,34% | 59,53% | 60,68% | 24,29% | 59 |
|473 photos.| CIoU | 65,17% | 53,59% | 56,81% | 22,28% | 36 |
|473 photos.| CIoU–NWD | 65,85% | 59,62% | 60,33% | 24,10% | 59 |

The Deliverable is obtained from the best checkpoints. Two branches stop at different epochs. When the same epoch is marked, the AP advantage of the variation is still recorded but the recall advantage is not maintained. In the report, the Deliverable checkpoint and the course progression are two pieces of evidence to be presented side by side.

The training path of the five detectives

Each row shows a training time taken from the log by epoch. The left column tracks the error of the train's box regression and validation. The right column tracks mAP50 and mAP5095 on validation. The box loss formula depends on the architecture and configuration, so it should read the trend in each row. The last epoch and the epoch with the highest mAP50 may differ in checkpoint turnaround time.

![Training and validation pathways for caries, gingival region and calculus](figure/review_charts_vi/01_detector_health_history.png)

The three logs on the above record 21, 60 and 80 epochs respectively. The calculus line uses close-up image validation. The deliverable on the full image is measured separately. The gingival region line is a binary YOLOv8n experiment used in the comparison table.

![Training and validation pathways for crowding and tooth spacing](figure/review_charts_vi/02_detector_alignment_history.png)

The two logs on each record 35 and 59 epochs respectively. The crowding line is taken from the model with the additional FIPDZ used to report the experiment. The APK uses the multi-quota checkpoint as written in Appendix B. The index lines are per cent-axis for easy reading of the progression.

Studying ROI and testing at the same time frame

![Loss, accuracy and macro-F1 of the class-weighted ROI branch](figure/review_charts_vi/03_roi_history.png)

The ROI learning path is taken from the R2 branch of notebook 09.2. The macro-F1 is composite classwise and is a checkpoint selection index. Accuracy calculated according to the correct ROI should be influenced by the multi-pattern layer.

![AP50 and recall of CIoU and CIoUNWD witnesses at common ground](figure/review_charts_vi/08_spacing_matched_history.png)

At epoch 36, the CIoUNWD had an AP50 of 59.18% compared to 56.83% of the CIoU. Recall at the same score was 56.28% and 58.85%, respectively. The table in section 4.12 takes the Deliverable from two selected checkpoints, with different session lengths.

The criteria determines when the Deliverable changes in multiple indicators

![Changes to the precision, recall and AP of the two tooth spacing experiments on the same set 477 photos](figure/review_charts_vi/06_spacing_decisions.png)

The CIoUNWD variant improved the AP50 by 3.59 percentage points and recall by 6.51 points when considering the selected checkpoints of each branch. Adding the context crop then increased the AP50 by 1.62 points but recall by 1.86 points. The decrease over the 1.5 point limit was set to allow comparison so the CIoUNWD group held the counter.

## 4.16. Hard prediction and error analysis on caries

![Precisionrecall and recall progression, F1 at the box point of caries](figure/review_charts_vi/04_caries_threshold.png)

The lines are calculated from the saved boxes of notebook 10.2 on 327 clean photos, with one-by-one insertion from IoU 0.50. The threshold range starts at 0.25, the lowest threshold is still sufficient data in the event table. At this threshold, YOLO26n achieves 87.62% accuracy and 85.96 recall. YOLOv8n achieves 78.71% accuracy and 95.07 recall. AP summarizes Deliverable ranking over multiple thresholds.

![Missed, error position and recall by box size over 327 photo caries](figure/review_charts_vi/05_caries_errors.png)

YOLO26n lacks 148 boxes compared to 52 boxes of YOLOv8n at 0.25, and has less predicted boxes that do not match the label. This set has 611 medium boxes and 443 large boxes after converting the long edge of 640 pixels.

# CHAPTER 5. OFFLINE ANDROID DEPLOYMENT

Architecture and usage

The user selects the mode, takes a shot or enters a photo. The app runs all the detectors in the mode, restores the frame coordinates and displays the Deliverable on the saved photo. The photo retains the preview aspect of the front camera. The application's own history section allows the photo and the marked area to be reopened.

![Two Android modes and local Delivery stream](en/figures/flowcharts/android.png)

Get the pattern and track it.

The ARM64 model packs five ONNX models FP32. The Manifest records the source weight names, hashes and input geometry. The comparison check between the original weight and ONNX using five illustrated images has been approved on five models. The gingiva pack uses a weak-balanced detector. The crowding pack uses a multi-proportional configuration.

When you rebuild the APK, use it.The Manifesto of Implementation and the Manifesto of the ONNX Exit is in.Before measuring, compare the model hash, input type and inference threshold with the text of the measurement.

![Weighting and testing process before integration](en/figures/flowcharts/export.png)

The quantum experiment.

The QDQ static quantization survey team with INT8 symmetry, channel-by-channel folding mass and MinMax on train images. Five illustrated images were used to compare output and time measurement on the developer CPU.

**Table 1. Compare the size and time of the inference on the developer.**
|The mark.| FP32 | INT8 |It's a different frame number.|FP32 → INT8|
|---|---:|---:|---:|---:|
| caries | 9,84 MB | 3,07 MB |  | 16,0 → 39,2 ms |
| gingival region | 12,27 MB | 3,50 MB |  | 32,9 → 51,5 ms |
| calculus | 38,14 MB | 10,28 MB |  | 51,1 → 89,5 ms |
| crowding | 38,11 MB | 10,25 MB |  | 72,5 → 72,4 ms |
| tooth spacing | 38,14 MB | 10,28 MB |  | 68,0 → 108,0 ms |

Some models change the number of frames on the graphics and the majority are slower on the development machine CPU. APKs currently use FP32. INT8 selection requires additional AP measurement and recall on fixed sets with delay on the target device.

The software layers from interface to model

The Android app packs the React interface in WebView. The Kotlin component receives analysis requests from the interface, decodes the image, identifies the model group and calls ONNX Runtime on the processing stream. Deliverable information returns includes labels, points, boxes in standardized coordinates and execution status. WebView builds and sets boxes in proportions.

**Table 2. Components can be tracked in repo.**
|The ingredients.|Responsibility|The source code.|
|---|---|---|
|Interview the patient.|Camera and input photos, select groups, view regions, history.|  |
|The main screen.|Line up by location and status.|  |
|The Android bridge.|Camera permission, file selector, call analytics and send the Deliverable.| ClinicActivity.kt |
|The inference infrastructure.|Letterbox, RGB tensor, running the ONNX session, bringing the box to the photo.| DentalDetector.kt |
|Save on the device.|Photo file management and analytics.| LocalHistoryStore.kt |
|The LAN clinic.|API, SQLite and staff interface.| And then... |

From bitmap to tensor and Deliverable box

So W and H are the dimensions of the image, S is the input edge. Runtime is s = min., And then you round the small size of the image and place it in the middle of the square.With RGB, the 8-bit values are separated from the pixel and divided by 255, written on three consecutive planes C × H × W. caries, calculus, gingiva, and tooth spacing use 640; crowding uses 576 as a packed manifest.

When restoring the box, drop the horizontal and vertical buffer, divide by the actual ratio of each dimension after rounding, limit the frame to the image area and then standardize it for the UI. This order is important when the original image is long or wide. The UI keeps the image ratio and uses the pixel percentage to set the area, so the smaller screen does not change the area detected.

**Table 3. Divide the group and the actual input size.**
|The team.|The pattern.|Size.|
|---|---|---:|
|Dental health.| caries | 640 |
|Dental health.| calculus | 640 |
|Dental health.| gingival region | 640 |
|The American people.| crowding | 576 |
|The American people.| tooth spacing | 640 |

Camera, history and photo access control

The camera's front view curve and the button cluster are in two separate areas. When changing the camera, the interface can use the front view as a transition layer while waiting for the new frame. Click to take a frame onto the canvas and stop viewing directly. If the front view camera uses the mirror on the preview, the flipping is also applied to the image that is included in the analysis and the box in the Deliverable in the same direction as the user sees.

After inference, the Deliverable can reopen in the photo history section. Users select a chip to view the corresponding region, with a list of multiple chips arranged horizontally. The display point is the detector point by the configuration packed. When requesting someone else on the same prototype to view the photo, the interface separates the query input and share confirmation. LAN streams are verified in a separate demo model with API. Current deployment documents state that React streams in APK share data between roles on a device.

Trace of the ONNX, resource limitations and re-testing

The FP32 graph is output with batch 1 and the output has passed the box processing in the graph according to the implementation script. The output row has six fields x1, y1, x2, y2, score, class. Runtime abandonment has an infinite value, a class error, or a score below 0.25.[citation needed] The formatted detection output can be converted to JSON without sending the characteristic tensor to JavaScript.[citation needed] The box has a positive area after the mapping permission is used to build the Deliverable.

Runtime keeps one ONNX session running. When switching to the next model, the old session is closed before the new resource is opened. Each session sets two internal processing flows. This is the decision to control the storage of multiple models in memory. The cost of loading and creating tensors is the part that needs to be calculated in real-time latency.

**Table 4. The test process takes a packed weight.**
|Step up.|Do it.|The head needs to be saved.|
|---|---|---|
|Put the weight down.|Reference source checkpoint and size.|SHA-256 and the archive path.|
|Get the graph.|Set the size, batch and data type.| Graph ONNX, and the filter configuration.|
|Check the equivalent.|Same image and source tensor over two runtimes.|Detection and misdirection numbers.|
|Use the APK.|Select the appropriate ABI and open two groups.|Build version and screenshot.|
|It's on the real device.|Record warm-up, latency, memory, network status and version.|Timeline by measurement and device.|

## 5.8. For example, the coordinates and the test scenarios of a Deliverable

Take a picture of an illustration with a width of 1,280 pixels, height of 960 pixels. With S = 640, the ratio is 0.5 and the average bitmap is 640×480. The upper and lower boxes are 80 pixels, without the need for horizontal boxes. If the output has frames (300, 230) to (356, 300), the inverse gives the coordinates of (600, 300) to (712, 440) on the image. The coordinates are standardized by dividing by 1,280 and y by 960. This output can be drawn on any frame showing the correct proportions.

**Table 5. Cases to be monitored when checking for coordination.**
|The situation.|The data is observed.|The way of comparison.|
|---|---|---|
|It's the same.|There's a cushion up and down.|Put the buffer down before you split the ratio.|
|It's right up there.|There's a left and right cushion.|Confirm the direction and position of the image after uploading.|
|Front camera.|Preview can turn the mirror around.|The right image and coordinates should be in runtime.|
|The box is close to the border.|The quality may exceed the imagery predicted.|Clip into the edge and check the box for area.|
|Open the saved photo.|The shroud comes from the historical record.|Compared to the frame on the first Deliverable screen.|

One way to check for errors is to save the bitmap size read, the size after resize, the buffer and the model coordinates of a box. Reverse-reflect manually and then compare the frame of the interface. If it is only one-way, check the buffer pixel number, rounding rule, or the inversion. If the position is correct but the image brings another dimension, check the frame and photo storage process used in the Deliverable display.

Quantity and time of inference when testing INT8

![Model quantity and inference time FP32 versus INT8 on the developer CPU](figure/review_charts_vi/07_quantization.png)

The INT8 reduced capacity on all five models. Four models increased neutral time on the developer CPU and one model remained almost intact. The numbers in the bugs were the number of images that changed the number of boxes on the five demo photos, used to detect other errors after release. The team held FP32 when packing APKs. Real Android measurements and AP evaluation after quantization needed to be done separately.

# CHAPTER 6. SYSTEM VERIFICATION AND CLINIC WORKFLOW

Offline testing on the simulator

Android 15 x86_64 runs with off-line Wi-Fi, stop-clinic service, and no reverse ADB. The app still loads packaged and framed models.

**Table 1. Deliverable of the two upstream simulation.**
|The mode.|The model is running.|Watch the game.|Show time.|
|---|---|---|---:|
| dental health | caries, calculus, gingival region |A caries frame and a calculus frame.| 935 ms |
| smile alignment | crowding, tooth spacing |A tooth spacing frame.| 1.178 ms |

Consent to share and respond to the clinic

The LAN stream uses FastAPI, SQLite and the dental interface, reception. During the connected check, the patient agrees to share an illustrated photo with the tooth spacing area. The service encrypts JPEG and omits EXIF. The clinic records feedback, suggests calendar and the patient confirms calendar from the monitor screen. The steps of recording feedback and generating suggestions in this run use the clinic port's API line.

![Share chats, clinic feedback and confirm appointments](en/figures/flowcharts/clinic.png)

The range has been tested.

**Table 2. Requirements and status comparison.**
|Ask for it.|The evidence.|The state.|
|---|---|---|
|Run the full two-mode pattern.|Load the ONNX resource and display the frame on the simulation.|It's done.|
|Save the photo and reopen the Deliverable.|The history of the photograph itself in the prototype.|It's done.|
|The stream agreed to share and confirm the calendar.|Illustration, receiving and response boxes API.|It's done.|
|Measure the speed and camera operation on the target phone.|The actual device measurement.|It needs to be done.|
|Accuracy assessment with independent phone image.|The photo is consensual and the reference label.|It needs to be done.|

The demo version is on Android Emulator

The day.The build process uses a separate folder for emulation. This is built into DentalSelfie_API35, x86_64, displaying 1,080 x 2,400 pixels. When running, turn on and off the airplane mode, Wi-Fi, mobile data. Use the two illustrations available in theThe screenshot below was taken from the ADB simulation device during this session.

The SHA-256 of the APK used in the session is 6c56a2c586163cfbc961cc42b0f85e4e3f72e5a9215b99d512f7661e039fc7cd. The build command uses Gradle assembleDebug with dentalselfieTestAbi=x86_64. After installation with ADB, open ClinicActivity, run two groups in turn and take photos with adb exec-out screencap -p. Recognize the photo test from the file name and photo in the Work item library.

**Table 3. Screenplay and Deliverable read from the simulation interface.**
|Step up.|The work.|Watch the game.|
|---|---|---|
|Open the app.|Play the patient.|There's a button to start checking photos and clinic contact information.|
|Open the camera.|Select Start photo check.|Virtual camera preview is in the same two modes and three buttons.|
|Dental health check.|Enter the number of characters.|Two regions, the caries 87%, the calculus 31%.|
|Aesthetic testing.|Enter the 07_midline_diastema.jpg|A tooth spacing area of 34%.|
|Check the storage.|Open my cases → Photo history |Two separate items have the respective area numbers 2 and 1.|
|Check the clinic.|Opening up dental, reception and management roles.|Now local controls with a dedicated profile for the demo.|
|Open the calendar.|Switch to Calendar.|Have a calendar by week, select dates and time frames.|

The scores of 87%, 31% and 34% are the rounding values seen on the screen. Two images are used to test the integrated flow rather than an AP estimate set. The virtual camera creates the test image of the emulator. This screen capture confirms the preview interface and button position; actual tooth capture operations, lens switching on physical devices, and the OnePlus Ace 5 speed require separate verification.

Patient's homepage and frame

The homepage places the button to start the check upstream. Users can switch to the schedule and ask the dentist from their own entrances. The photo page holds the group selection bar at the top, the camera frame in the middle and the library photo button cluster, capture, change the camera at the bottom. The Deliverable image in the next item is downloaded from the library with two illustrative source photos.

![Home and screen of the Android app](figure/emulator_vietnamese/pair_entry.jpg)

Deliverable offline analysis of the two modes

In dental health mode, the algorithm pays two areas and the interface places the number on the image. The user can select the number on the image or the chip below the image. In aesthetic mode, the only box is located at the visible gap between the front teeth. When displaying these images before the board, point to the same area between the box and the chip to explain the tensor coordinates to the original image.

![Deliverable dental health and aesthetics from offline ONNX running on emulator](figure/emulator_vietnamese/pair_results.jpg)

Dental history and appearance

The application saves two group analysis. Open history shows the aesthetic section with one area and the dental health section with two areas. The dental screen has a photo mailbox that has been analyzed on the same device, showing both 34% tooth spacing images and a local notation cell. This mailbox is a demo sharing status between roles on a device.

![Patient photo history and dental queue on the device](figure/emulator_vietnamese/pair_history_dentist.jpg)

Reception, management and work schedule screens

The reception has a sorting table by appointment and tracking status. The summary management of the recorded states on the device. The calendar screen allows you to select dates and weeks. The zero-count sets during the shoot represent new sessions that have not yet been scheduled. The demo interface supports presenting the difference between viewing photos, processing appointments, and viewing overviews.

![Reception and management screens from the simulation session](figure/emulator_vietnamese/pair_clinic.jpg)

![Calendar of the week on Android app](figure/emulator_vietnamese/09_calendar.png)

# CHAPTER 7. RESULTS AND DISCUSSION

Key indicator by evaluation set

**Table 1. Deliverable years selected for reporting.**
|The sign and the angle.|The number of the photo.| mAP50 | mAP50–95 |Conditions|
|---|---:|---:|---:|---|
|caries, he's clean.| 327 | 94,12% | 73,01% |Re-evaluate the YOLO26n on the CPU.|
| gingival region | 160 | 95,45% | 55,78% |There are 1,870 boxes and every photo has a label.|
| calculus, close-up image | 127 | 81,11% | 33,80% |YOLO26s extra-COCO. Over 26 full photos reaches 52.26% and 24.93% respectively.|
| crowding, GigiKita | 1.357 | 69,76% | 32,76% |YOLO26s with FIPDZ added to the train.|
|Tooth spacing, main validation.| 477 | 60,68% | 24,29% |YOLO26s with CLOUNWD. Recall 59.53%.|

![Detector index by source validation set](figure/23_supervisor_detectors.png)

The gingiva ROI classification experiment achieved 57.40% macro-F1 and 69.11% accuracy over 1,920 available crop positions. The detector board describes the region location on the full image or angle recorded for each source.

Contributions and limits

The topic of building processes ranges from labeling testing, validation locks, configuration comparison, weight selection to export and offline running. The branch calculus shows that changing angles can greatly affect the point.

Some validation sets have been used many times in development. Independent photo labeling data and direct measurements on target phones are the first steps to evaluate the usability outside the source photo set.

# 7.3 Next ranking

Model key, threshold and shooting instructions before taking the picture. Prepare a consistent image phone set, including a positive and negative sample with reference notes. Report by shooting angle and pre-defined lighting conditions. Measure time and memory on the target device. Record fault errors, misplacement frames and false warnings.

Miscalculation, checking and operational selection

**Table 2. How to present the limits in evidence.**
|The problem.|The evidence is there.|Additional measurements.|
|---|---|---|
|Full label.|Box and layer from source, part of the image lacks a reliable audio label.|Mostly by someone who specializes in personal photography.|
|The shots and the photo group.|Hash, visual contrast, screening by manifest.|Identify the appropriate patient and split by patient.|
|Translate the field of view.|Check the decline control on the source image.|The camera's got angles, lighting and zoom levels.|
|Accuracy of the model.|AP, recall and verification on the label.|Independent assembly, lock threshold, class error and angle of capture.|
|The ability to operate.|Local and over-the-counter tests.|Measure the camera, time and resources on real equipment.|

Boundaries on the display information decision: the user sees the region and the model point. When the frame is not available, the image may not display the markings clearly enough for the detector to mark. It is necessary to record the captured angle and the captured conditions when putting the example case into the presentation.

Lessons on selection and re-establishment

The most valuable test is not necessarily the highest AP. For example, the calculus score on the crop helps select the appropriate viewing mode for the demo but does not replace the full image measurement. With tooth spacing, the AP increase does not compensate for the loss of recall exceeding the criteria. With DINOv3, open up the frozen improvement parameter but still miss the rare class. These decisions can be explained to the board by data sheets, metrics and the Deliverable notebook.

When re-installing, check the Kaggle version access and save the script as soon as completed. Keep the code before and after the runtime error correction to distinguish the valid experiment. Version 6.2 v2 encounters a boot configuration error, v3 is used for Deliverable. With 09.3, v3 has both valid probes, v4 is canceled. Section 11.2 saves the prediction and metric but no adjusted checkpoint has been pulled back. These cases help the Deliverable profile distinguish reader to be able to verify with the ability to instantly restore the weight.

## 7.6 # # # Confront questions when defending

|The question.|Evidence in the report.|The scope of the conclusion.|
|---|---|---|
|How did the model learn?|Section 4.134.14 records loss, mAP, macro-F1 and epoch numbers from log. |Loss train decreases while the validation fluctuates indicating that it is necessary to select according to the validation.|
|Is it fair to compare improvements?|Sections 4.12, 4.14, and 4.15 use fixed tooth spacing sets, showing both the common landmark and the checkpoint selected. |The AP50 increases at the general mark. The recall advantage of the CIoUNWD configuration appears when considering the checkpoint selected.|
|Why is the same model both high AP and missing?|Section 4.16 compares the precisionrecall line and counts errors at a specific threshold. |Reduced predicted box comes with increased risk of failure.|
|Why didn't you switch to INT8?|Section 5.9 compares the capacity, CPU speed and change the number of boxes on the five images. |The speed and accuracy on the phone after quantumization needs to be measured separately.|
|Does the score apply to the user's own photograph?|Chapter 6 verifies offline streaming on the emulator and records the source of the two demo images.|You need an independent image phone with a reference label and a delay meter on the real device to answer.|

# CONCLUSION AND RECOMMENDATIONS

DentalSelfie completed a five-set detection comparison process for the signs seen on dental photos and local inference illustrations on Android. The main deliverable is attached to the validation set and corresponding weights. The ROI test, the two-point calculus comparison and the recall test at tooth spacing help to reason model selection decisions.

# APPENDIX A. ARCHIVED RESULTS RECONCILIATION

|The mark.| Notebook |Deliverable needs to be in line.|Evidence is in the repo.|
|---|---|---|---|
| caries |04 and 10.2|94.12% / 73.01% on the clean shot.|  |
| gingival region | 15.2n | 95,45% / 55,78% |  |
| calculus | 14.47 |81.11% / 33.80% on the close-up image.|  |
| crowding |4:42 and 4:44| 69,76% / 32,76% |  |
| tooth spacing |16.64 and 16.70|60.68%/24.29% in the selected configuration.|  |

Notebook 04 on Kaggle v4 scored 94.16%/73.20%. The caries used 94.12%/73.01% from the clean photo re-evaluation allowed according to notebook 10.2.

When comparing the Deliverable calculus, take both the close-up image and the full image from the same summary file of 14.47. With crowding, use the Deliverable GigiKita of 16.42 and the comparison according to 16.44. With tooth spacing, read the two lines on the main validation set in comparison.json to see the difference between the configuration selected and the option of adding the cut image.

# APPENDIX B. NOTEBOOKS AND REPRODUCTION

## B.1. Source, notebook and output

|Mission to the South.|Data needs to be used.|The main notebook.|
|---|---|---|
| caries |  |03-04 for training, 10.2 for re-evaluation.|
| gingival region |D2 Mendeley 3253gj88rr v1 and the data is ready v1|15.1 to 15.2, prepare the camera and train the binary detector.|
| calculus | And the manifest close-up image, the additional photo.|14.4714.48, training with Extra COCO and comparative transition learning.|
| crowding | And then... |16.33 for YOLO26s, 16.4216.44 for additional FIPDZ and counterpart validation |
| tooth spacing | , adding GHQWDO to the crop branch.|16.64 to 16.70, check the loss function and the context image.|
|The ROI is classified.| And then... |The probe is a V3 version.|

## B.2. Number weight and condition of reset

Use the data and notebook versions stated in the manuscript. Check the sample number and hash of the manifest before training or reassessing.And the full catalogue is at.

The 14.47 branch of calculus has local output and weight hashing. The slug and Kaggle version of that training session also lacks a verification record..

## B.3. Notebook groups by function

The following number spaces are numerically numbered in the code repository.

**Table 3 Function of the notebook groups.**
|A few.|Branch|The function.|
|---|---|---|
| 01–02b |The data.|Check the photos and labels, split the packages, pack and upload the data to Kaggle.|
| 03–04 |Base detection.|Train YOLOv8n and compare to YOLO26n on caries and gingiva data.|
| 05–07.2 |The ROI is classified.|Create a pair of close-up images and context images, run CNN and ResNet18, try to combine features and learn the ranking labels. |
| 08–12.2 |Evaluation and improvement.|Inspect resolution and imbalance, test DINOv3 characteristics, check for errors by label and test on phone image.|
| 13.1–14.17 | calculus |Check the source and image matches, train the baseline, compare the P2 head, resolution, Mosaic and inference by cell. |
| 14.18–14.48 | calculus |Check for additional resources, try for transition learning, loss functions, and evaluate on close-up image as well as full image. |
| 15.1–15.5 | gingival region |Customize the label for binary detection, train YOLO and retrieve photos, label boxes and misconceptions.|
| 15.6–15.13 | gingival region |Exploit MIO photos, try to classify the whole picture, learn to switch and add weak tags.|
| 16.1–16.20 |Crowding and tooth spacing.|Check the front, the face and the label, try the base pattern at the shooting angle.|
| 16.21–16.45 |Crowding and tooth spacing.|Build the baseline by source, test P2, YOLO26, learn the transition, merge the boxes, add FIPDZ and counterpoint validation set. |
| 16.46–16.62 |Crowding and tooth spacing.|Try to split the cells, reinforce the reasoning and multi-ratio learning, take pictures and try to transmit the anatomical characteristics of tooth spacing.|
| 16.63–16.74 | tooth spacing |Error analysis, comparison of CIoU with NWD, checking of additional data and evaluation of context crop, filtering of audio images, sublabels. |

## B.4. Kaggle version and select the correct output

The following files are the starting point for resetting. Prepare the correct notebook and the same dataset that has been installed, then review the log, seed, evaluation algorithm and SHA-256. The default load command may return the latest version; with the old experiment it is necessary to select the correct version on the interface or through the API with the version parameters. A reboot notebook may be incorrect due to library version, hardware condition and early stops.

**Table 4 Tracks sessions and packages the core output.**
|Branch|The version or the output pack.|The work needs to be compared.|
|---|---|---|
|caries and gingiva base.|  |Distinguish the original Deliverable on Kaggle and re-evaluate the CPU of the notebook 10.2.|
|The gingiva is a binary v8n.|  |Deliverable 160 photos with a positive box, 1,870 boxes.|
|Gingiva binary v8s.|  |Comparison v8n with the same preparation.|
| calculus |summary.json and hash checkpoint 14.47 locally.|Take a close-up and full picture from the same checkpoint.|
| crowding |16.42, 16.44, 16.54 and the record collected.|The FIPDZ is a train with multiple checkpoints.|
| tooth spacing |  |Subject 477 photos and 473 photos.|
|Tooth spacing is more crop.|  |Keep the split together and check the recall limit.|
| gingiva ROI |09.2 v1, 09.3 v3 and 11.x full v8|Check the correct session, the same ROI and the same class index.|

Notebook 02b stores the published data log. The packages attached to Kaggle should keep the same class number, photo path, photo number and box number as the log. When returning to the experiment, it is best to start by checking the pre-processing and hash of the manifest, running the measurement back to the checkpoint before running the entire train.

## B.5. Android weight recognition board

**Table 5** Checkpoint source in the implementation manifest
|The mark.|Weight source in the Deliverable warehouse.| SHA-256 |
|---|---|---|
| caries | E1_full_v4, E1_caries_seed42 | f9430665d7aae18b7d112beaf55921686784e804464e13aa10b6391c96c5e345 |
| gingiva | gum_weak_balanced_v1 | abca7e9d28aebc9f95de3b006ac5f5be1f36a8f931086ed3899e74baa7d461df |
| calculus | calculus_extra-coco-26_v1 | fe444c5929aa9b03f2076c043bebfcf4c61aae87af434a08695e04a6295e7387 |
| crowding | crowding_multiscale_v1, multi_scale | 25cc982833dadb7550ffa43199eec77e2315ab846ab59460a2dc77337a65fe51 |
| tooth spacing | spacing_context_crop_ablation_20261123, project_control_best.pt | f1c98cd4163099ed05c91d7a6a4e77746a07beb82a7523c0e4d71081cec7c930 |

The name, source, size and hash of the graph after export is in exports.json. Two different hashes between checkpoint and ONNX are normal because the graph has been converted to run on the device. The output equivalent is checked on 25 pairs of flash models. Before the presentation, it is recommended to properly install ABI, check the offline app, enter illustration and confirm the photo that appears in the history.

## B.6. Imaging and proofreading

|The team.|The evidence file.|How to use it in a report.|
|---|---|---|
|Split and transformed the image.| And then... |Identify the source, size and SHA of the image that was synthesized.|
|Patch and ROI model.|The technical_06 to technical_10 shapes.|Distinguish between input, characteristic in network and deliverable on validation.|
| Android |  |ADB image of the debug, using flow readings and proof of output on the simulation.|
|Pack the source notebook.|  |Follow the mission and find the experimental path.|
|Weight and Delivery.|  |Fix the checkpoint and the index with the correct evaluation set.|

# REFERENCES

1. Ahmed, S. M. F. and colleagues (2025). Zenodo, version one, source of the caries D1.
2. Bao, D. H. (2024). Mendeley Data, version one, source of the gingiva D2.
3. The Emperor and his associates (2024).. Data in Brief, 57, 110960. The paper describes how to photograph and build D2 data.
4. Kaggle, source D3 is being tested for the branch of calculus.
5. Li, W. and colleagues (2021). . Scientific Reports.
6. Wen, C. and colleagues (2024). . Scientific Reports.
7. Kühnisch, J. and his associates.The Journal of Dental Research, a comparative study of the image of each standardised tooth.
8. Hertig, G. and colleagues (2025). . European Journal of Orthodontics, 47.
9. Nebiaj, A., Mühling, M., Freisleben, B. and Sayahpour, B. (2026). . Dentistry Journal, 14, 60.
10. Xue, P. and colleagues (2025). . arXiv.
11. Zhang, R. and colleagues (2026). References to location and geometrical measurements on intraoral imaging.
12. Lin, T.-Y. and colleagues (2014).ECCV, pre-training data base and detection protocol.
13. Lin, T.-Y. and colleagues (2017).CVPR, the basis for the multi-percentage characteristic.
14. Ultralytics. Technical documentation of the building.
15. Jocher, G. and colleagues (2026). . arXiv.
16. He, K., Zhang, X., Ren, S. and Sun, J. (2016). . CVPR.
17. Luo, T. and colleagues (2025). The reference base for the combination of two viewpoints.
18. Cao, W. and colleagues (2020). Pattern recognition letters, the coral method.
19. Cui, Y. and colleagues (2019). CVPR. Based on the class weight in the ROI experiment.
20. Ren, J. and colleagues (2020). . NeurIPS.
21. Siméoni, O. and colleagues (2025). Source encoder and method of reading token patches.
22. Zheng, Z. and colleagues (2020). AAAI, 34, 12993 to 13000.
23. Wang, J. and colleagues (2021). The source of the NWD in the tooth spacing experiment.
24. Xu, C. and colleagues (2022). . ISPRS Journal of Photogrammetry and Remote Sensing, 190, 79–93.
25. Akyon, F. C., Altinuc, S. O. and Temizel, A. (2022). The base of the cell division hypothesis test.
26. Solovyev, R., Wang, W. and Gabruseva, T. (2021). Image and Vision Computing, the foundation of frame integration.
27. AI Widetech. Roboflow Universe, additional footage for the crop tooth spacing experiment.
28. Jacob, B. and colleagues (2018). CVPR. Based on the whole number.
29. ONNX Runtime. Technical documentation on the INT8 static and QDQ performance.
30. ONNX Runtime. The instructions for integrating models on Android.
31. DentalSelfie (2026). Profile of model selection, indexing and reset versions. .
32. DentalSelfie (2026). Android deployment and quantumized. And then....
