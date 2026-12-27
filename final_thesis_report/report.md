# GRADUATION THESIS FINAL REPORT
## Graduation Thesis

## ACKNOWLEDGEMENTS

We thank our supervisor Nguyen Minh Tuan, Ph.D., the dataset creators and the open-source research community for supporting this work. The project team performed the research and prototype development described in this report.

## ABSTRACT

DentalSelfie investigates visual oral findings with five specialist detectors and an Android prototype that executes inference locally. On their respective source-validation cohorts, caries localization reached 94.12% mAP50 on 327 images and gingival-region localization reached 95.45% on 160 images. The calculus detector achieved 81.11% on 127 close-up crops and 52.26% on 26 hard full photographs. Crowding reached 69.76% on 1,357 images. The selected spacing model reached 60.68% on 477 images. A candidate with higher AP lost more recall than the selection rule allowed. An exploratory three-class gingival crop classifier reached 57.40% macro-F1. The Android prototype demonstrated offline inference on an emulator. Independent phone-photo accuracy and target-handset performance remain open.

## LIST OF FIGURES AND DIAGRAMS

Figure 1. Research workflow from the initial experimental phase.
Figure 2. Baselines 2 and 3: ResNet18, scratch versus ImageNet
Figure 3. What happens in one training step?
Figure 4. Combining local and context features
Figure 5. Actual validation crop divided into 16-pixel patches
Figure 6. Self-supervised pretraining versus our downstream labels
Figure 7. Actual patch feature norm diagnostic from full v8
Figure 8. Exact adapted and frozen parts of the encoder
Figure 9. Actual DINO training loss and validation learning curves
Figure 10. The two Android routes and local results workflow.
Figure 11. Data audit and grouped split workflow.
Figure 12. Dataset retention and split
Figure 13. From whole images to paired ROI views
Figure 14. Class support
Figure 15. Real source image, annotated box and crop
Figure 16. Actual prepared-parent local and context views
Figure 17. Why revisit the original source resolution?
Figure 18. Same region through the old and original-source paths
Figure 19. Actual train image with deterministic transform examples
Figure 20. RGB channels and normalized value distribution
Figure 21. Candidate repeated scenes
Figure 22. Source annotation example
Figure 23. Source annotation example
Figure 24. Image counts from the original prepared split manifest.
Figure 25. Model progression from the initial research phase.
Figure 26. Clean and degraded validation and threshold trade-off
Figure 27. Controlled experiments on gingival appearance crops.
Figure 28. ROI comparison including minority recall
Figure 29. Calculus evaluation across crop and full-image views.
Figure 30. Grouped detector learning curves
Figure 31. Checkpoint selection for crowding and spacing on fixed validation views.
Figure 32. Detector metrics on their respective source-validation cohorts.
Figure 33. Gingival crop classification and minority recall.
Figure 34. Checkpoint export and acceptance checks for offline Android inference.
Figure 35. Interpreting validation results across cohorts.
Figure 36. Promotion criteria for subsequent training runs.

## LIST OF TABLES

Table P.1. Team work plan.
Table 1. Baseline 1: a CNN built from scratch.
Table 2. Baselines 2 and 3: ResNet18, scratch versus ImageNet.
Table 3. What happens in one training step.
Table 4. Combining local and context features.
Table 5. Ordinal classification: using the ordered labels.
Table 6. Class imbalance: changing the objective rather than the image.
Table 7. Frozen probing: what learns when the encoder is frozen.
Table 8. Partial adaptation: how did we teach DINO more.
Table 9. Android architecture and operation.
Table 10. Intended application and implemented research tasks.
Table 11. Fixed sources and provenance.
Table 12. Audit, exclusions and normalization.
Table 13. Audit, exclusions and normalization.
Table 14. Audit, exclusions and normalization.
Table 15. Label mapping.
Table 16. Locked splits and observation units.
Table 17. From whole images to paired ROI views.
Table 18. Training augmentation: flipping, rotating and changing appearance.
Table 19. Calculus data preparation.
Table 20. Calculus data preparation.
Table 21. Caries experiments.
Table 22. Caries evaluation.
Table 23. Classify a known ROI.
Table 24. Localize a binary target on a full image.
Table 25. Gingiva evaluation.
Table 26. Calculus experiments.
Table 27. Notebook inventory.
Table 28. Calculus evaluation.
Table 29. Crowding experiments.
Table 30. Crowding evaluation.
Table 31. Spacing experiments.
Table 32. Spacing evaluation.
Table 33. Results.
Table 34. Two patient choices run their complete groups.
Table 35. Acceptance checklist.
Table 36. Decision summary.
Table 37. Calculus.
Table 38. Crowding.
Table 39. Spacing / diastema.
Table 40. Reproduction map: source data, Kaggle inputs, notebooks and result records.
Table 41. Artifact map for selected checkpoints.
Table 42. Shared.
Table 43. Gingivitis.
Table 44. Calculus.
Table 45. Alignment.
Table 46. Define the metric before training.
Table 47. Large method changes before small tuning.
Table 48. Current label evidence and lessons.
Table 49. Common failure modes and response.
Table 50. Archived evaluator outputs.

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

**Table P.1. Team work plan.**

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

This final acceptance report traces the project from source annotation through model selection and offline deployment.

## 1. INTRODUCTION AND SCOPE

DentalSelfie studies whether visible regions in oral photographs can be localized using small detectors and reviewed using an Android application that runs inference offline. The deployed workflow offers dental health and smile alignment. The experimental scope covers visible caries, gingival regions, calculus, crowding and spacing, plus an exploratory experiment on three-category gingival appearance grading from crops.

The project contributes a traceable protocol for transforming heterogeneous annotations into task-specific experiments, a record of controlled comparisons and unsuccessful alternatives, and a deployable prototype that preserves image coordinates for review. The validation cohorts were developed from particular sources and views. Independent patient and phone-domain performance require further measurements.

### 1.1 Research questions

1. Which annotations and source views support each target?
2. Which detector and data changes improve comparable validation outcomes?
3. How can the selected research artifacts be converted and exercised on Android?
4. What evidence is needed to extend source validation to real phone use?

![Research workflow from the initial experimental phase.](figure/01_01_research_pipeline.png)
**Figure 1. Research workflow from the initial experimental phase.**

## 2. BACKGROUND AND RELATED METHODS

Intersection over union is intersection area divided by union area. A detection can match a reference box only under the evaluator’s matching rule and required overlap. Precision measures the share of accepted detections that match reference objects. Recall measures the share of reference objects detected. AP summarizes precision across recall. mAP50 uses IoU 0.50 and mAP50–95 averages thresholds from 0.50 through 0.95. Classification macro-F1 gives every class equal weight by averaging the per-class harmonic means of precision and recall.

Residual networks provide a supervised baseline for region classification. DINOv3 provides pretrained visual representations for a downstream classifier. The project compares these approaches through frozen probing and partial adaptation. The spacing experiments evaluate CIoU–NWD for localization on narrow boxes, and the crowding experiments examine the effect of train-only external data and training scale. Detailed source and paper traceability accompanies the relevant experimental branches.

### Baseline 1: a CNN built from scratch

A **convolution** slides a small learned filter across the image. Early filters can respond to local edges and color changes; deeper layers combine responses over larger spatial regions. Those descriptions are general intuitions, not verified clinical interpretations of particular filters.

**Table 1. Baseline 1: a CNN built from scratch.**
| Stage | Operation | Output for a 224 x 224 input |
| --- | --- | --- |
| Block 1 | 3x3 convolution, BatchNorm, ReLU, 2x2 max pool | 32 x 112 x 112 |
| Block 2 | Same pattern, more channels | 64 x 56 x 56 |
| Block 3 | Same pattern | 128 x 28 x 28 |
| Block 4 | Same pattern | 256 x 14 x 14 |
| Pool | Adaptive global average pooling | 256 features |
| Head | Dropout 0.25, linear layer | 3 class logits |

**BatchNorm** normalizes intermediate activations using training statistics and learned scale/offset. **ReLU** adds nonlinearity. **Max pooling** reduces spatial size. **Global average pooling** averages each feature channel. **Dropout** randomly suppresses features during training to discourage dependence on a few activations.

All parameters begin randomly. The experiment tests how much the available labelled data can teach a compact model without external visual pretraining. Notebook 6.1 achieves 71.61% accuracy but only 48.32% macro-F1 and zero no-visible recall: accuracy alone conceals a major failure.

### Baselines 2 and 3: ResNet18, scratch versus ImageNet

ResNet introduces an additive shortcut: `output = ReLU(F(x) + shortcut(x))`. The residual branch learns a transformation while the shortcut provides a direct path for information and gradients. A 1x1 projection matches dimensions when channels or resolution change. This is the key idea of the [original ResNet paper](https://arxiv.org/abs/1512.03385).

![Baselines 2 and 3: ResNet18, scratch versus ImageNet](figure/29_inline_01.png)
**Figure 2. Baselines 2 and 3: ResNet18, scratch versus ImageNet**

Our manual ResNet18 uses a 7x7 stride-2 stem, max pooling, then four stages of two residual blocks with channels 64, 128, 256 and 512. Spatial sizes are approximately 56, 28, 14 and 7. Global pooling produces 512 features, followed by a three-class head.

**Table 2. Baselines 2 and 3: ResNet18, scratch versus ImageNet.**
| Notebook | Initialization | Question | Observed macro-F1 |
| --- | --- | --- | ---: |
| 6.2 | Random | Does residual structure help without pretraining? | 55.42% |
| 6.3 | ImageNet weights, replaced three-class head | Does prior visual learning help the same architecture? | 55.76% |

The model structure is held aligned for the initialization comparison. We check weight compatibility rather than silently ignoring mismatched layers. ImageNet pretraining is transfer learning; our project did not pretrain ImageNet itself. One seed and repeatedly used validation data do not establish that a 0.34-point difference is robust.

### What happens in one training step?

![What happens in one training step?](figure/30_inline_02.png)
**Figure 3. What happens in one training step?**

For ordinary three-class cross-entropy, logits `z` become probabilities through `p_k = exp(z_k) / sum_j exp(z_j)`, and the example loss is `-log(p_true)`. A wrong, confident prediction incurs a large loss. Backpropagation computes derivatives; the optimizer adjusts trainable parameters. Validation runs without gradient updates.

**Table 3. What happens in one training step.**
| Term | Meaning in this project |
| --- | --- |
| Batch | A small group of examples processed together |
| Epoch | One traversal of the training loader |
| Learning rate | Step scale for optimizer updates |
| Weight decay | Parameter regularization used by AdamW |
| AMP | Mixed-precision GPU computation to save memory and improve throughput; not a different target task |
| Early stopping | Stop after a configured number of epochs without improved selection metric |
| Best checkpoint | Parameters selected by validation metric, which may precede the last epoch |
| Resume checkpoint | Saved state that may include optimizer, epoch and configuration; distinct from inference weights |

Training histories, checkpoint restoration and run gates matter more than the elapsed runtime alone. The 12-hour Kaggle session cap is a ceiling, not a target duration. Independent arms can run in parallel once their input manifests are fixed; comparisons wait for collected results, not for one model's predictions to become another model's labels.

### Combining local and context features

Notebook 07.1 tests whether tissue outside the tight crop helps grading. A shared ImageNet ResNet18 encoder maps both local and context images to 512-dimensional feature vectors `f_local` and `f_context`.

**Table 4. Combining local and context features.**
| Method | Calculation | Hypothesis |
| --- | --- | --- |
| Concatenation, M1 | Stack into 1,024 features; linear 1,024 -> 512, ReLU, dropout, class head | Let the head learn how to use both views |
| Gated fusion, M2 | Gate MLP: 1,024 -> 256 -> 512 with sigmoid; weighted feature mixture | Learn how much of each view to retain per feature |

```text
g = sigmoid(MLP(concat(f_local, f_context)))
f_fused = g * f_local + (1 - g) * f_context
logits = classifier(f_fused)
```

![Combining local and context features](figure/31_inline_03.png)
**Figure 4. Combining local and context features**

This is learned **feature fusion**, not averaging the final predictions of two independently trained models. A gate value is not a medical explanation. Shared BatchNorm receives two views during training, which is another implementation detail relevant to interpretation. M1 and M2 macro-F1 are 53.60% and 53.99%; adding context did not establish an improvement over our strongest earlier ROI baseline.

### Ordinal classification: using the ordered labels

The classes have an intended order: no-visible < mild < marked. Ordinary cross-entropy treats class identities as separate categories. Notebook 07.2 implements a **CORAL-inspired cumulative ordinal head**, following the threshold idea in the [CORAL paper](https://arxiv.org/abs/1901.07884), rather than claiming a complete reproduction of that paper.

**Table 5. Ordinal classification: using the ordered labels.**
| Source label | Is severity greater than 0? | Is severity greater than 1? |
| --- | ---: | ---: |
| 0: no-visible | 0 | 0 |
| 1: mild | 1 | 0 |
| 2: marked | 1 | 1 |

The model produces a scalar score `s` and an ordered positive threshold gap `d = softplus(raw_gap) + epsilon`. Threshold probabilities are `q0 = sigmoid(s)` and `q1 = sigmoid(s-d)`. Since `d > 0`, `q0 >= q1`.

```text
P(class 0) = 1 - q0
P(class 1) = q0 - q1
P(class 2) = q1
```

The loss supervises the two binary threshold decisions. The historical implementation has a redundant score output and uses its first component; this should be disclosed when presenting code, not silently described as a different implementation. M3 uses local ordinal learning; M4 combines gating and the ordinal head. Their macro-F1 values are 51.46% and 49.48%. M3 increases no-visible recall to 65.31% but with low precision and reduced mild-class recall. A gain in one class does not prove that the overall method improved.

### Class imbalance: changing the objective rather than the image

Notebook 09.2 asks whether abundant mild/marked examples dominate training. The raw-source ResNet18 CE run R1 is the shared reference.

**Table 6. Class imbalance: changing the objective rather than the image.**
| Objective | Mechanism | Observed macro-F1 |
| --- | --- | ---: |
| R1: ordinary CE | Equal example weighting | 57.26% |
| R2: class-balanced CE | Class weights derived from effective sample counts, beta 0.999 | 57.40% |
| R3: Balanced Softmax | Adjust training logits using training class frequencies | 53.36% |

Class-balanced weights are proportional to `(1-beta)/(1-beta^n_c)`, then normalized by the implementation. Rare classes receive more relative weight. Balanced Softmax applies the training-count adjustment inside the training objective; it is not arbitrary post-hoc multiplication of published probabilities. Counts come from train only.

The 0.14-point R2-over-R1 difference is small and its paired uncertainty includes zero. R2 is the best observed result, but not evidence that imbalance is solved: only 20 of 49 no-visible validation examples are recovered. See the exact loss and configuration cells in 09.2 before claiming equivalence to another implementation.

### DINOv3: what it is and what we actually used

DINOv3 is a pretrained visual representation model. Our pinned model is `facebook/dinov3-vits16-pretrain-lvd1689m`, revision `114c1379950215c8b35dfcd4e90a5c251dde0d32`. We use the pretrained encoder as a starting point; we do **not** reproduce its large-scale self-supervised pretraining. The [official repository](https://github.com/facebookresearch/dinov3) and [Transformers documentation](https://huggingface.co/docs/transformers/model_doc/dinov3) describe the model and token interface.

### 6.16.1 Pixels become patch tokens

Our 224 x 224 RGB crop is divided into 16 x 16 patches: 14 x 14 = 196 patches. A learned projection represents each patch with 384 numbers. Transformer blocks exchange information between tokens through attention and feed-forward operations. Position information allows the network to distinguish locations.

![Actual validation crop divided into 16-pixel patches](figure/02_technical_06_patches.png)
**Figure 5. Actual validation crop divided into 16-pixel patches**


The model also has a global CLS token and register tokens. Code reads the register count from the pinned model configuration rather than assuming every output token is a spatial patch. In this experiment, the 196 spatial tokens are reshaped into a 14 x 14 feature grid.

### 6.16.2 Self-supervised pretraining versus our downstream labels

At pretraining scale, teacher/student representation learning uses transformed views to learn useful visual features without our gingival class labels. In our study, the pretrained encoder is already available. We then learn the mapping from its features to our **labelled** three-class target. A strong general representation can still miss subtle medical distinctions or dataset-specific label definitions.

![Self-supervised pretraining versus our downstream labels](figure/32_inline_04.png)
**Figure 6. Self-supervised pretraining versus our downstream labels**

### 6.16.3 Why inspect patch features?

The hypothesis is that a global CLS representation may omit useful local tissue information. Notebook 11.1 adds the mean spatial feature vector to CLS. Mean pooling is an inexpensive, inspectable readout; it is not a learned lesion segmentation or an attention-selected region.

```python
# Teaching excerpt of the implemented readout.
tokens = model(pixel_values=batch).last_hidden_state
cls_features = tokens[:, 0, :]
prefix = 1 + model.config.num_register_tokens
patch_features = tokens[:, prefix:, :]
mean_patch_features = patch_features.mean(dim=1)
combined_features = torch.cat([cls_features, mean_patch_features], dim=1)
```

![Actual patch feature norm diagnostic from full v8](figure/03_technical_07_recorded_patch_norm.png)
**Figure 7. Actual patch feature norm diagnostic from full v8**


This image is the saved full-v8 diagnostic from 11.1, reproduced without rerunning the encoder. The right panel displays the magnitude of each patch feature vector. **It is not saliency, an attention map, a lesion mask, or proof that DINO identified inflammation.** The figure helps explain spatial feature extraction, not causal model reasoning.

### Frozen probing: what learns when the encoder is frozen?

Notebook 09.3 compares frozen ResNet18 and DINOv3 features. Notebook 11.1 compares DINO CLS and CLS-plus-patch features. Encoder parameters do not receive gradient updates. We extract features, fit a training-only StandardScaler, then fit a regularized logistic regression classifier using the source labels.

```text
image -> fixed encoder -> feature vector
feature -> training-fitted scaler -> learned linear classifier -> probabilities
```

The classifier still **learns**: its weights determine how feature coordinates predict each class. Logistic regression applies a linear score followed by multiclass probabilities. The regularization search uses `C` values 0.01, 0.1, 1 and 10; larger `C` means weaker regularization. Selected `C` is 1 for CLS and 0.1 for CLS-plus-patch in 11.1.

**Table 7. Frozen probing: what learns when the encoder is frozen.**
| Probe | Feature size | Encoder updated? | Validation macro-F1 |
| --- | ---: | --- | ---: |
| Frozen ResNet18, 09.3 | 512 | No | 50.08% |
| Frozen DINO CLS, 09.3 / repeated 11.1 control | 384 | No | 47.83% |
| Frozen DINO CLS + patch mean, 11.1 | 768 | No | 52.21% |

The repeated CLS control is not another independent successful experiment. The patch readout improves its matched CLS control, but remains below R2's observed 57.40%. “Newer foundation model” does not automatically mean “better for this target.”

### Partial adaptation: how did we teach DINO more?

Notebook 11.2 replaces the logistic probe with a neural linear CE head and compares two arms with matched head initialization and data protocol:

1. **Frozen CE:** only the 384-to-3 head learns.
2. **Partial adaptation:** the final two Transformer blocks, final normalization and head learn; earlier encoder parameters remain frozen.

![Exact adapted and frozen parts of the encoder](figure/04_technical_09_adaptation.png)
**Figure 8. Exact adapted and frozen parts of the encoder**


**Table 8. Partial adaptation: how did we teach DINO more.**
| Setting | Value in the completed experiment |
| --- | --- |
| Seed / batch size | 42 / 32 |
| Maximum epochs / early-stop patience | 30 / 8 |
| Optimizer / weight decay | AdamW / 0.0005 |
| Head learning rate | 0.0003 |
| Adapted encoder learning rate | 0.00001 |
| Training augmentation | Mild flip/rotation; no new color jitter |
| Frozen-arm trainable parameters | 1,155 |
| Adapted-arm trainable parameters | 3,551,619 of 21,597,699 total |
| Selection | Best validation macro-F1 checkpoint |
| Gradient checks | Finite head gradients; only allowed encoder blocks/norm updated |

A smaller encoder learning rate aims to adjust useful pretrained features gradually. Freezing most layers reduces training cost and limits how much the representation can drift. This is ordinary supervised partial fine-tuning, not LoRA, full-model pretraining, self-training or distillation.

![Actual DINO training loss and validation learning curves](figure/05_technical_10_learning_curves.png)
**Figure 9. Actual DINO training loss and validation learning curves**


Frozen CE ran 30 epochs and selected epoch 22. Adaptation stopped after 21 epochs and selected epoch 13. Their macro-F1 values are 44.16% and 47.64%. The matched change is +3.48 points, with a group-bootstrap 95% interval of +2.07 to +4.97. Both still recover **0 of 49** no-visible examples. Improving a weak matched control is useful research evidence but does not establish a usable grader.

The logistic CLS probe and frozen neural CE head are different downstream training procedures. Their scores should not be described as a pure freeze/unfreeze comparison; the controlled adaptation comparison is **within 11.2**.

## 3. SYSTEM REQUIREMENTS AND DESIGN

The Android client must accept a photo from camera or gallery and run the relevant detectors without a network connection. It must report the result in source-image coordinates, keep local scan history and expose a deliberate action for sharing. Android packages the shared React interface and supplies the camera permission, inference and storage bridges. The separate clinic API and portal support a LAN demonstration with their own persistence and staff workflow. This distinction determines what can be accepted from emulator evidence.

![The two Android routes and local results workflow.](figure/06_05_android.jpg)
**Figure 10. The two Android routes and local results workflow.**

### Android architecture and operation

Installable arm64 debug prototype. The patient sees two choices only: **Bệnh răng** or **Thẩm mỹ răng**. Each choice routes one photo through every specialist in that group and combines the findings and bounding boxes. Patients never select individual labels.

**Table 9. Android architecture and operation.**
| Patient choice | Models run automatically |
|---|---|
| Bệnh răng | Caries, calculus, gingival appearance |
| Thẩm mỹ răng | Crowding, spacing |

Inference runs locally with ONNX Runtime. The new React interface is the Android launcher. Its **Take or choose a photo** control opens Android's file/camera picker; the chosen image is passed to the ONNX bridge without sending it to a server. Patients can reopen and delete analyzed images from **My cases → Photo history**. The current clinic roles and appointment records are an on-device prototype; the React clinic case flow is not yet connected to the companion API.

#### Clinic interface

The launcher opens the English patient and clinic interface from `../web-demo` in Android WebView. Gradle bundles its scripts, styles, fonts and images in the APK. The four roles share local case and calendar state on this device. In **Start photo check**, the user can switch between the rear and front camera, capture a frame, or choose a gallery image; all models for the selected group run locally through the ONNX bridge. Camera access is requested by Android only when the user opens the preview. The legacy native scanner Activity and its image-share route have been removed from the APK; Kotlin provides the model runtime, file chooser, camera permission bridge and local scan store.

#### Build and install

The current debug APK is `app/build/outputs/apk/debug/app-debug.apk`. It bundles five FP32 ONNX graphs; the latest build is about 148 MB. No quantized graph is included yet. Do not describe this build as a release-signed or quantized app.

From the repository root in PowerShell:

```powershell
./clinic-system/android-app/build-local.ps1
./.venv/work/android-tools/sdk/platform-tools/adb.exe install -r clinic-system/android-app/app/build/outputs/apk/debug/app-debug.apk
```

The default build targets arm64 Android phones and tablets. For a local x86_64 emulator smoke build only, pass `-PdentalselfieTestAbi=x86_64` to Gradle. That creates an emulator-only APK and leaves the default phone ABI unchanged. Emulator checks do not establish phone performance. The Android-to-clinic emulator results and camera limitation are documented in the E2E report.

The local build uses the Android SDK, JDK and Gradle installed under `.venv/work/android-tools/`. To recreate the model assets, run `export_models.py`; source checkpoint hashes are pinned in `models/manifest.json`, and each ONNX parity/export receipt is in `models/exports.json`. The current receipt compares each model on five approved demo photos (25 model-photo pairs total); this checks runtime output equivalence, not model accuracy. The exported graphs are fixed-size batch-one deployment copies with embedded NMS; they do not replace the research checkpoints.

An INT8 QDQ screen was completed on 25 November. The graphs became 68.8-73.1% smaller, but desktop CPU latency did not improve consistently and the calculus, crowding and spacing candidates changed detection counts on the five-photo smoke set. None was promoted; the APK still bundles FP32. See the full quantization report. Do not claim Android speed or accuracy gains from this workstation-only screen.

#### Patient flow

1. Open **Start photo check**, then choose the dental-health or smile-alignment group.
2. Open the rear camera, switch to the front camera if needed, or choose an image in Android's picker.
3. All specialist models for that group run locally. The result preserves the photo's aspect ratio, lets the patient tap a marked box or area chip, and shows its model label and score.
4. In **My cases → Photo history**, reopen the original and its findings or delete it from this device.
5. To ask the dentist about a real scan, enter a question and explicitly consent. The photo then appears to the dentist role on this device; the dentist can save a reply and the patient can reopen it in **My cases → Shared with clinic**. This local review does not send data to another device or service.

An empty model result means only that no region was marked in that image. Display scores are model scores, not calibrated disease probabilities. The app describes detections as visual suggestions, not a diagnosis.

#### Offline and clinic boundaries

Inference, patient photo history and consented photo review do not require a server. The React patient/dentist photo review, reception and appointment workflows store their state on this device. They are not connected to the companion clinic API and do not sync to other devices.

The demo API and portal are unauthenticated and are for synthetic or explicitly consented demonstration data on a trusted LAN only. Do not expose port 8765 to the internet or use it as a production patient-record service. See `Clinic system README` and `PRODUCT_PLAN.md`.

#### Verified device and remaining deployment work

The current arm64 APK was built and installed on the API 35 emulator. The launcher opens `ClinicActivity` with the new React interface; the legacy native scanner Activity and share alias have been removed. Emulator checks verified the patient home, persistent photo history, reopening a saved image with two ONNX boxes, and deleting one history item. Prior offline inference checks are in the E2E report. Physical-camera behavior, OnePlus Ace 5 performance and a React-to-clinic API handoff remain unverified.

## 4. DATASETS AND PREPARATION

![Data audit and grouped split workflow.](figure/07_02_data_split.png)
**Figure 11. Data audit and grouped split workflow.**

### Fixed source protocol

#### 1.1 Intended application and implemented research tasks

The intended input is an ordinary phone photograph of visible teeth and accessible oral surfaces. The research currently separates **caries localization** from **gingival appearance grading**. The datasets do not provide complete cross-disease annotations, so an image from one source must not be treated as a negative for the other disease.

**Table 10. Intended application and implemented research tasks.**
| Task | Input used in experiments | Output | Evaluation |
|---|---|---|---|
| Caries detection | Complete source photograph | Boxes for visible_caries | mAP50, mAP50-95 and annotation-relative precision/recall |
| Gingival detection | Complete source photograph | Boxes with three appearance groups | Detection AP; localization and classification jointly matter |
| Gingival ROI classification | Annotation-defined local crop; sometimes paired context | No-visible, mild or marked appearance | Accuracy, macro-F1, per-class recall and ordinal diagnostics |
| Phone feasibility | Future ordinary local captures | Candidate boxes and qualitative review | No accuracy without independent reference annotations |

An annotation-provided crop removes the need to find the region. Consequently crop-classification accuracy cannot be compared directly with detector AP or interpreted as end-to-end application performance.

#### 1.2 Fixed sources and provenance

**Table 11. Fixed sources and provenance.**
| Source | Role | Provenance |
|---|---|---|
| D1: [Zenodo 14827784](https://doi.org/10.5281/zenodo.14827784), `Dataset.zip` | Caries images and rectangle annotations | Publisher MD5 verified; immutable original archive retained |
| D2: [Mendeley 3253gj88rr v1](https://doi.org/10.17632/3253gj88rr.1), *A dental intraoral image dataset of gingivitis for image captioning* | Gingival photographs and region annotations | User-downloaded original RAR; local SHA-256 recorded; no publisher checksum available in project metadata |

The recorded source metadata declares CC BY 4.0. Attribution is retained in derived datasets. Alternative oral datasets discussed initially were not silently substituted into these experiments. Sources contain supported clinical photography and have not been established as a phone-selfie population.

#### 1.3 Audit, exclusions and normalization

**Table 12. Audit, exclusions and normalization.**
| task | source_images | retained_candidates | excluded_images |
| --- | --- | --- | --- |
| caries | 6265 | 2175 | 4090 |
| gum | 1096 | 1067 | 29 |

![Dataset retention and split](figure/08_01_data_retention_and_splits.png)
**Figure 12. Dataset retention and split**



**Table 13. Audit, exclusions and normalization.**
| Audit operation | Reason and implementation |
|---|---|
| Archive verification | Preserve immutable source bytes and checksum provenance |
| Annotation schema and overlays | Check class meanings, coordinate conventions, actual geometry and representative overlays before remapping |
| Missing annotations | Quarantine; do not invent healthy labels |
| Unknown shapes/classes and invalid geometry | Record reasons; do not silently clip or guess semantics |
| Exact and near duplicates | Inspect conflicts and observable source constraints before split assignment |
| RGB preparation | JPEG quality 95, 4:4:4, maximum edge 1280; no upsampling or augmentation during normalization |
| Orientation | Retain supported stored orientation after checks; quarantine unresolved nonstandard EXIF rotations |

Recorded exclusion reasons:

**Table 14. Audit, exclusions and normalization.**
| task | reasons | images |
| --- | --- | --- |
| caries | invalid_box_geometry | 14 |
| caries | missing_annotation_not_a_negative | 4038 |
| caries | nonstandard_exif_orientation_requires_review | 5 |
| caries | unknown_caries_shape_or_class | 38 |
| gum | exact_duplicate_annotation_conflict | 28 |
| gum | invalid_box_geometry | 1 |

Reasons can overlap on one image. In particular, caries reason counts must not be summed as if they were mutually exclusive. The authoritative excluded-image total is 4,090. The 28 gingival exact-duplicate annotation conflicts were excluded in their entirety.

#### 1.4 Label mapping

**Table 15. Label mapping.**
| Source annotation | Prepared label | Interpretation |
|---|---|---|
| Caries D/d rectangle | visible_caries | Positive annotated region; missing boxes do not establish absence |
| Gingival source 0/1 | Excluded from grading | Jaw ROIs rather than target appearance classes |
| Gingival source 2 | 0: no_visible_inflammation | Source-defined visible appearance, not a verified healthy diagnosis |
| Gingival source 3/4 | 1: mild_inflammation | Merged source appearance group |
| Gingival source 5/6 | 2: marked_inflammation | Merged source appearance group |

The ordering motivates an ordinal-learning hypothesis. It does not imply equally spaced clinical severity measurements or complete periodontal diagnosis.

#### 1.5 Locked splits and observation units

**Table 16. Locked splits and observation units.**
| task | split | images | groups | boxes |
| --- | --- | --- | --- | --- |
| caries | test | 326 | 188 | 952 |
| caries | train | 1522 | 887 | 4651 |
| caries | val | 327 | 189 | 1054 |
| gum | test | 160 | 160 | 1920 |
| gum | train | 747 | 747 | 8969 |
| gum | val | 160 | 160 | 1920 |

Approximately 70/15/15 splits were constructed with seed 42 and observable grouping constraints. They differ from the source providers' original splits. Source filenames, original split names, raw/prepared hashes and annotation provenance remain traceable. Original-source directory names such as `Test` do not alone identify membership in the project's held-out test partition; the locked manifest does.

Grouping uses available filenames, hashes and conservative visual constraints. Verified patient IDs are unavailable: **patient independence is not claimed**. Multiple gingival crops from one photograph are correlated observations.

#### 1.6 From whole images to paired ROI views

![From whole images to paired ROI views](figure/33_inline_05.png)
**Figure 13. From whole images to paired ROI views**

Notebook 05 generated **10,889 train/validation ROI pairs and 21,778 views**: 8,969 training ROIs and 1,920 validation ROIs. The held-out test was not used for this ROI derivation. Context is auxiliary; the label belongs to the central ROI.

**Table 17. From whole images to paired ROI views.**
| split | class_name | crops | groups |
| --- | --- | --- | --- |
| train | no_visible_inflammation | 210 | 87 |
| train | mild_inflammation | 3829 | 592 |
| train | marked_inflammation | 4930 | 651 |
| val | no_visible_inflammation | 49 | 23 |
| val | mild_inflammation | 932 | 132 |
| val | marked_inflammation | 939 | 133 |

![Class support](figure/09_02_gingival_class_support.png)
**Figure 14. Class support**



The initial pipeline cropped after whole-image preparation at maximum edge 1280. The later audit found median training ROI dimensions of about 100 by 102 pixels at that stage versus 569 by 582 pixels in original-source coordinates. Notebook 08 therefore extracted raw-source crops before resizing to 224. Crop identities, labels and split membership were held fixed; the raw-source dataset contains 10,889 local crops.

#### 1.7 Training and evaluation contract

Training augmentation is applied only to training inputs; validation uses deterministic preprocessing. ROI models use RGB tensors and ImageNet normalization. Exact recipes vary by experiment and are recorded in notebooks: early comparisons should not be described as perfectly controlled where augmentation, seed or stopping settings differ.

Macro-F1 gives each of the three classes equal weight; accuracy weights each crop equally and is dominated by the two common classes. Balanced accuracy is mean class recall. AP evaluates detection across confidence thresholds and overlap criteria. A fixed-confidence precision/recall table answers a different question from AP.

Detailed sources: data card, source config, label mapping, ROI config.

### Bounding boxes: converting labels into pixels

A bounding box is a rectangle enclosing an annotated target. `xyxy` represents its left, top, right and bottom coordinates. YOLO text labels use normalized center and size: `(class, cx, cy, w, h)` with coordinates relative to image width `W` and height `H`.

```text
x1 = (cx - w / 2) * W        y1 = (cy - h / 2) * H
x2 = (cx + w / 2) * W        y2 = (cy + h / 2) * H
```

Example for a hypothetical 1,000 x 800 image: `(cx=.5, cy=.5, w=.2, h=.25)` gives `(400, 300, 600, 500)`, a 200 x 200 region. This arithmetic example is not an annotation from the dataset.

For the real validation example below, the original-source integer crop bounds are **[1944, 1323, 2615, 1925]**. The box is a verified source annotation, not a model prediction. The crop ID is `0115edb823d4b9eee24f_00`; it was selected as the first validation row before inspecting predictions.

![Real source image, annotated box and crop](figure/10_technical_01_bbox_crop.png)
**Figure 15. Real source image, annotated box and crop**


We reject invalid annotation geometry rather than silently clipping it. Floating boundaries become integer crop bounds using floor for left/top and ceil for right/bottom, preserving the annotated extent. Image orientation and source dimensions must agree with the annotation before conversion.

### Cropping and context: what exactly changes?

**Cropping** selects pixels within a rectangle. It removes unrelated background and makes the model focus on the annotated tissue. **Context expansion** keeps the same center but enlarges width and height by 1.5, exposing nearby anatomy. Both views are resized to 224 x 224, so the context view trades local detail for a wider field of view.

```text
local_width = x2 - x1                  local_height = y2 - y1
context_width = 1.5 * local_width      context_height = 1.5 * local_height
context_center = local_center
```

![Actual prepared-parent local and context views](figure/11_technical_02_context.png)
**Figure 16. Actual prepared-parent local and context views**


If an expanded rectangle extends outside the image, the implementation creates a canvas filled with RGB `(128,128,128)` and pastes the available intersection at the appropriate offset. This preserves requested geometry. It differs from accepting an invalid source annotation: an intentionally expanded context may exceed image boundaries, but the original annotation must be valid.

```python
# Teaching equivalent of the geometry; production code records bounds and padding.
left, top, right, bottom = requested_bounds
canvas = Image.new("RGB", (right - left, bottom - top), (128, 128, 128))
intersection = (max(0, left), max(0, top), min(image.width, right), min(image.height, bottom))
canvas.paste(image.crop(intersection), (intersection[0] - left, intersection[1] - top))
view = canvas.resize((224, 224), Image.Resampling.BILINEAR)
```

See [roi.py](../src/dentalselfie/roi.py) for the implemented, validated pipeline. This rectangular-to-square resize changes aspect ratio; we keep it fixed within comparisons rather than claiming anatomy is geometrically unchanged.

### Why revisit the original source resolution?

The initial prepared image pipeline limits the longest edge to 1,280 pixels, without upscaling, and saves JPEG at quality 95. Small gingival regions can become much smaller before their eventual resize to 224. Resizing later cannot recover detail that was already discarded.

![Why revisit the original source resolution?](figure/34_inline_06.png)
**Figure 17. Why revisit the original source resolution?**

![Same region through the old and original-source paths](figure/12_technical_03_resolution.png)
**Figure 18. Same region through the old and original-source paths**


The replacement preserves ROI identity, labels and split assignments. Notebook 08 checks source correspondence before writing crops; 09.1 compares old and raw crops under a matched training configuration. This is **source-detail preservation**, not super-resolution or AI-generated enhancement. The observed macro-F1 change is 56.61% to 57.26%; the uncertainty interval includes zero, so we do not claim a proven large gain.

### Training augmentation: flipping, rotating and changing appearance

Augmentation applies random, label-preserving changes during training so that a model sees more than one exact pixel arrangement of each example. It creates alternative views, not new independently annotated patients.

![Actual train image with deterministic transform examples](figure/13_technical_04_augmentation.png)
**Figure 19. Actual train image with deterministic transform examples**


**Table 18. Training augmentation: flipping, rotating and changing appearance.**
| Operation | Baseline configuration / illustration | Intended effect | Tradeoff |
| --- | --- | --- | --- |
| Resize | 224 x 224, bilinear | Fixed tensor shape | May distort aspect ratio |
| Horizontal flip | Probability 0.5 | Reduce dependence on left/right layout | Appropriate only if the target label is invariant |
| Small rotation | Random angle in [-7, +7] degrees, gray fill | Tolerate modest camera roll | Large angles or borders can become artificial cues |
| Brightness / contrast | Jitter magnitude 0.10 | Reduce sensitivity to exposure | Can change apparent inflammation cues |
| Saturation / hue | Magnitudes 0.08 / 0.02 in 6.x | Mild color variation | Color is medically relevant; keep perturbations small |
| Validation transforms | Resize, tensor conversion, normalization only | Deterministic comparison | No random augmentation during scoring |

The figure fixes individual transform values for explanation. Training samples random values; operations can be composed. The later 07 and 11.2 configurations do not simply inherit every 6.x color transform. Therefore cross-stage result differences cannot all be attributed to architecture alone.

These illustrations transform already-cropped classifier inputs. For full-image detector training, an image transformation must transform its bounding boxes consistently; rotating an image while leaving boxes unchanged corrupts supervision.

### Tensor conversion and normalization

An RGB image is initially `H x W x 3`, with integer values 0-255. Tensor conversion produces a floating-point array `3 x H x W` with values 0-1. A batch of 32 images has shape `32 x 3 x 224 x 224`.

```python
# Equivalent normalization, shown explicitly for teaching.
x = np.asarray(image, dtype=np.float32) / 255.0
x = x.transpose(2, 0, 1)
mean = np.array([0.485, 0.456, 0.406])[:, None, None]
std = np.array([0.229, 0.224, 0.225])[:, None, None]
x = (x - mean) / std
```

![RGB channels and normalized value distribution](figure/14_technical_05_tensor.png)
**Figure 20. RGB channels and normalized value distribution**


The fixed ImageNet statistics align inputs with the pretrained ResNet/DINO encoder conventions used here. Negative normalized values are expected; they mean a channel value lies below its reference mean. Normalization does not whiten teeth or remove disease. These are fixed constants, not statistics estimated from validation or test.


### Calculus data preparation

**Table 19. Calculus data preparation.**
| Source | Annotation available | Use |
|---|---|---|
| Singh868 D3 v1 | Multi-class oral-disease boxes | Extract calculus boxes for the original full-image benchmark. |
| oralhygienedetection2 v1 | Close-up photos with calculus boxes | Build a separate positive-only crop benchmark. |
| Additional screened calculus exports | Source boxes | Supplement training after comparison to the validation views. |
| PKNU | Image-level positive/normal labels | Investigate negative training and weak supervision. Pseudo-boxes were experimental training targets. |

[Original Kaggle data](https://www.kaggle.com/datasets/singh868/multi-class-oral-disease-detection-dataset) · Additional-source preparation record · PKNU source record

The task is class-specific localization. The output is a normalized box on the image. The source label coverage determines which images can support evaluation. Positive-only snapshots provide little information about false alarms on mouths with no calculus.

### Calculus data preparation

The early YOLOv8s run reached 78.03% mAP50. Inspection showed repeated scenes on both sides of the split. Notebook 14.8 kept validation fixed and removed connected training members. It grouped identical file hashes, matching pre-export filenames and near-identical image hashes (dHash distance ≤4), including transitive connections.

**Table 20. Calculus data preparation.**
| D3 membership | Photos | Boxes | Connected groups |
|---|---:|---:|---:|
| Retained train | 350 | 3,022 | 201 |
| Retained validation | 239 | 1,498 | 145 |
| Excluded train | 496 | 2,876 | 108 |

![Candidate repeated scenes](figure/15_candidate_pairs.png)
**Figure 21. Candidate repeated scenes**



The close-up pipeline screened flip and other visual correspondences. The retained benchmark has 156 training crops from 20 groups and 127 validation crops from 12 groups, each with one annotated box. The final dual-view experiment used 97 full training images and 26 full validation images. The two validation views may overlap. Additional-source screening removed entire matching stem groups when SIFT/RANSAC found at least eight inliers against close-up validation. Both missed matches and over-exclusions are possible.

Grouped membership and recipe · Screened close-up counts · Additional-source selection

### Crowding data preparation

GigiKita photographs and FIPDZ annotations supply the main task. OCCLSAL ORTHO AI supplied an earlier occlusal-view pilot with only 38 validation images. The source box conventions and views differ. Crowding is a region label, not a per-tooth measurement.

![Source annotation example](figure/16_crowded_teeth_fipdz_v1_train_overlay.jpg)
**Figure 22. Source annotation example**

### Crowding data preparation

Duplicate grouping and label-conflict screening preceded the GigiKita lock. The training base has 5,516 images. Primary validation has 1,357. The extra FIPDZ training package contains 267 screened images and 451 target boxes. The base manifest starts with 44d39f85 and the add-on manifest with 31612fb7. Freeze the image paths and annotation policy when comparing checkpoints. A secondary quality cohort contains 765 of the validation images.

Preserve the unopened source test split. Repeated selection on development validation limits the interpretation of the final score.

Experiment evidence

### Spacing data preparation

The fixed project benchmark uses the prepared [DentalSelfie Visible Alignment v2 dataset](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-visible-alignment-v2). The underlying source project is [Okasha Dental on Roboflow](https://universe.roboflow.com/okasha/dental-ktzqf). The later GHQWDO v2 data contributed training crops only. See the source audit and box-size distribution.

The project target is the source class gap_or_spacing. Midline diastema is one possible appearance within this broader target. Source labels do not measure the gap in millimetres. Photos include close-up mouth views, full faces and screenshots. Early Teeth Gap pilots and the later fixed project benchmark have different support.

![Source annotation example](figure/17_dental_app_v8_spacing_train_focus.jpg)
**Figure 23. Source annotation example**

### Spacing data preparation

The source package has 15,034 train images and 477 validation images. Removing four overlapping train frames leaves 15,030 training images and 8,223 target boxes. The locked 477 include 150 positive images and 215 boxes. At 640 pixels the median validation box is about 16 pixels wide. Use the 473-image sensitivity view as a secondary check. Neither view establishes patient independence.

Preserve the unopened source test split. Repeated selection on development validation limits the interpretation of the final score.

Experiment evidence

## 5. EXPERIMENTAL PROTOCOL

A comparison begins by naming the dataset revision, split, evaluation view and unit of observation. The recorded training recipe and seed identify the run. Change the factor under study while holding the validation view fixed. Where a different evaluator was necessary, interpret the values within that comparison. Thresholded precision and recall characterize a particular operating point. AP characterizes performance over confidence thresholds. Detecting a region in a full image and assigning a grade to an already extracted crop are distinct tasks.

In repeated validation experiments, selecting models against one cohort can bias the final estimate. The held-out source tests remain reserved. Exact hashes and near-duplicate groups address known image overlap, with patient independence reported only when established by the source. The spacing recall gate is an example of a decision rule that was declared before assessing the candidate.

![Image counts from the original prepared split manifest.](figure/18_supervisor_splits.png)
**Figure 24. Image counts from the original prepared split manifest.**

## 6. MODEL DEVELOPMENT AND RESULTS

![Model progression from the initial research phase.](figure/22_03_model_progression.png)
**Figure 25. Model progression from the initial research phase.**

### Caries experiments

Start with the pretrained YOLOv8n detector. Change the architecture to YOLO26n while retaining the task, prepared source and validation manifest. The two shared training notebooks also contain a separate gingival task. Recover the completed v4 checkpoints from the [results package](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-yolo-v4-results). Notebook 10.2 reuses both weights across clean, blurred, darkened and JPEG-compressed copies of the same photos.

**Table 21. Caries experiments.**
| Notebook | Experiment or processing task |
|---|---|
| 03_yolov8n_baseline | 03_yolov8n_baseline |
| 04_yolo26n_comparison | 04_yolo26n_comparison |
| 10_2_caries_full_image_audit | 10.2 Caries full-image audit |

### Caries evaluation

**Table 22. Caries evaluation.**
| Clean source validation | mAP50 | mAP50–95 | Matched / 1,054 at confidence 0.25 |
|---|---:|---:|---:|
| YOLOv8n | 93.54% | 72.73% | 1,002 |
| YOLO26n | 94.12% | 73.01% | 906 |

Select YOLO26n for the ranked detection metrics. At a fixed confidence cutoff, it missed 148 annotations versus 52 for v8n. Blur reduced its matched count to 845 even though mAP50 remained 93.74%. The operating threshold therefore matters to a live capture demo. The experiment measures source-image performance under synthetic degradation. Performance on independent phone photographs remains unknown.

![Clean and degraded validation and threshold trade-off](figure/19_06_caries_robustness_and_operating_point.png)
**Figure 26. Clean and degraded validation and threshold trade-off**


Evaluation protocol and matching counts · Checkpoint recovery

![Controlled experiments on gingival appearance crops.](figure/25_06_roi_experiments.png)
**Figure 27. Controlled experiments on gingival appearance crops.**

### Gingiva experiments

#### 1. Classify a known ROI

The scratch CNN achieved 71.61% accuracy but zero recall on the no-visible class. Scratch ResNet18 raised macro-F1 from 48.32% to 55.42%. The pretrained control isolated the effect of initialization. Context fusion and ordinal loss then tested whether surrounding tissue and ordered grades helped. M4 reached 49.48% macro-F1. Re-extracting original-resolution crops and class-balanced cross entropy gave the strongest observed macro-F1. Frozen foundation features and partial adaptation tested whether representations could improve on that result. Use 09.3 v3 for the full probe.

**Table 23. Classify a known ROI.**
| Notebook | Experiment or processing task |
|---|---|
| 05_error_audit_and_roi_data | 05 — Validation evidence and paired gingival ROI preparation |
| dentalselfie-06-1-cnn | DentalSelfie 6.1 - Custom CNN Baseline |
| dentalselfie-06-2-resnet18-scratch | DentalSelfie 6.2 - ResNet18 from Scratch |
| dentalselfie-06-3-resnet18-pretrained | DentalSelfie 6.3 - ImageNet Pretrained ResNet18 |
| 07_1_context_gated_fusion | DentalSelfie 7.1: Context and Gated Fusion |
| 07_2_ordinal_combined_method | DentalSelfie 7.2: Ordinal and Combined Method |
| 08_source_resolution_and_error_audit | 08 - Original-source ROI preparation and error audit |
| 09_1_resolution_control | DentalSelfie 09.1 Resolution Control |
| 09_2_imbalance_ablation | DentalSelfie 09.2 Imbalance Ablation |
| 09_3_foundation_feature_probe | DentalSelfie 09.3 Foundation Feature Probe |
| 10_1_gingival_failure_audit | 10.1 Gingival failure audit |
| 11_1_dinov3_patch_probe | 11.1 DINOv3 spatial patch pooling |
| 11_2_dinov3_partial_adaptation | 11.2 DINOv3 partial fine-tuning |
| 12_1_research_evidence_synthesis | 12.1 Research evidence synthesis |

#### 2. Localize a binary target on a full image

15.1–15.3 compare compact detectors, then inspect failures on no-visible regions. Later notebooks examine region filtering, external MIO healthy examples, transfer, joint training and weak labels. Image-level evidence and box-level evidence are recorded separately. This index lists the purpose of each file. The selected completed runs and evaluation evidence appear in the next stage.

**Table 24. Localize a binary target on a full image.**
| Notebook | Experiment or processing task |
|---|---|
| 15_1_binary_gingival_data | 15.1 - Binary gingival data preparation |
| 15_2n_binary_gingival_yolov8n | 15.2n - Binary gingival YOLOv8n |
| 15_2s_binary_gingival_yolov8s | 15.2s - Binary gingival YOLOv8s |
| 15_3_binary_gingival_error_audit | 15.3 - Binary gingival detector error audit |
| 15_4_grade0_review | 15.4 - Grade-0 gingival review packet |
| 15_5_gingival_roi_filter | 15.5 — Gingival detector with an ROI classification filter |
| 15_6_mio_healthy_split | 15.6 - Healthy gingiva image preparation |
| 15_7_gingiva_healthy_adapt | 15.7 adapt - Healthy-image negatives for gingival detection |
| 15_7_gingiva_healthy_mixed | 15.7 mixed - Healthy-image negatives for gingival detection |
| 15_8_mio_image_classifier | 15.8 MIO image-level gingivitis classifier |
| 15_9_mio_d2_joint | 15.9 - Cross-domain gingivitis image classification |
| 15_9_mio_d2_transfer | 15.9 - Cross-domain gingivitis image classification |
| 15_10_mio_d2_mobilenetv3 | 15.10 - MobileNetV3 cross-domain gingivitis classifier |
| 15_11_gum_weak_mio | 15.11 - Weakly supervised MIO-positive adaptation for gingivitis detection |
| 15_12_gum_weak_balanced | 15.12 - Weak gingivitis detection: balanced |
| 15_13_gum_weak_consensus | 15.13 - Weak gingivitis detection: consensus |

### Gingiva evaluation

**Table 25. Gingiva evaluation.**
| Question | Selected model | Validation result |
|---|---|---|
| Grade a known ROI | Raw crop, ResNet18 with class-balanced cross entropy (09.2 R2) | 57.40% macro-F1, 69.11% accuracy across 1,920 ROIs |
| Locate source-positive regions | YOLOv8n v4 | 95.45% mAP50 and 55.78% mAP50–95 across 160 photos and 1,870 boxes |

The ROI result narrowly exceeded ordinary cross entropy at 57.26% macro-F1. For localization, YOLOv8s v3 reached 95.19% / 56.33% with a 22.50 MB checkpoint versus 6.23 MB for v8n. At confidence 0.25, both detectors overlapped all 49 no-visible validation regions. Every validation image contained at least one positive region, preventing estimation of whole-image specificity. Present the selected detector as a localization demonstration. A clinical severity prediction or image-level healthy verdict requires additional evidence.

![ROI comparison including minority recall](figure/20_03_roi_results_and_minority_recall.png)
**Figure 28. ROI comparison including minority recall**


[Detector v4](https://www.kaggle.com/code/trihuynhviprovcl/dentalselfie-gum-binary-v8n-20261117/versions/4) · [Detector v3](https://www.kaggle.com/code/trihuynhviprovcl/dentalselfie-gum-binary-v8s-20261117/versions/3) · Binary error audit · ROI evidence

![Calculus evaluation across crop and full-image views.](figure/26_07_calculus_views.png)
**Figure 29. Calculus evaluation across crop and full-image views.**

### Calculus experiments

**Table 26. Calculus experiments.**
| Decision | Experimental question | Evidence used |
|---|---|---|
| Re-establish the baseline | How much does capacity matter after grouping? | At 640 px, matched 60-epoch v8n/v8s runs achieved 49.25/49.33% mAP50. Training support and optimizer also changed relative to the historical 78.03% run. |
| Improve small-region detection | Does the model need a finer feature map, higher input resolution or tiles? | P2, 960 px, sliced training and SAHI inference each probe a different cost/detail trade-off. |
| Vary model and supervision | Can loss design, alternative architectures, fusion or auxiliary labels help? | The inventory separates model fitting, ensemble inference and data preparation. |
| Match close-up capture | Does more exposure to close-ups improve localization while retaining full-image behavior? | Compare crop-only, mixed-domain, group-balanced and extra-data training against the same two evaluation views. |

In 14.47 the training pool combined 97 full photos and 156 unique crop photos with 89 replicated crop entries and 34 extra training photos. Replication reweighted existing groups. Generic COCO initialization, 640 px inputs, batch 16, seed 42, 150 maximum epochs, patience 30 and mosaic 0.5 were specified. The saved run completed 80 epochs. Notebook 14.48 tests transfer initialization.

#### Notebook inventory

The numbers preserve the repository's experiment sequence. Each link opens the actual notebook. The table identifies the task from the notebook heading. Execution evidence for reported metrics is linked in stage 4.

**Table 27. Notebook inventory.**
| Notebook | Task |
|---|---|
| 13_1_calculus_source_audit | 13.1 Calculus source audit |
| 14_1_calculus_baseline | 14.1 Visible calculus detection baseline |
| 14_2_calculus_split_audit | 14.2 Calculus split audit |
| 14_3_calculus_yolo26n | 14.3 Calculus detection: YOLO26n comparison |
| 14_4_calculus_yolov8n_960 | 14.4 Calculus detection at 960 pixels |
| 14_5_calculus_yolov8s | 14.5 Calculus detection: YOLOv8s capacity comparison |
| 14_7_calculus_yolov10s | 14.7 Calculus YOLOv10s paper-inspired comparison |
| 14_8_calculus_grouped_split | Conservative source-image grouping |
| 14_9n_calculus_grouped_yolov8n | YOLOv8n controlled grouped baseline |
| 14_9s_calculus_grouped_yolov8s | YOLOv8s controlled grouped baseline |
| 14_10_calculus_grouped_yolov8s_p2 | YOLOv8s with a P2 detection head |
| 14_11_calculus_grouped_yolov8s_960 | YOLOv8s grouped calculus at 960 px |
| 14_12_calculus_grouped_yolo11s | YOLO11s grouped calculus comparison |
| 14_13_calculus_yolo11s_mosaic_half | 14.13 half - YOLO11s mosaic augmentation comparison |
| 14_13_calculus_yolo11s_mosaic_none | 14.13 none - YOLO11s mosaic augmentation comparison |
| 14_14_calculus_yolo11s_repeat | 14.14 repeat - YOLO11s calculus follow-up |
| 14_14_calculus_yolo11s_threequarter | 14.14 threequarter - YOLO11s calculus follow-up |
| 14_15_calculus_sliced | Sliced training for small calculus regions |
| 14_16_calculus_yolo26s | YOLO26s calculus detector comparison |
| 14_17_calculus_sahi_inference | SAHI sliced inference on fixed calculus validation |
| 14_18_oralhygiene_data_audit | Oral hygiene calculus data audit |
| 14_19_oralhygiene_data_preparation | Screen and prepare additional calculus training images |
| 14_20_calculus_oralhygiene_mixed | 14.20 mixed - Screened calculus source experiment |
| 14_20_calculus_oralhygiene_transfer | 14.20 transfer - Screened calculus source experiment |
| 14_21_oralhygiene_benchmark_preparation | A grouped close-up calculus benchmark |
| 14_22_calculus_crop_yolo11s | Close-up calculus source-specific detector |
| 14_23_calculus_crop_v8s_p2 | Close-up calculus with a P2 small-region detector |
| 14_24_calculus_weighted_box_fusion | Weighted box fusion for calculus |
| 14_25_additional_calculus_preparation | Prepare additional calculus-positive training images |
| 14_26_calculus_additional_mixed | Additional calculus sources: mixed |
| 14_27_calculus_additional_continued | Additional calculus sources: continued |
| 14_28_calculus_rtdetr | Calculus detection with rtdetr |
| 14_29_calculus_yolov9c | Calculus detection with yolov9c |
| 14_30_calculus_inner_ciou | Calculus detection with inner_ciou |
| 14_31_calculus_wise_iou_v1 | Calculus detection with wise_iou_v1 |
| 14_32_pknu_data_preparation | Prepare a PKNU calculus image-label development set |
| 14_33_calculus_pknu_negative | PKNU calculus adaptation: negative |
| 14_34_calculus_pknu_weak | PKNU calculus adaptation: weak |
| 14_35_calculus_source_yolo11s | Source-specific grouped calculus benchmark: yolo11s |
| 14_36_calculus_source_yolo26s | Source-specific grouped calculus benchmark: yolo26s |
| 14_37_calculus_focused_yolo11s | Bounded source-specific calculus benchmark: yolo11s |
| 14_38_calculus_focused_yolo26s | Bounded source-specific calculus benchmark: yolo26s |
| 14_39_calculus_dual_validation_yolo11s | Two-domain calculus validation: yolo11s |
| 14_40_calculus_dual_validation_yolo26s | Two-domain calculus validation: yolo26s |
| 14_41_calculus_crop_dual_validation_yolo11m | Two-domain calculus validation: yolo11m |
| 14_42_calculus_crop_dual_validation_yolo26s | Two-domain calculus validation: yolo26s |
| 14_43_calculus_mixed_dual_validation_yolo26s | Two-domain calculus validation: yolo26s |
| 14_44_calculus_mixed_dual_validation_yolo11s | Two-domain calculus validation: yolo11s |
| 14_45_calculus_balanced_yolo26s | Two-domain calculus validation: yolo26s |
| 14_46_calculus_balanced_transfer_yolo26s | Two-domain calculus validation: yolo26s |
| 14_47_calculus_extra_coco_yolo26s | Two-domain calculus validation: yolo26s |
| 14_48_calculus_extra_transfer_yolo26s | Two-domain calculus validation: yolo26s |

### Calculus evaluation

**Table 28. Calculus evaluation.**
| Model and evaluation view | Images | mAP50 | mAP50–95 |
|---|---:|---:|---:|
| YOLOv8n, grouped D3 full photos | 239 | 49.25% | 21.08% |
| YOLOv8s, grouped D3 full photos | 239 | 49.33% | 22.15% |
| YOLO26s extra-COCO, close-ups | 127 | **81.11%** | 33.80% |
| YOLO26s extra-transfer, same close-ups | 127 | 79.83% | **35.39%** |
| YOLO26s extra-COCO, small full-photo view | 26 | 52.26% | 24.93% |
| YOLO26s mixed-dual, small full-photo view | 26 | 54.50% | 24.60% |

![Grouped detector learning curves](figure/21_grouped_learning_curves.png)
**Figure 30. Grouped detector learning curves**



The extra-COCO checkpoint achieved 77.79% precision and 70.87% recall on close-ups. Tighter IoU requirements lowered its average precision to 33.80%. Extra-transfer produced stronger localization under that stricter metric. Close-up validation selected the checkpoint and was reused during development. These measurements do not establish performance on independent phone photos.

#### Reproduce the selected run

1. Open 14.47 on Kaggle. Attach the Singh868 D3 source and derived inputs containing the screened crop manifest (or `calculus_crop_benchmark.zip`) and the additional-source manifest (or `calculus_additional_sources.zip`).
2. Run the input and checksum cells first. The full-image manifest starts with `831e8768` and the crop manifest with `4978269c`. The notebook embeds the exact manifests or verifies their full hashes. Check all four split counts against the run summary.
3. Run training or recover the saved checkpoint to repeat validation only. The archived checkpoint SHA-256 is `fe444c5929aa9b03f2076c043bebfcf4c61aae87af434a08695e04a6295e7387`. The repository has no verified remote kernel version receipt for this run. Results from fresh training may differ.
4. Evaluate both views at 640 px. Present input type, image count, metric and checkpoint together. Before claiming performance on ordinary mobile captures, evaluate a separate labeled phone-photo cohort with positive and negative examples.

14.47 recorded summary · 14.48 recorded summary · Mixed-dual summary · Grouped baseline results · Artifact recovery notes

![Checkpoint selection for crowding and spacing on fixed validation views.](figure/27_08_alignment_selection.png)
**Figure 31. Checkpoint selection for crowding and spacing on fixed validation views.**

### Crowding experiments

One model change and one data change can be traced separately. The GigiKita YOLO11s baseline reached 67.26% / 31.24%. The locked YOLO26s reached 68.75% / 31.33%. Adding screened FIPDZ images to YOLO26s at 640 pixels, seed 42, for 35 epochs raised both metrics. Fusing multiple models produced a different tradeoff under the common COCO evaluator. Separate model and evaluator choices when presenting that result.

The early audit and camera-view pilots are shared by both alignment labels. The register describes the purpose of each notebook. Completion and measured results are established by the linked result receipts.

**Table 29. Crowding experiments.**
| Notebook, in numeric order | Task |
|---|---|
| 16_1_alignment_source_audit | Alignment source and box audit |
| 16_2_frontal_yolo11_baseline | Frontal alignment detector |
| 16_2b_frontal_alignment_comparison | YOLO11s capacity comparison |
| 16_2c_frontal_alignment_comparison | YOLO11n occlusal initialization comparison |
| 16_3_occlusal_source_baseline | Occlusal alignment source benchmark |
| 16_4_frontal_pilot_audit | Frontal alignment pilot preparation |
| 16_5_n960_occlusal_comparison | n960 - Occlusal alignment comparison |
| 16_5_s_occlusal_comparison | s - Occlusal alignment comparison |
| 16_6_occlusal_error_audit | Alignment validation error audit |
| 16_7_frontal_annotation_pilot | Frontal alignment annotation pilot |
| 16_8_frontal_review_readiness | Frontal review readiness |
| 16_9_frontal_candidate_expansion | OMNI frontal candidate expansion and split audit |
| 16_10_agent_visual_annotation_pilot | Visual target annotation pilot |
| 16_11_agent_active_review | Agent visual review: model miss and explicit negative |
| 16_12_agent_review_manifest | Consolidate provisional visual review |
| 16_13_midline_seam_review | Midline seam review batch |
| 16_14_visual_negative_review | Explicit visual negative review |
| 16_15_local_phone_alignment_probe | Local Phone-Photo Alignment Transfer Probe |
| 16_16_roboflow_candidate_audit | Roboflow candidate audit and two-class package |
| 16_17_visible_yolo11n_baseline | YOLO11n visible alignment baseline |
| 16_18_visible_yolo11s_comparison | YOLO11s matched capacity comparison |
| 16_19_visible_cross_view_transfer | Occlusal-to-visible cross-view transfer |
| 16_20_external_candidate_audit | External Alignment Candidate Audit |
| 16_21_gigikita_crowding_yolo11s_baseline | GigiKita single-class crowding baseline |
| 16_22_gigikita_crowding_yolo11s_960_resolution_control | GigiKita crowding resolution control at 960 px |
| 16_23_gigikita_crowding_matched_640_control | GigiKita crowding matched 640 px control |
| 16_24_gigikita_crowding_yolo11m_comparison | Paper-motivated YOLO11m crowding comparison |
| 16_25_gigikita_crowding_yolo11s_seed42 | Crowding YOLO11s second seed |
| 16_32_crowding_weighted_box_fusion | Weighted-box fusion for crowding |
| 16_33_crowding_yolo26s | Crowding YOLO26s architecture comparison |
| 16_35_crowding_quality_subset | Predefined image-quality development subset |
| 16_36_crowding_quality_baseline | Evaluate the quality-defined crowding subset |
| 16_38_crowding_matched_cohort_evaluation | Matched evaluation of crowding detectors on two source cohorts |
| 16_41_crowding_paper_recipe_yolo11m | Paper-motivated YOLO11m recipe for crowding |
| 16_42_crowding_fipdz_addon_yolo26s | Crowding data add-on with screened FIPDZ training images |
| 16_44_crowding_dual_validation_final | Final crowding checkpoint and dual validation audit |
| 16_49_crowding_current_wbf_comparison | Current crowding finalists: single models vs WBF |
| 16_51_crowding_tta_comparison | DS Crowding TTA Fixed 20261122 |
| 16_53_crowding_mosaic_ablation | Does removing mosaic improve crowding detection? |
| 16_54_crowding_multiscale | Multi-scale training for crowding |
| 16_55_crowding_resolution_eval | Crowding inference resolution comparison |

### Crowding evaluation

**Table 30. Crowding evaluation.**
| Locked full validation | mAP50 | mAP50–95 | Recall |
|---|---:|---:|---:|
| YOLO26s | 68.75% | 31.33% | 65.52% |
| YOLO26s + FIPDZ | **69.76%** | **32.76%** | **65.87%** |

The local CPU evaluation reproduced the selected Kaggle values. Precision fell from 71.04% to 68.46%. The secondary quality subset scored 68.45% / 33.82%. On 38 OCCLSAL images the two-class mean was 70.01% / 32.89%. Crowding alone scored 57.0% / 24.5%. FIPDZ validation reached 72.57% mAP50, but 78 of 147 images were flagged for possible overlap with GigiKita train. Keep those source-specific figures apart from the main result.

Use the linked evidence for the checkpoint hash, source cohort and evaluator before attempting a rerun. Photo deployment also requires a separate device and capture evaluation.

- Selected experiment evidence
- Additional comparison
- [Kaggle primary input or selected experiment](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-crowding-gigikita-v1/versions/1)
- [Kaggle additional input or candidate experiment](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-fipdz-crowding-train-addon-v1/versions/2)
- Project checkpoint and reproduction register

The multi-scale checkpoint exported to Android scored 69.80% / 32.92% on 1,357 primary images. Its matched fixed-size arm scored 68.31% / 32.04%. The run did not qualify for a seed repeat. Run receipt.

### Spacing experiments

A high-resolution P2 head, sliced inference and transfer from tooth anatomy explored feature detail and scale. The most informative paired comparison fixed the detector, initialization, assignments, classification and schedule while replacing half of the CIoU localization term with normalized Wasserstein distance. The scale of 17.79 pixels came from train boxes. A later data-only arm extracted one 320-pixel target-centered crop and placed it on a 640-pixel canvas, preserving target size. After excluding partial targets and duplicates it added 536 crops with 662 boxes.

The early audit and camera-view pilots are shared by both alignment labels. The register describes the purpose of each notebook. Completion and measured results are established by the linked result receipts.

**Table 31. Spacing experiments.**
| Notebook, in numeric order | Task |
|---|---|
| 16_1_alignment_source_audit | Alignment source and box audit |
| 16_2_frontal_yolo11_baseline | Frontal alignment detector |
| 16_2b_frontal_alignment_comparison | YOLO11s capacity comparison |
| 16_2c_frontal_alignment_comparison | YOLO11n occlusal initialization comparison |
| 16_3_occlusal_source_baseline | Occlusal alignment source benchmark |
| 16_4_frontal_pilot_audit | Frontal alignment pilot preparation |
| 16_5_n960_occlusal_comparison | n960 - Occlusal alignment comparison |
| 16_5_s_occlusal_comparison | s - Occlusal alignment comparison |
| 16_6_occlusal_error_audit | Alignment validation error audit |
| 16_7_frontal_annotation_pilot | Frontal alignment annotation pilot |
| 16_8_frontal_review_readiness | Frontal review readiness |
| 16_9_frontal_candidate_expansion | OMNI frontal candidate expansion and split audit |
| 16_10_agent_visual_annotation_pilot | Visual target annotation pilot |
| 16_11_agent_active_review | Agent visual review: model miss and explicit negative |
| 16_12_agent_review_manifest | Consolidate provisional visual review |
| 16_13_midline_seam_review | Midline seam review batch |
| 16_14_visual_negative_review | Explicit visual negative review |
| 16_15_local_phone_alignment_probe | Local Phone-Photo Alignment Transfer Probe |
| 16_16_roboflow_candidate_audit | Roboflow candidate audit and two-class package |
| 16_17_visible_yolo11n_baseline | YOLO11n visible alignment baseline |
| 16_18_visible_yolo11s_comparison | YOLO11s matched capacity comparison |
| 16_19_visible_cross_view_transfer | Occlusal-to-visible cross-view transfer |
| 16_20_external_candidate_audit | External Alignment Candidate Audit |
| 16_26_teeth_gap_data_preparation | Prepare spacing images from teeth_gap v1 |
| 16_27_teeth_gap_yolo11s_baseline | Source-specific spacing detector baseline |
| 16_28_teeth_gap_yolov8s_p2 | P2 detector for visible spacing |
| 16_29_teeth_gap_transfer_features | Spacing transfer: features |
| 16_30_teeth_gap_transfer_mapped_head | Spacing transfer: mapped_head |
| 16_31_spacing_weighted_box_fusion | Weighted box fusion for spacing |
| 16_34_spacing_yolo26s | Spacing YOLO26s architecture comparison |
| 16_37_spacing_visible_specialist | Source-defined gap or spacing specialist |
| 16_39_spacing_clean_validation_evaluation | Spacing validation sensitivity evaluation\n\nEvaluate the SHA256-verified YOLO26s specialist and YOLO11s baseline on all 477 source-validation images and a 473-image sensitivity cohort excluding the four manually adjudicated validation counterparts of known train duplicates. The 473 cohort removes those four known validation pairs; other undetected overlap may remain. Both are repeatedly used development validation, not independent tests. This evaluation runs on CPU, so do not combine its YOLO26s mAP50 directly with the prior GPU result.\n |
| 16_40_spacing_clean_train_yolo26s | Gap or spacing specialist with known-overlap train images removed |
| 16_43_spacing_paper_recipe_yolo11m | Paper-motivated YOLO11m recipe for spacing |
| 16_45_spacing_dual_validation_quality_audit | Spacing Validation Quality Audit |
| 16_46_spacing_source_data_audit | Spacing Source Data Audit |
| 16_47_spacing_yolov8_p2_full_split | Matched YOLOv8s vs YOLOv8s-P2 for Spacing |
| 16_48_spacing_sahi_inference | Full-frame versus SAHI sliced inference for spacing |
| 16_50_spacing_tta_comparison | DS Spacing TTA Fixed 20261122 |
| 16_52_spacing_sliced_training_comparison | Full-frame training vs sliced training for spacing |
| 16_56_spacing_error_audit | Spacing error audit |
| 16_57_iop_compass_center_audit | Spacing: IOP-Compass Frontal Data Audit |
| 16_58_iop_spacing_geometry_review_queue | Spacing: Geometry-Based Candidate Review |
| 16_59_iop_train_review_atlas | IOP-Compass training-only visual review atlas |
| 16_60_iop_cross_source_overlap_audit | IOP-Compass vs locked validation overlap audit |
| 16_61_yolo26_seg_to_detect_transfer_smoke | YOLO26-seg to YOLO26-detect transfer smoke |
| 16_62_spacing_iop_anatomy_transfer | IOP Tooth-Mask Anatomy Pretraining vs Matched Spacing Baseline |
| 16_63_spacing_prediction_error_audit | Spacing Prediction Error Audit |
| 16_64_spacing_ciou_nwd_ablation | CIoU vs CIoU-NWD Spacing Regression |
| 16_65_spacing_validation_atlas_and_artifact_collection | Spacing Validation Review Atlas and Artifact Collection |
| 16_66_spacing_full_vs_camera_ready_evaluation | Full Validation vs Camera-Ready Subgroup |
| 16_67_spacing_train_addon_ablation | Train-only external-data adaptation for tooth spacing |
| 16_68_dentalmate_v3_train_valid_audit | DentalMate v3 Train/Validation Audit |
| 16_69_ghqwdo_v2_spacing_audit | Dental Disease v2 Diastema Data Audit |
| 16_70_spacing_context_crop_ablation | Scale-preserving context crops for diastema detection |
| 16_71_spacing_train_addon_quality_filter | Train-only spacing add-on quality filter |
| 16_72_spacing_screened_addon_ablation | Train-only screened-data adaptation for tooth spacing |
| 16_73_spacing_negative_filter_ablation | Train-only negative-label filtering for tooth spacing |
| 16_74_spacing_auxiliary_detection | Auxiliary malposition supervision for spacing detection |

### Spacing evaluation

**Table 32. Spacing evaluation.**
| Primary validation, 477 images | mAP50 | mAP50–95 | Recall |
|---|---:|---:|---:|
| Anatomy transfer + CIoU | 57.09% | 22.42% | 53.02% |
| **Anatomy transfer + CIoU–NWD** | **60.68%** | **24.29%** | **59.53%** |
| Same loss + GHQWDO crops | 62.29% | 24.75% | 57.67% |

The loss change gained 3.59 points of mAP50 and 6.51 points of recall. The crop candidate gained another 1.61 points of mAP50, but recall fell 1.86 points relative to the selected reference, exceeding the preset 1.5-point allowance. On the 473-image view the selected model reached 60.33% / 24.10%. The 22-image P2 pilot is a different benchmark.

Use the linked evidence for the checkpoint hash, source cohort and evaluator before attempting a rerun. Photo deployment also requires a separate device and capture evaluation.

- Selected experiment evidence
- Additional comparison
- [Kaggle primary input or selected experiment](https://www.kaggle.com/code/hngphc73/ds-spacing-ciou-nwd-ablation)
- [Kaggle additional input or candidate experiment](https://www.kaggle.com/code/hngphc73/ds-spacing-context-crop-ablation)
- Project checkpoint and reproduction register

![Detector metrics on their respective source-validation cohorts.](figure/23_supervisor_detectors.png)
**Figure 32. Detector metrics on their respective source-validation cohorts.**


![Gingival crop classification and minority recall.](figure/24_03_roi_results_and_minority_recall.png)
**Figure 33. Gingival crop classification and minority recall.**

## 7. IMPLEMENTATION AND DEPLOYMENT

The build packages signed debug Android artifacts assembled with the five fixed-size FP32 model exports. The export receipts record source checkpoint hashes, model class names, input geometry and parity checks. The research archive remains the checkpoint source of record. The user selects a group. The local bridge runs each relevant specialist, maps results back to image coordinates and returns boxes for display. The camera workflow uses a captured frame for the result, including the mirrored orientation of the front preview.

A separate clinic workflow provides staff review and scheduling with shared demo data on a trusted local network. The on-device review workflow uses local records. The validation reported in this thesis distinguishes those paths and does not infer patient outcomes from API responses or screenshots.

![Checkpoint export and acceptance checks for offline Android inference.](figure/28_09_export_acceptance.png)
**Figure 34. Checkpoint export and acceptance checks for offline Android inference.**

### 7.1 Deployment artifacts

### Quantization screening and retained FP32 deployment

#### Question

Can static post-training INT8 quantization reduce the five Android detector graphs without changing useful outputs or improving CPU inference time?

#### Method

The experiment used ONNX Runtime 1.24.4 static QDQ quantization: signed symmetric S8S8, per-channel Conv weights, MinMax calibration. It quantized Conv operations only. Calibration samples were selected deterministically (seed 42, up to 128 per model) from the training partitions listed below. No validation or test images were used for calibration. Five approved demo photos were used only for output comparison and local workstation timing.

The script is `clinic-system/android-app/quantize_models.py`. Candidate graphs and full hash/sample receipts are deliberately under the ignored `.venv/work/android-quantization/` folder; the APK continues to use the pinned FP32 graphs.

#### Results

**Table 33. Results.**
| Label | FP32 ONNX | INT8 candidate | Size reduction | Demo detection-count mismatches | Desktop CPU median, FP32 -> INT8 |
|---|---:|---:|---:|---:|---:|
| Caries | 9.84 MB | 3.07 MB | 68.8% | 0 / 5 | 16.0 -> 39.2 ms |
| Gingival appearance | 12.27 MB | 3.50 MB | 71.5% | 0 / 5 | 32.9 -> 51.5 ms |
| Calculus | 38.14 MB | 10.28 MB | 73.0% | 4 / 5 | 51.1 -> 89.5 ms |
| Crowding | 38.11 MB | 10.25 MB | 73.1% | 2 / 5 | 72.5 -> 72.4 ms |
| Spacing | 38.14 MB | 10.28 MB | 73.0% | 1 / 5 | 68.0 -> 108.0 ms |

Calibration used 128 images for caries (100 positive, 28 negative), gingival appearance (128 positive), calculus (128 positive), and crowding (64 positive, 64 negative); spacing had 119 available positive training images. Some source training sets contain no annotated negatives, which is recorded rather than repaired by inventing labels.

#### Decision

**Do not promote any INT8 candidate into the APK.** All candidates reduced graph size, but most were slower on the developer workstation CPU. Calculus, crowding and spacing changed detection counts on demo examples. These five examples are a smoke comparison, not a representative accuracy evaluation; no AP or accuracy conclusion follows from them. Desktop timings are not Android measurements.

The current APK therefore remains the larger FP32 build. A future quantized build requires fixed-validation AP/recall comparison for every label and measurement on the actual target Android device. In particular, the current evidence does not support promising a smaller-and-faster app.

#### Reproduction

From the repository root, run:

```powershell
./.venv/Scripts/python.exe clinic-system/android-app/quantize_models.py
```

The script verifies each pinned FP32 ONNX hash, records hashes for selected train images and candidate graphs, and never overwrites APK assets. `receipt.json` contains the full per-image output and timing records.

## 8. VERIFICATION AND ACCEPTANCE

### Recorded emulator verification

#### Environment and scope

- Android 15 / API 35, x86_64 Pixel 6 emulator, run headless on the development workstation.
- The emulator APK was built with `-PdentalselfieTestAbi=x86_64`. This is a test-only ABI; the deliverable APK remains arm64.
- Only repository demo images were used. No owner or pilot photos were used.
- This verifies workflow and packaging. Emulator timings are not OnePlus Ace 5 or tablet performance evidence, and predictions are not clinical accuracy evidence.

#### Two patient choices run their complete groups

The patient screen exposes two choices only. Selecting one changes the photo guide and runs every specialist in that group without asking the patient to pick disease labels.

**Table 34. Two patient choices run their complete groups.**
| Patient choice | Models executed | Demo result | Local elapsed time shown by emulator |
|---|---|---|---:|
| `Bệnh răng` | Caries, calculus, gingival appearance | 1 caries box (score 0.87), 1 calculus box (0.30), no gingival suggestion; all three model summaries were visible | 935 ms |
| `Thẩm mỹ răng` | Crowding, spacing | No crowding suggestion, 1 spacing box (score 0.337); both model summaries were visible | 1,178 ms |

For this offline pass, Android Wi-Fi was disabled, the clinic API process was stopped, and `adb reverse` had been removed. Both groups still loaded the bundled ONNX models and returned boxes from the Android process. The visible scores are model scores, not probabilities or diagnoses.

Screenshots are retained in the local ignored folder `.venv/work/android-emulator-tests/`: `home-polished.png`, `disease-offline-final.png`, and `aesthetics-final.png`.

#### Patient-to-clinic handoff

For a separate connected pass, a local FastAPI service used an isolated SQLite folder under `.venv/work/android-emulator-tests/clinic-data`. The emulator reached it through an ADB reverse port. The patient explicitly accepted consent and submitted the `07_midline_diastema.jpg` repository demo photo with its spacing suggestion.

- Created case: `DS-244FD45150`, status `Chờ nha sĩ xem`.
- Finding received: spacing / `Khe thưa`, score 0.3368, normalized box coordinates.
- The service re-encoded the image as JPEG and removed EXIF; the stored file has no EXIF entries.
- The staff workflow then posted a dentist review and proposed appointment `APT-205636A772` for `Thứ Sáu · 09:30` through the same API routes used by the portal.
- Android opened the patient-safe follow-up, displayed the clinician note and slot, and confirmed the appointment. The final follow-up status was `confirmed`; its response contains no photos.

This run exercises the Android-to-API upload and API-to-Android reply. The staff mutations in this specific run used API requests; the portal UI has a separate recorded headless Edge smoke in `docs/STATUS.md`.

#### Camera and physical-device limits

The headless AVD did not expose an available CameraX camera. Photo selection and inference worked; camera capture on physical hardware remains unverified in this pass. ADB currently lists no physical tablet, so the final arm64 APK has not been installed after the compact header fix and the tablet-to-laptop workflow is still pending. Do not substitute emulator results for a physical camera or OnePlus Ace 5 performance check.

#### Reproduction

The default artifact is still arm64:

```powershell
./clinic-system/android-app/build-local.ps1
```

For emulator-only testing, use the same Gradle environment set by `build-local.ps1` and add:

```powershell
-PdentalselfieTestAbi=x86_64
```

The Gradle property accepts only `arm64-v8a` and `x86_64`; omitting it keeps the phone/tablet build arm64. The current final arm64 APK at report time is 147,976,754 bytes, SHA-256 `22a56d0207b07602f92cd45b1f1bad1bfa4d6ce5579e4b13a49a67a8d4594231`; APK v2 signature verification passes and all five ONNX assets match their export hashes.

### 8.2 Acceptance checklist

**Table 35. Acceptance checklist.**
| Requirement | Evidence | State |
|---|---|---|
| Reproduce a selected validation run | Locked splits, notebook and receipt | Documented per task |
| Route both patient choices locally | Android 15 emulator | Demonstrated |
| Compare ONNX and source-model output | Export receipts on approved examples | Recorded parity check |
| Verify front and rear capture on target handset | Physical-device protocol | Pending documented measurements |
| Establish independent phone accuracy | Consented dataset with reference annotations | Pending evaluation |

For the committee demonstration, use approved demo photos. Open the Android patient interface, select dental health and import a photo. Inspect marked regions and open the result from local history. Repeat for smile alignment. If showing the separate LAN prototype, demonstrate the patient-safe handoff and staff review with demo records. Record the APK version, Android environment and example before each demonstration. The observed emulator route supports prototype acceptance, while a hardware-camera verification requires the target device.

## 9. DISCUSSION AND CONCLUSION

The project established reproducible research workflows across five visible targets and delivered a prototype capable of on-device image analysis. The strongest source validation is found in caries detection and annotated gingival-region localization. Gingival grading exposed the effect of class imbalance and calculus exposed a substantial change across camera views. Crowding demonstrated how train-only additions can be compared against a fixed reference. The spacing study showed the practical reason for judging gains in AP together with recall.

Clinical and patient-independent performance remains open. Sources differ in image view, completeness of annotation and grouping metadata. The final system therefore presents model-generated regions for review. A follow-up study should freeze input and inference settings, collect consented and independently annotated phone images, report separate capture conditions, record device latency and assess localization and false positives across subgroups.

## REFERENCES

1. Zenodo dataset 14827784, Dataset.zip, original caries source.
2. Mendeley Data, dataset 3253gj88rr, version 1, intraoral gingival images.
3. Project final metric selection and reproduction map, docs/FINAL_METRIC_SELECTION_2026-11-24.md.
4. Project training playbook, docs/TRAINING_PLAYBOOK.md.
5. Project calculus grouped results, docs/reports/calculus_grouped/RESULTS.md.
6. Project crowding and spacing experiment records, docs/reports/alignment/.
7. Android model manifest and ONNX export receipts, clinic-system/android-app/models/.
8. Project notebook register, report/06_notebook_register/README.md.
9. He et al. Deep Residual Learning for Image Recognition. CVPR, 2016. https://arxiv.org/abs/1512.03385
10. Cao et al. Rank Consistent Ordinal Regression for Neural Networks. Pattern Recognition Letters, 2020. https://arxiv.org/abs/1901.07884
11. Siméoni et al. DINOv3, 2025. https://arxiv.org/abs/2508.10104

## APPENDIX A. REPRODUCTION AND CHECKPOINT PROVENANCE

### Final metric selection 2026-11-24

**Evidence cutoff:** 24 November 2026. This document selects the strongest already-collected result per task while preserving the dataset, view, evaluator and validation limitations. A score is never detached from its evaluation cohort.

#### Decision summary

**Table 36. Decision summary.**
| Task / label | Selected headline | Secondary high result | Reporting decision |
|---|---|---|---|
| Caries detection | YOLO26n: **94.12% mAP50 / 73.01% mAP50-95** | YOLOv8n: 93.54% / 72.73% | Use YOLO26n on the 327-image source validation. Call this source-validation performance, not phone or clinical accuracy. |
| Gingival-region detection | YOLOv8n: **95.45% / 55.78%** | YOLOv8s: 95.19% / **56.33%** | Use YOLOv8n if selecting on mAP50; mention v8s has slightly higher stricter mAP50-95. Validation contains no fully negative images. |
| Calculus detection | Close-up crop model YOLO26s extra-COCO: **81.11% / 33.80%** on 127 crop images | YOLO26s extra-transfer: 79.83% / **35.39%** on the same crop view | Present as a close-up crop result only. Do not claim 81.11% on full-mouth photos. See full-image scores and limitations below. |
| Crowding detection | YOLO26s + screened FIPDZ train add-on: **69.76% / 32.76%** on all 1,357 GigiKita validation images | OCCLSAL YOLO11n two-class mean: **70.01% / 32.89%**, but only 38 images (6 diastema and 36 crowding boxes) | Headline for the main crowding task is 69.76% on full GigiKita. Report 70.01% only as a small, occlusal source-specific result. Do not headline FIPDZ 72.57% because of cross-split overlap. |
| Spacing / diastema detection | YOLO26s + CIoU-NWD reference: **60.68% / 24.29%**, recall 59.53%, primary 477-image view | Context-crop candidate: **62.29% / 24.75%**, recall 57.67%, same view | Keep the reference as selected model. Report the higher candidate as not promoted because recall fell 1.86 pp beyond the preset gate. |
| Gingival appearance ROI classification (three classes) | R2 raw-crop + class-balanced CE: **57.40% macro-F1**, 69.11% accuracy | R1 raw-crop CE: 57.26% macro-F1 | R2 is the highest observed macro-F1 by 0.14 pp, a near-tie on a reused validation set. Describe as exploratory and not a reliable clinical classifier. |

All detector pairs are shown as **mAP50 / mAP50-95**. Do not rank values across labels as if each label used the same dataset or evaluation design.

#### Per-task evidence and caveats

#### 1. Caries

- Best source-validation model: YOLO26n, **94.12% mAP50 / 73.01% mAP50-95**.
- Cohort: 327 validation images and 1,054 annotations; test images were not opened.
- At fixed confidence 0.25 and IoU 0.5 on clean images, YOLO26n precision/recall were 87.62%/85.96%; YOLOv8n was 78.71%/95.07%. AP alone does not choose the desired operating point.
- Synthetic blur, darkening and JPEG tests are robustness probes, not phone-domain validation. The annotation set has no small boxes under the audit definition.
- Evidence: `FINDINGS_2026-10-22.md`, notebook `10_2_caries_full_image_audit.ipynb`.

#### 2. Gingival-region detection

- Best mAP50: YOLOv8n, **95.45% mAP50 / 55.78% mAP50-95**; YOLOv8s reaches 95.19%/56.33%.
- Cohort: 160 images and 1,870 boxes; no fully annotation-negative images.
- Therefore the result measures localization on source-annotated regions. It does not establish image-level specificity on normal-mouth photos.
- Evidence: `BASELINE_RESULTS.md`, Kaggle v4 for v8n and v3 for v8s.

#### 3. Calculus

The calculus branch has materially different evaluation views, so show the input view next to the metric:

**Table 37. Calculus.**
| Evaluation view | Strongest relevant result | Support | Interpretation |
|---|---|---:|---|
| Close-up crops | YOLO26s extra-COCO: 81.11% / 33.80%; YOLO26s extra-transfer: 79.83% / 35.39% | 127 crop images | Highest scores are crop-domain metrics. Checkpoint selection used the reused close-up validation. The two variants trade mAP50 against mAP50-95. |
| Small full-image view in dual-view study | YOLO26s mixed-dual: 54.50% / 24.60% | 26 images | Small support; checkpoint selection was on the close-up view, so this is a secondary view, not the primary selected validation. |
| Conservative grouped full-image benchmark | YOLOv8s: 49.33% / 22.15% | 239 images | Larger, duplicate-grouped source validation; best defensible general full-image reference in the written grouped report. |

The highest value to present is **81.11%**, but only with the explicit caption “close-up crop validation, 127 images.” For a whole-image claim, use the grouped 239-image score and disclose its limitations. The validation domains were reused in model development, may overlap one another, and patient independence is unverified. The historical 78.03% calculus score used confirmed repeated scenes across train/validation and a different training protocol; do not use it as the clean benchmark.

Evidence: `calculus_grouped/RESULTS.md`, `data/runs/calculus_extra-coco-26_v1/summary.json`, `data/runs/calculus_extra-transfer-26_v1/summary.json`, `data/runs/calculus_mixed_dual_yolo26s_v1/summary.json`.

#### 4. Crowding

**Table 38. Crowding.**
| Result | Metric | Cohort and decision |
|---|---|---|
| Main selected result | YOLO26s + screened FIPDZ add-on: **69.76% / 32.76%** | Full 1,357-image GigiKita validation; best single-model headline for the main task. |
| OCCLSAL two-class mean (crowding alone: 57.0% / 24.5%) | YOLO11n: **70.01% / 32.89%** | Only 38 validation images, with 6 diastema and 36 crowding boxes; occlusal view. Report as secondary, small-support result. |
| FIPDZ source validation | YOLO11m: **72.57% / 39.97%** | 147 images; 78 were flagged as cross-split duplicate candidates against GigiKita training. Not an independent validation; never use as headline. The post-hoc remaining 69-image subset scored 71.93%/40.45%, also not a final estimate. |

The current matched COCO-evaluator re-run gives the FIPDZ single model 68.69%/32.87% and WBF 69.73%/31.31%. These values are internally comparable within that notebook but not numerically interchangeable with the historical Ultralytics 69.76%/32.76% result. If discussing WBF, use the common COCO table only.

Evidence: `CROWDING_FIPDZ_ADDON_DUAL_VALIDATION_2026-11-21.md`, `CROWDING_SPACING_DATA_AUDIT_2026-11-21.md`, `OCCLUSAL_BASELINE_RESULTS.md`, `CROWDING_CURRENT_WBF_RESULTS_2026-11-22_V2.md`.

#### 5. Spacing / diastema

**Table 39. Spacing / diastema.**
| Result | Precision | Recall | mAP50 | mAP50-95 | Decision |
|---|---:|---:|---:|---:|---|
| YOLO26s + CIoU-NWD | 66.34% | 59.53% | 60.68% | 24.29% | Current selected reference on fixed primary validation of 477 images. |
| Add train-only context crops | 70.82% | 57.67% | **62.29%** | **24.75%** | Highest AP candidate on the same primary view; not promoted because recall decreased by 1.86 percentage points, exceeding the predeclared 1.5 pp limit. |

Sensitivity view (473 images) is 60.33%/24.10% for the reference and 62.11%/24.67% for the crop arm; recall again falls by 1.87 pp. Neither view is an independent clinical test, and validation membership/labels remain frozen.

Evidence: `SPACING_CIOU_NWD_RESULTS_2026-11-23.md`, `SPACING_CONTEXT_CROP_ABLATION_RESULTS_2026-11-24.md`.

#### 6. Gingival appearance classifier

- Best observed: R2 raw-crop ResNet18/class-balanced CE, **57.40% macro-F1**, 69.11% accuracy, 60.16% balanced accuracy.
- R1 raw-crop CE is nearly tied at 57.26% macro-F1; the +0.14 pp difference does not establish robust superiority.
- Three classes: no-visible, mild, marked. R2 recalls: 40.82% / 63.41% / 76.25%. Minority no-visible performance remains weak.
- These are ROI classification metrics and are not comparable to detector mAP. Extensive validation reuse and only 49 no-visible validation ROIs limit the conclusion.
- Evidence: `ROI_09_COMBINED_FINDINGS_2026-10-22.md`, notebook `09.3` valid version v3.

#### Presentation wording

Use “best observed validation result” or “development-set result,” then name the dataset, view, image count and metric. Reserve “test performance,” “clinical accuracy,” “patient-independent” and “phone performance” for an untouched, appropriately labeled evaluation that supports those claims. Keep the negative results and the crowding overlap finding in the methods/limitations slides.

![Interpreting validation results across cohorts.](figure/35_inline_07.png)
**Figure 35. Interpreting validation results across cohorts.**

#### Reproduction map: source data, Kaggle inputs, notebooks and result records

Use the **local executed notebook** as the readable experiment protocol and the version-pinned result record as the evidence. Kaggle dataset links below identify reusable inputs; original publisher data and licenses remain the provenance authority. Kaggle kernel versions are not all published in one receipt, so this table states exact kernel slugs only where the checked result record provides them. Do not guess missing versions: use the linked report, `docs/KAGGLE.md`, and the run receipt.

**Table 40. Reproduction map: source data, Kaggle inputs, notebooks and result records.**
| Task / selected result | Data to attach or retrieve | Notebook(s) to follow | Exact output/evidence |
|---|---|---|---|
| Caries YOLO26n | Project-prepared data: [Kaggle `trihuynhviprovcl/dentalselfie-data-v1`, v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-data-v1); original source D1, Zenodo 14827784 `Dataset.zip` | `notebooks/03_yolov8n_baseline.ipynb` (baseline), `notebooks/04_yolo26n_comparison.ipynb` (model comparison), `notebooks/10_2_caries_full_image_audit.ipynb` (selected checkpoint re-evaluation/stress audit) | `docs/reports/post09/FINDINGS_2026-10-22.md`; Kaggle output package [YOLO v4 results v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-yolo-v4-results). Prepared-data publication receipt: `docs/reports/data_preparation/kaggle_upload_receipt.json`. |
| Gingival-region YOLOv8n | Same prepared data v1; original source D2, Mendeley 3253gj88rr v1 | `notebooks/gingivitis/15_1_binary_gingival_data.ipynb`, `15_2n_binary_gingival_yolov8n.ipynb`, `15_2s_binary_gingival_yolov8s.ipynb`, `15_3_binary_gingival_error_audit.ipynb` | `docs/reports/gingivitis_binary/BASELINE_RESULTS.md`; run folders `data/runs/gum_binary_v8n_v4/` and `data/runs/gum_binary_v8s_v3/`. Kaggle input dataset slug/version in `docs/reports/data_preparation/kaggle_upload_receipt.json`. |
| Calculus close-up YOLO26s extra-COCO | Original D3: [Kaggle `singh868/multi-class-oral-disease-detection-dataset`](https://www.kaggle.com/datasets/singh868/multi-class-oral-disease-detection-dataset); project source audit/preparation and crop/dual-view manifests are under `docs/reports/calculus_grouped/` | `notebooks/calculus/14_47_calculus_extra_coco_yolo26s.ipynb`; compare with `14_48_calculus_extra_transfer_yolo26s.ipynb` and dual-view methods `14_41`-`14_46` | `data/runs/calculus_extra-coco-26_v1/summary.json`, `data/runs/calculus_extra-transfer-26_v1/summary.json`, `data/runs/calculus_mixed_dual_yolo26s_v1/summary.json`; grouped full-image reference `docs/reports/calculus_grouped/RESULTS.md`. |
| Crowding YOLO26s + screened FIPDZ | GigiKita v1 plus FIPDZ v1 are source archives; prepared model inputs are recorded in `docs/reports/alignment/` manifests and Kaggle staging receipts. Do not attach frozen FIPDZ validation as a clean test. | `notebooks/alignment/16_33_crowding_yolo26s.ipynb` (base progression), `16_42_crowding_fipdz_addon_yolo26s.ipynb` (screened add-on), `16_44_crowding_dual_validation_final.ipynb` (selected run comparison); OCCLSAL secondary: `notebooks/alignment/16_3_occlusal_source_baseline.ipynb` | `docs/reports/alignment/CROWDING_FIPDZ_ADDON_DUAL_VALIDATION_2026-11-21.md`; run `data/runs/crowding_fipdz_addon_yolo26s_20261121/`. OCCLSAL evidence: `docs/reports/alignment/OCCLUSAL_BASELINE_RESULTS.md`. |
| Spacing YOLO26s + CIoU-NWD (selected) and context-crop candidate | Project fixed spacing data and locked validation; external GHQWDO v2 is train-only in the context experiment. The exact manifest/input hashes are printed in the reports and notebook cells. | `notebooks/alignment/16_64_spacing_ciou_nwd_ablation.ipynb` (selected reference), `16_70_spacing_context_crop_ablation.ipynb` (higher-AP candidate, not promoted); negative controls `16_67`, `16_72`, `16_73` | `docs/reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md`; `SPACING_CONTEXT_CROP_ABLATION_RESULTS_2026-11-24.md`; Kaggle run `hngphc73/ds-spacing-context-crop-ablation` v1. |
| Three-class gingival ROI classifier | [Paired ROI dataset `trihuynhviprovcl/dentalselfie-gum-roi-v1`, v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-roi-v1); raw-crop dataset [v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-raw-roi-v1) | `05_error_audit_and_roi_data.ipynb`, `dentalselfie-06-1-cnn.ipynb`, `dentalselfie-06-2-resnet18-scratch.ipynb`, `dentalselfie-06-3-resnet18-pretrained.ipynb`, then `09_1_resolution_control.ipynb`, `09_2_imbalance_ablation.ipynb`, `09_3_foundation_feature_probe.ipynb` | `docs/reports/training/ROI_09_COMBINED_FINDINGS_2026-10-22.md`; exact valid 09.3 run is version v3, not cancelled v4. Kaggle publication/versions: `docs/reports/training/roi_recovery_publication.json`. |

#### Clone-to-reproduce checklist

1. Clone the public GitHub repository and read `README.md`, `docs/STATUS.md`, `docs/AGENT_HANDOFF.md`, `docs/KAGGLE.md`, this selection record, then the cited task report.
2. Set up Python 3.11 and Kaggle CLI as described in `docs/AGENT_HANDOFF.md`. Authenticate locally; never commit `kaggle.json`, API tokens or `.env` files.
3. Download only the published input dataset and version named in the report/receipt. For example:

   ```powershell
   kaggle datasets download -d trihuynhviprovcl/dentalselfie-data-v1 -p .venv/work/kaggle/data --unzip
   kaggle datasets download -d trihuynhviprovcl/dentalselfie-gum-roi-v1 -p .venv/work/kaggle/roi --unzip
   kaggle datasets download -d singh868/multi-class-oral-disease-detection-dataset -p .venv/work/kaggle/calculus --unzip
   ```

4. Verify manifest SHA-256, image/label counts, class order and archive/source checksums against that experiment's report before training. Do not substitute the latest dataset version for a pinned older version.
5. Open the exact notebook listed above. Read its Markdown cells, confirm Kaggle input paths and `data.yaml`, GPU/seed/config, and execute only the intended training cells. For final reproduction, use a fresh run directory and record the new Kaggle kernel slug/version; never overwrite the archived run.
6. Retrieve outputs with the **exact kernel version** from the report using `kaggle kernels output <owner>/<slug> -p .venv/work/kaggle/<run-output>`. Compare `summary.json`, checkpoint hash, manifest hash and metrics with the archived record. A different environment/evaluator can produce slightly different values; document it rather than silently substituting results.
7. Do not open source test partitions or use phone/pilot images in public packages. For spacing/crowding, preserve the project validation manifests exactly. For calculus, state whether inference input is a crop or full image.

The repository contains archived Kaggle output for some tracks but not a complete remote kernel URL/version receipt for every historical run. The notebooks and local run summaries remain the source of technical details; where the kernel slug/version is absent, the operator must locate the matching run in Kaggle account history from notebook title/date and then record the exact version before claiming bit-for-bit reproduction.

#### Artifact-level reproduction and weight recovery

This section distinguishes **reproducing a metric** (rerun inference on the exact validation set) from **retraining a weight** (rerun the notebook from the pinned train data and configuration). A metric cannot be exactly reproduced from a notebook alone if the checkpoint, validation manifest, package versions or evaluator are missing.

#### Artifact map for selected checkpoints

**Table 41. Artifact map for selected checkpoints.**
| Task | Selected checkpoint (local collected copy) | Weight source / recovery | Verification required before using the score |
|---|---|---|---|
| Caries YOLO26n | `data/runs/E1_full_v4/experiments/E1_caries_seed42/weights/best.pt` | Project result bundle [Kaggle `dentalselfie-yolo-v4-results`](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-yolo-v4-results), v1; Kaggle training track and notebook 04 are documented in `docs/KAGGLE.md`, `docs/reports/training/` and `data/runs/E1_full_v4/`. If only the notebook output is available, recover using the recorded 04 kernel slug and exact completed version in the E1 execution receipt. | Match checkpoint SHA to `data/runs/E1_full_v4/`, attach prepared dataset v1, keep the 327-image split hash, and run notebook 10.2's clean validation protocol. The 94.12/73.01 result is the saved-weight source-validation score. |
| Gingival-region YOLOv8n | `data/runs/gum_binary_v8n_v4/runs/gum_binary_v8n/weights/best.pt` | The source notebook is `notebooks/gingivitis/15_2n_binary_gingival_yolov8n.ipynb`; the completed run is Kaggle version 4 as recorded in `docs/reports/gingivitis_binary/BASELINE_RESULTS.md`. Use the exact kernel slug from `docs/KAGGLE.md`/publication receipt; retrieve the completed v4 output, not a newer unverified version. | Verify checkpoint SHA and prepared data manifest; validate the same 160 images / 1,870 boxes. State that there are no fully annotation-negative images. |
| Calculus close-up YOLO26s extra-COCO | `data/runs/calculus_extra-coco-26_v1/runs/calculus_dual_yolo26s/weights/best.pt` | Kaggle notebook `notebooks/calculus/14_47_calculus_extra_coco_yolo26s.ipynb`; local `summary.json` records checkpoint SHA `fe444c5929aa9b03f2076c043bebfcf4c61aae87af434a08695e04a6295e7387`. The current repo does not have a verified kernel slug/version receipt beside this run. Recover the matching completed kernel by notebook title from Kaggle history; do not guess a slug or use a later output. | Check the weight hash against `summary.json`; attach the exact source and derived crop manifests; evaluate the 127 close-up crops and report full-image metrics separately. This crop result is validation-reused and development-selected. |
| Crowding YOLO26s + screened FIPDZ add-on | `data/runs/crowding_fipdz_addon_yolo26s_20261121/best.pt` | Kaggle result package / notebook 16.42 and final dual-validation notebook 16.44 are identified in `CROWDING_FIPDZ_ADDON_DUAL_VALIDATION_2026-11-21.md`. Input dataset versions are `trihuynhviprovcl/dentalselfie-crowding-gigikita-v1/1` and `trihuynhviprovcl/dentalselfie-fipdz-crowding-train-addon-v1/2`, per the experiment index. Use the exact kernel version from its result receipt/account run history. | Compare SHA to the run manifest and reproduce the 69.76/32.76 result with the same Ultralytics evaluator on all 1,357 GigiKita validation images. Do not use FIPDZ validation to reproduce this headline. |
| Spacing YOLO26s + CIoU-NWD | Collected best checkpoint and comparison hashes are listed in `docs/reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md` and its run directory. | Kernel [`hngphc73/ds-spacing-ciou-nwd-ablation`](https://www.kaggle.com/code/hngphc73/ds-spacing-ciou-nwd-ablation), completed **v2**; notebook `notebooks/alignment/16_64_spacing_ciou_nwd_ablation.ipynb`. | Retrieve v2, verify both arm checkpoint hashes and fixed primary manifest; use the report's evaluator/settings for the 477-image result. The 473-image sensitivity cohort is a separate secondary calculation. |
| Gingival appearance three-class ROI ResNet18 | Checkpoint/prediction exports are under `data/runs/ROI_09_2_v1/` and `data/runs/ROI_09_3_v3/`; R2 selected metric is recorded in the combined findings and summary. | Public raw-crop dataset `trihuynhviprovcl/dentalselfie-gum-raw-roi-v1/1`; kernel [`trihuynhviprovcl/dentalselfie-09-2-imbalance-ablation`](https://www.kaggle.com/code/trihuynhviprovcl/dentalselfie-09-2-imbalance-ablation), v1. The result is R2 from 09.2; 09.3 valid v3 is a separate representation probe, not its source. | Use the locked 1,920 ROI manifest and original class IDs; recompute macro-F1 from the saved prediction table. Do not use 09.3 v4 (cancelled) or mix its frozen-probe result with the fine-tuned classifier. |

**Known artifact gap:** the repository's selected-result table includes strong calculus dual-view scores and a verified local checkpoint hash, but lacks a checked Kaggle kernel URL/version receipt for the 14.47 run. Treat its local output as the archived evidence; exact remote re-download requires matching it to the Kaggle account history. The caries/gingivitis training slugs should likewise be taken from their execution/publication receipts rather than guessed. Recording these missing identifiers is part of making the archive fully reproducible, not a reason to fabricate them.

#### Retrieve and verify an exact Kaggle output

Use Kaggle CLI from the project root after local authentication. Kaggle's CLI output command may return the current/latest kernel output and may ignore numeric version suffixes. First confirm the required completed version through the version-aware Kaggle API/SDK or the stored execution receipt; only retrieve when the remote version matches. Do not label an unpinned latest output as a historical run.

```powershell
# Example: retrieve output only after confirming the kernel's current version
# matches the completed version recorded in the run receipt.
kaggle kernels output hngphc73/ds-spacing-ciou-nwd-ablation -p .venv/work/kaggle/spacing-nwd-v2

# List files and inspect the result manifest before loading a weight
Get-ChildItem .venv/work/kaggle/spacing-nwd-v2 -Recurse -File
Get-Content .venv/work/kaggle/spacing-nwd-v2/comparison.json

# Verify a local checkpoint against its recorded SHA-256
(Get-FileHash .venv/work/kaggle/spacing-nwd-v2/spacing_nwd/project_best.pt -Algorithm SHA256).Hash.ToLower()
```

For a Kaggle dataset-published weight package, inspect the dataset version and file inventory using the Kaggle API/CLI before downloading, then compare the checkpoint SHA-256 to the notebook's `summary.json`/receipt. Never use a `latest` pointer to claim an old experiment was reproduced. Keep the downloaded original immutable and copy a selected checkpoint into a new local run folder only after its checksum matches.

#### Re-evaluate without retraining

1. Recover the exact `best.pt`, `summary.json`/comparison, validation manifest, label file and evaluator source from the same run version.
2. Verify all file hashes and counts. Confirm dataset version, task class mapping, image size, confidence floor, NMS IoU/max detections, evaluator implementation and validation membership against the cited report.
3. Run saved-weight validation in the matching notebook's evaluation cell or its cited collector/evaluator script. For Ultralytics, keep the installed Ultralytics version pinned to the run; for COCO comparisons use the recorded `pycocotools` protocol. Do not compare scores across these evaluator implementations as if they were identical.
4. Save a new, separate output containing predictions, metrics JSON, plots, environment versions and SHA receipts. Do not overwrite the historical artifacts.
5. Compare recalculated results to the archived values. Small numerical differences can occur with package/GPU/evaluator changes; if the difference is material, stop and compare split, annotation normalization, class ID, image resize, confidence filtering and evaluator before reporting.

#### Retrain a weight from the notebook

1. Attach the exact Kaggle dataset version and record its slug/version in notebook metadata or the run manifest. For the project-prepared data use `trihuynhviprovcl/dentalselfie-data-v1/1`; for paired/raw gingival ROIs use the specific v1 dataset named in the task row. Alignment and calculus branches use their task-specific published/source packages; do not substitute a similarly named Roboflow export.
2. Open the task notebook listed in the reproduction map. Preserve the data-preflight assertions, class names, manifest SHA, train/validation counts and locked split. Verify that source test files are absent from the attached training package.
3. Select the recorded GPU type and worker count, set the recorded seed/configuration, and run the existing notebook cells in order. Do not edit hyperparameters, validation rows or annotations and still call the result an exact reproduction.
4. Download the completed kernel output with `kaggle kernels output <owner>/<kernel-slug> -p <output-directory>`. Confirm the kernel version in Kaggle run history and save it in `execution.json`.
5. Compare `best.pt` hash, training history, args/config, metric JSON and expected checkpoint-selection epoch with the archived run. If any mismatch exists, label it a reproduction attempt or a new experiment, not the original result.

#### Annotation and metric provenance

For every metric in a presentation, retain this minimum lineage:

```text
publisher/source archive + license/version/checksum
  -> annotation format and class-ID mapping
  -> immutable source manifest + duplicate/group policy
  -> fixed train/validation membership and hashes
  -> preparation notebook + derived data checksum
  -> Kaggle dataset slug/version attached to training
  -> training notebook + kernel slug/version + configuration
  -> selected weight + SHA-256
  -> evaluation notebook/script + evaluator/version/settings
  -> metric JSON + validation cohort count + report
```

The class map, original annotations and overlays are reviewed in the label-specific audit notebooks/reports; the prepared data and upload receipts are indexed in `docs/reports/data_preparation/`. Missing labels are not negatives. Never infer a negative class from absent annotation unless that source's annotation policy confirms complete labeling for that class.

## APPENDIX B. NOTEBOOK REGISTER

### Shared

**Table 42. Shared.**
| Notebook | Task from the notebook introduction |
|---|---|
| 01_data_audit | 01 — Source Extraction and Data Audit. Establish what the two original datasets actually contain before choosing training examples. |
| 02_prepare_splits | 02 — Cleaning, Normalization and Locked Evaluation Splits. Convert only verified source annotations into two reproducible object-detection |
| 02b_upload_kaggle | 02b — Package and Publish the Prepared Data to Kaggle. Publish only the verified local outputs of notebooks 01 and 02. Both the data and |
| 03_yolov8n_baseline | 03_yolov8n_baseline. E0: reproducible YOLOv8n baseline on two GPUs |
| 04_yolo26n_comparison | 04_yolo26n_comparison. E1: modern detector under the same protocol |
| 05_error_audit_and_roi_data | 05 — Validation evidence and paired gingival ROI preparation. Can local detail, surrounding context and ordered labels improve gingival appearance grading? |
| 07_1_context_gated_fusion | DentalSelfie 7.1: Context and Gated Fusion. This controlled ablation compares a dual-view concatenation model with a learned local-context gate. Both use the same ImageNet ResNet18 encoder, split, optimizer, augmentations and seed rule. Each experiment gets one T4 GPU and trains concurrently. |
| 07_2_ordinal_combined_method | DentalSelfie 7.2: Ordinal and Combined Method |
| 08_source_resolution_and_error_audit | 08 - Original-source ROI preparation and error audit |
| 09_1_resolution_control | DentalSelfie 09.1 Resolution Control. Does extracting the same local ROI from original source pixels improve grading? Only the crop preparation changes. R1 is also the shared CE control for 09.2. |
| 09_2_imbalance_ablation | DentalSelfie 09.2 Imbalance Ablation. Compare two imbalance objectives on the fixed raw-source crops. The matched plain-CE control R1 runs independently in 09.1; it is not retrained here. Training does not require its checkpoint or metrics. |
| 09_3_foundation_feature_probe | DentalSelfie 09.3 Foundation Feature Probe. Compare fixed feature representations with the same linear classifier search budget. No encoder is fine-tuned. This is a separate probe comparison, not an architectural-only attribution because the encoders have different pretraining. |
| 10_1_gingival_failure_audit | 10.1 Gingival failure audit. Executed validation audit; no training or test evaluation. |
| 10_2_caries_full_image_audit | 10.2 Caries full-image audit. Executed existing-weight CPU inference, fixed stress tests and annotation-relative error analysis. |
| 11_1_dinov3_patch_probe | 11.1 DINOv3 spatial patch pooling. Frozen representation ablation: CLS token versus CLS concatenated with mean spatial patch features. |
| 11_2_dinov3_partial_adaptation | 11.2 DINOv3 partial fine-tuning. Matched CE classifiers: fully frozen ViT-S/16 versus final two transformer blocks plus final normalization adapted. |
| 12_1_research_evidence_synthesis | 12.1 Research evidence synthesis. An executed presentation companion for the completed study. No new model fitting. |
| 12_2_phone_photo_feasibility | 12.2 Local phone-photo feasibility. Private, local-only capture inspection and existing-weight caries inference. No training and no clinical accuracy claim. |
| dentalselfie-06-1-cnn | DentalSelfie 6.1 - Custom CNN Baseline |
| dentalselfie-06-2-resnet18-scratch | DentalSelfie 6.2 - ResNet18 from Scratch |
| dentalselfie-06-3-resnet18-pretrained | DentalSelfie 6.3 - ImageNet Pretrained ResNet18 |

### Gingivitis

**Table 43. Gingivitis.**
| Notebook | Task from the notebook introduction |
|---|---|
| 15_1_binary_gingival_data | 15.1 - Binary gingival data preparation. D2 Mendeley 3253gj88rr v1. Convert the audited three-grade gingival regions into one visible-inflammation target. Preserve original image geometry and locked group membership. Test images are not opened. |
| 15_2n_binary_gingival_yolov8n | 15.2n - Binary gingival YOLOv8n. Controlled baseline. Source-annotated gingival inflammation localization. Read dataset limitations in notebook 15.1. Training execution is a separate stage. |
| 15_2s_binary_gingival_yolov8s | 15.2s - Binary gingival YOLOv8s. Controlled baseline. Source-annotated gingival inflammation localization. Read dataset limitations in notebook 15.1. Training execution is a separate stage. |
| 15_3_binary_gingival_error_audit | 15.3 - Binary gingival detector error audit. Compare saved weights on locked D2 validation images. This diagnostic uses source severity labels and does not change model weights or thresholds. |
| 15_4_grade0_review | 15.4 - Grade-0 gingival review packet. Organize existing D2 validation evidence for region review. Source grades are retained. The gallery does not certify the clinical labels. |
| 15_5_gingival_roi_filter | 15.5 — Gingival detector with an ROI classification filter. Compare the saved YOLOv8n predictions with the same boxes filtered by the existing R1 ResNet18. Evaluate only on the locked D2 validation split. |
| 15_6_mio_healthy_split | 15.6 - Healthy gingiva image preparation |
| 15_7_gingiva_healthy_adapt | 15.7 adapt - Healthy-image negatives for gingival detection |
| 15_7_gingiva_healthy_mixed | 15.7 mixed - Healthy-image negatives for gingival detection |
| 15_8_mio_image_classifier | 15.8 MIO image-level gingivitis classifier |
| 15_9_mio_d2_joint | 15.9 - Cross-domain gingivitis image classification |
| 15_9_mio_d2_transfer | 15.9 - Cross-domain gingivitis image classification |
| 15_10_mio_d2_mobilenetv3 | 15.10 - MobileNetV3 cross-domain gingivitis classifier |
| 15_11_gum_weak_mio | 15.11 - Weakly supervised MIO-positive adaptation for gingivitis detection |
| 15_12_gum_weak_balanced | 15.12 - Weak gingivitis detection: balanced |
| 15_13_gum_weak_consensus | 15.13 - Weak gingivitis detection: consensus |

### Calculus

**Table 44. Calculus.**
| Notebook | Task from the notebook introduction |
|---|---|
| 13_1_calculus_source_audit | 13.1 Calculus source audit. Inspect the immutable public source archive and its annotation schema before training. The original test images remain unopened. |
| 14_1_calculus_baseline | 14.1 Visible calculus detection baseline. Train a reproducible YOLOv8n baseline on the public Singh868 v1 training and validation splits. A separate clinical review is required for the source labels. Metrics describe these source images. |
| 14_2_calculus_split_audit | 14.2 Calculus split audit. Inspect the baseline v3 exported positive images. Near-duplicate hashes generate candidates for visual review and do not prove identity or patient leakage. |
| 14_3_calculus_yolo26n | 14.3 Calculus detection: YOLO26n comparison. Compare with YOLOv8n version 3 using the same source, positive-only data preparation, split, input size, seed and nominal training budget. The Ultralytics version and YOLO training recipes differ, so this is a practical model comparison rather than an architecture-only ablation. |
| 14_4_calculus_yolov8n_960 | 14.4 Calculus detection at 960 pixels |
| 14_5_calculus_yolov8s | 14.5 Calculus detection: YOLOv8s capacity comparison. Compare YOLOv8s against the YOLOv8n v3 baseline on the same source and preparation. A larger model may improve localization but needs more device resources. This is an architecture-capacity experiment, not a reproduction of a clinical paper. |
| 14_7_calculus_yolov10s | 14.7 Calculus YOLOv10s paper-inspired comparison |
| 14_8_calculus_grouped_split | 14.8 - Conservative source-image grouping. Historical calculus validation contains repeated source scenes. Preserve the existing validation membership and remove connected training images. Source test remains unopened. Similarity links are conservative exclusions, not confirmed patient identities. |
| 14_9n_calculus_grouped_yolov8n | 14.9n - YOLOv8n controlled grouped baseline. Positive-only calculus localization on a conservative source-group split. Historical scores use a different split and are context only. One seed, no test evaluation. Every image and label is checked against the locally audited manifest. |
| 14_9s_calculus_grouped_yolov8s | 14.9s - YOLOv8s controlled grouped baseline. Positive-only calculus localization on a conservative source-group split. Historical scores use a different split and are context only. One seed, no test evaluation. Every image and label is checked against the locally audited manifest. |
| 14_10_calculus_grouped_yolov8s_p2 | 14.10 - YOLOv8s with a P2 detection head |
| 14_11_calculus_grouped_yolov8s_960 | 14.11 - YOLOv8s grouped calculus at 960 px |
| 14_12_calculus_grouped_yolo11s | 14.12 - YOLO11s grouped calculus comparison. Compare COCO-pretrained YOLO11s with the YOLOv8s baseline on the frozen source-group split. Keep training and validation settings identical. Model architecture and pretrained weights change together. One seed provides an exploratory comparison. |
| 14_13_calculus_yolo11s_mosaic_half | 14.13 half - YOLO11s mosaic augmentation comparison |
| 14_13_calculus_yolo11s_mosaic_none | 14.13 none - YOLO11s mosaic augmentation comparison |
| 14_14_calculus_yolo11s_repeat | 14.14 repeat - YOLO11s calculus follow-up. The seed-42 mosaic-0.5 run achieved 53.12% mAP50 and 23.42% mAP50-95 on frozen validation. This run uses mosaic 0.5 and seed 43. The repeat changes the seed while the three-quarter arm changes mosaic probability. One run cannot establish a stable advantage. |
| 14_14_calculus_yolo11s_threequarter | 14.14 threequarter - YOLO11s calculus follow-up. The seed-42 mosaic-0.5 run achieved 53.12% mAP50 and 23.42% mAP50-95 on frozen validation. This run uses mosaic 0.75 and seed 42. The repeat changes the seed while the three-quarter arm changes mosaic probability. One run cannot establish a stable advantage. |
| 14_15_calculus_sliced | 14.15 - Sliced training for small calculus regions |
| 14_16_calculus_yolo26s | 14.16 - YOLO26s calculus detector comparison. Train the newer COCO-pretrained YOLO26s architecture on the same grouped source images. Architecture, pretrained checkpoint and Ultralytics version differ from YOLO11s. Other training settings are aligned. Test remains unopened. |
| 14_17_calculus_sahi_inference | 14.17 - SAHI sliced inference on fixed calculus validation |
| 14_18_oralhygiene_data_audit | 14.18 - Oral hygiene calculus data audit |
| 14_19_oralhygiene_data_preparation | 14.19 - Screen and prepare additional calculus training images |
| 14_20_calculus_oralhygiene_mixed | 14.20 mixed - Screened calculus source experiment |
| 14_20_calculus_oralhygiene_transfer | 14.20 transfer - Screened calculus source experiment |
| 14_21_oralhygiene_benchmark_preparation | 14.21 - A grouped close-up calculus benchmark |
| 14_22_calculus_crop_yolo11s | 14.22 - Close-up calculus source-specific detector |
| 14_23_calculus_crop_v8s_p2 | 14.23 - Close-up calculus with a P2 small-region detector |
| 14_24_calculus_weighted_box_fusion | 14.24 - Weighted box fusion for calculus |
| 14_25_additional_calculus_preparation | 14.25 - Prepare additional calculus-positive training images |
| 14_26_calculus_additional_mixed | 14.26 - Additional calculus sources: mixed |
| 14_27_calculus_additional_continued | 14.27 - Additional calculus sources: continued |
| 14_28_calculus_rtdetr | 14.28 - Calculus detection with rtdetr |
| 14_29_calculus_yolov9c | 14.29 - Calculus detection with yolov9c |
| 14_30_calculus_inner_ciou | 14.30 - Calculus detection with inner_ciou |
| 14_31_calculus_wise_iou_v1 | 14.31 - Calculus detection with wise_iou_v1 |
| 14_32_pknu_data_preparation | 14.32 - Prepare a PKNU calculus image-label development set |
| 14_33_calculus_pknu_negative | 14.33 - PKNU calculus adaptation: negative |
| 14_34_calculus_pknu_weak | 14.34 - PKNU calculus adaptation: weak |
| 14_35_calculus_source_yolo11s | 14.35 - Source-specific grouped calculus benchmark: yolo11s |
| 14_36_calculus_source_yolo26s | 14.36 - Source-specific grouped calculus benchmark: yolo26s |
| 14_37_calculus_focused_yolo11s | 14.37 - Bounded source-specific calculus benchmark: yolo11s |
| 14_38_calculus_focused_yolo26s | 14.38 - Bounded source-specific calculus benchmark: yolo26s |
| 14_39_calculus_dual_validation_yolo11s | 14.39 - Two-domain calculus validation: yolo11s |
| 14_40_calculus_dual_validation_yolo26s | 14.40 - Two-domain calculus validation: yolo26s |
| 14_41_calculus_crop_dual_validation_yolo11m | 14.41 - Two-domain calculus validation: yolo11m |
| 14_42_calculus_crop_dual_validation_yolo26s | 14.42 - Two-domain calculus validation: yolo26s |
| 14_43_calculus_mixed_dual_validation_yolo26s | 14.43 - Two-domain calculus validation: yolo26s |
| 14_44_calculus_mixed_dual_validation_yolo11s | 14.44 - Two-domain calculus validation: yolo11s |
| 14_45_calculus_balanced_yolo26s | 14.45 - Two-domain calculus validation: yolo26s |
| 14_46_calculus_balanced_transfer_yolo26s | 14.46 - Two-domain calculus validation: yolo26s |
| 14_47_calculus_extra_coco_yolo26s | 14.47 - Two-domain calculus validation: yolo26s |
| 14_48_calculus_extra_transfer_yolo26s | 14.48 - Two-domain calculus validation: yolo26s |

### Alignment

**Table 45. Alignment.**
| Notebook | Task from the notebook introduction |
|---|---|
| 16_1_alignment_source_audit | 16.1 - Alignment source and box audit. Inspect the author-linked OMNI train/validation data and shortlist Roboflow OCCLSAL ORTHO AI. The target labels are upper midline diastema and anterior crowding on frontal photographs. Source test content is held out. |
| 16_2_frontal_yolo11_baseline | 16.2 - Frontal alignment detector. Train YOLO11n on reviewed frontal photos. The two target labels are upper midline diastema and anterior crowding. |
| 16_2b_frontal_alignment_comparison | 16.2b - YOLO11s capacity comparison. Matched frontal alignment experiment. Data, validation, seed and training settings match notebook 16.2. Initialization uses standard YOLO11s weights. |
| 16_2c_frontal_alignment_comparison | 16.2c - YOLO11n occlusal initialization comparison. Matched frontal alignment experiment. Data, validation, seed and training settings match notebook 16.2. Initialization uses verified 16.3 checkpoint. |
| 16_3_occlusal_source_baseline | 16.3 - Occlusal alignment source benchmark. Exploratory source-view experiment. These photographs show occlusal views, and crowding includes posterior regions. This evaluation does not establish performance on frontal phone photos. Training omits candidate near duplicates from the source train split. The source test remains unopened. |
| 16_4_frontal_pilot_audit | 16.4 - Frontal alignment pilot preparation. Verify the 36 source-image candidates, preserve source split and inspect actual photographs. The original OMNI annotations use a broader tooth misalignment category. Target boxes and target-negative status require separate annotation. |
| 16_5_n960_occlusal_comparison | 16.5 n960 - Occlusal alignment comparison. Exploratory source-view experiment on the frozen 16.3 dataset. Source crowding includes posterior regions. Results do not measure frontal phone-photo performance. Validation contains 38 target-positive images and six diastema instances. |
| 16_5_s_occlusal_comparison | 16.5 s - Occlusal alignment comparison. Exploratory source-view experiment on the frozen 16.3 dataset. Source crowding includes posterior regions. Results do not measure frontal phone-photo performance. Validation contains 38 target-positive images and six diastema instances. |
| 16_6_occlusal_error_audit | 16.6 - Alignment validation error audit |
| 16_7_frontal_annotation_pilot | 16.7 - Frontal alignment annotation pilot. Prepare a local review packet. Candidate photographs are not confirmed frontal views or target labels. Do not publish images while redistribution terms are unverified. |
| 16_8_frontal_review_readiness | 16.8 - Frontal review readiness. Validate reviewer decisions and box geometry before preparing a training dataset. Pending cases are excluded; the audit is not a clinical validation. |
| 16_9_frontal_candidate_expansion | 16.9 - OMNI frontal candidate expansion and split audit. This notebook expands a 36-image pilot to all 724 source filename suffix-1 candidates. The suffix prioritizes review; it is not a view or clinical label. The original archive remains immutable and test data remain closed. |
| 16_10_agent_visual_annotation_pilot | 16.10 - Visual target annotation pilot. Manually inspect original-resolution images selected from the source train split. The occlusal checkpoint scores were used only to prioritize review. These are provisional visual research annotations by Codex, not orthodontist diagnoses or an independent validation set. |
| 16_11_agent_active_review | 16.11 - Agent visual review: model miss and explicit negative |
| 16_12_agent_review_manifest | 16.12 - Consolidate provisional visual review. Combine the inspected source-train examples from 16.10, 16.11, 16.13 and 16.14 and the explicit crowding review batch into one auditable research manifest. Preserve uncertain target states and exact source provenance. This notebook does not create a training dataset or claim clinical ground truth. |
| 16_13_midline_seam_review | 16.13 - Midline seam review batch. A simple grayscale seam score ranks source-train images for visual inspection. It is a retrieval aid, not a disease classifier. Eight original images with visible separation of the upper central incisors were manually inspected and boxed by Codex. Other target status remains uncertain. |
| 16_14_visual_negative_review | 16.14 - Explicit visual negative review. Select frontal source-train images from a low seam-score sample, inspect the originals, and record both target states separately. A low computer score never creates a negative label by itself. Ambiguous or partly hidden anterior alignment remains uncertain. |
| 16_15_local_phone_alignment_probe | 16.15 - Local Phone-Photo Alignment Transfer Probe. This notebook applies the three completed, hash-identified YOLO11 checkpoints to six owner-provided phone images. It is a **private, qualitative domain-transfer check**. It is not a clinical evaluation and it does not estimate accuracy. |
| 16_16_roboflow_candidate_audit | 16.16 - Roboflow candidate audit and two-class package |
| 16_17_visible_yolo11n_baseline | 16.17 - YOLO11n visible alignment baseline |
| 16_18_visible_yolo11s_comparison | 16.18 - YOLO11s matched capacity comparison |
| 16_19_visible_cross_view_transfer | 16.19 - Occlusal-to-visible cross-view transfer |
| 16_20_external_candidate_audit | 16.20 - External Alignment Candidate Audit. This notebook audits three owner-supplied Roboflow YOLO exports for the spacing/crowding branch. The purpose is data qualification before any new training. |
| 16_21_gigikita_crowding_yolo11s_baseline | 16.21 - GigiKita single-class crowding baseline |
| 16_22_gigikita_crowding_yolo11s_960_resolution_control | 16.22 - GigiKita crowding resolution control at 960 px |
| 16_23_gigikita_crowding_matched_640_control | 16.23 - GigiKita crowding matched 640 px control. Nebiaj et al. (2026) used 960 px intraoral images and reported 90.1% crowding AP50 on a private clinician-guided cohort. This motivates testing resolution, but its score is not comparable to this source-label benchmark. |
| 16_24_gigikita_crowding_yolo11m_comparison | 16.24 - Paper-motivated YOLO11m crowding comparison. Compare COCO-pretrained YOLO11m with the completed YOLO11s 640 reference on the same locked GigiKita split. Source labels are not clinically adjudicated; the test split is not opened. |
| 16_25_gigikita_crowding_yolo11s_seed42 | 16.25 - Crowding YOLO11s second seed. Repeat the frozen 640 px experiment with seed 42 to assess sensitivity to random initialization and sample ordering. This is a reproducibility experiment on the source-defined crowding label. |
| 16_26_teeth_gap_data_preparation | 16.26 - Prepare spacing images from teeth_gap v1 |
| 16_27_teeth_gap_yolo11s_baseline | 16.27 - Source-specific spacing detector baseline |
| 16_28_teeth_gap_yolov8s_p2 | 16.28 - P2 detector for visible spacing |
| 16_29_teeth_gap_transfer_features | 16.29 - Spacing transfer: features |
| 16_30_teeth_gap_transfer_mapped_head | 16.30 - Spacing transfer: mapped_head |
| 16_31_spacing_weighted_box_fusion | 16.31 - Weighted box fusion for spacing |
| 16_32_crowding_weighted_box_fusion | 16.32 - Weighted-box fusion for crowding |
| 16_33_crowding_yolo26s | 16.33 - Crowding YOLO26s architecture comparison. Train a pretrained YOLO26s on the frozen GigiKita source-defined crowding dataset and compare with the earlier YOLO11s results. The validation was used repeatedly; grouping is approximate and patient independence is unknown. No source test images are opened. |
| 16_34_spacing_yolo26s | 16.34 - Spacing YOLO26s architecture comparison. Train a pretrained YOLO26s on the existing 119-image training set and fixed 22-image validation. This is a small source-defined positive-only development cohort; annotation semantics are heterogeneous, and patient independence is unknown. The source test remains unopened. |
| 16_35_crowding_quality_subset | 16.35 - Predefined image-quality development subset |
| 16_36_crowding_quality_baseline | 16.36 - Evaluate the quality-defined crowding subset |
| 16_37_spacing_visible_specialist | 16.37 - Source-defined gap or spacing specialist |
| 16_38_crowding_matched_cohort_evaluation | 16.38 - Matched evaluation of crowding detectors on two source cohorts |
| 16_39_spacing_clean_validation_evaluation | 16.39 - Spacing validation sensitivity evaluation\n\nEvaluate the SHA256-verified YOLO26s specialist and YOLO11s baseline on all 477 source-validation images and a 473-image sensitivity cohort excluding the four manually adjudicated validation counterparts of known train duplicates. The 473 cohort removes those four known validation pairs; other undetected overlap may remain. Both are repeatedly used development validation, not independent tests. This evaluation runs on CPU, so do not combine its YOLO26s mAP50 directly with the prior GPU result.\n. Use the exact Ultralytics version from the specialist run. This is evaluation only and runs on CPU because the Kaggle GPU quota is exhausted. |
| 16_40_spacing_clean_train_yolo26s | 16.40 - Gap or spacing specialist with known-overlap train images removed |
| 16_41_crowding_paper_recipe_yolo11m | 16.41 - Paper-motivated YOLO11m recipe for crowding |
| 16_42_crowding_fipdz_addon_yolo26s | 16.42 - Crowding data add-on with screened FIPDZ training images. Does adding a small, screened set of positive FIPDZ training photos improve the fixed GigiKita crowding detector? The full GigiKita validation remains the only primary score. FIPDZ validation and test data are not inputs to this experiment. |
| 16_43_spacing_paper_recipe_yolo11m | 16.43 - Paper-motivated YOLO11m recipe for spacing. This is one controlled, high-resolution recipe comparison for the source label `gap_or_spacing`. It uses only the fixed train and validation partitions, removes four visually confirmed duplicate train frames, and preserves every validation image. It does not use or mount the source test split. |
| 16_44_crowding_dual_validation_final | 16.44 - Final crowding checkpoint and dual validation audit. This notebook independently re-evaluates the completed YOLO26s crowding checkpoint on: |
| 16_45_spacing_dual_validation_quality_audit | 16.45 - Spacing Validation Quality Audit. This notebook compares one existing spacing checkpoint on the complete locked development validation and a secondary cohort selected using image-only thresholds declared before scoring. The secondary cohort is descriptive; it does not replace the primary metric or represent an independent test set. |
| 16_46_spacing_source_data_audit | 16.46 - Spacing Source Data Audit. This notebook audits the exact public train/validation package used by the current spacing detector before proposing another training run. It checks the immutable package, class counts, image properties, box geometry and a fixed visual sample. |
| 16_47_spacing_yolov8_p2_full_split | 16.47 - Matched YOLOv8s vs YOLOv8s-P2 for Spacing. Can an extra high-resolution stride-4 detection head improve detection of the small `gap_or_spacing` boxes in our fixed GigiKita benchmark? |
| 16_48_spacing_sahi_inference | 16.48 - Full-frame versus SAHI sliced inference for spacing. Does fixed 320 px slicing improve `gap_or_spacing` localization when the target boxes are very small in 512 px selfies? This is an inference-method ablation using the already trained YOLO11m checkpoint from 16.43. It does not train or select a new checkpoint. |
| 16_49_crowding_current_wbf_comparison | 16.49 - Current crowding finalists: single models vs WBF |
| 16_50_spacing_tta_comparison | DS Spacing TTA Fixed 20261122 |
| 16_51_crowding_tta_comparison | DS Crowding TTA Fixed 20261122 |
| 16_52_spacing_sliced_training_comparison | 16.52 - Full-frame training vs sliced training for spacing |
| 16_53_crowding_mosaic_ablation | 16.53 - Does removing mosaic improve crowding detection? |
| 16_54_crowding_multiscale | 16.54 - Multi-scale training for crowding. Compare fixed 640 px training against multi-scale training around 640 px, with mosaic 0.5 in both arms. Evaluate both at 640 px on the fixed primary and quality cohorts. |
| 16_55_crowding_resolution_eval | Crowding inference resolution comparison. Score the same checkpoint at 576, 640 and 704 px on the complete GigiKita validation. This development sweep uses single-pass inference. |
| 16_56_spacing_error_audit | Spacing error audit. Measure whether gaps are missed or poorly localized by the historical checkpoint. The checkpoint had known train/validation near-duplicate exposure. Use scores as development diagnostics. |
| 16_57_iop_compass_center_audit | Spacing: IOP-Compass Frontal Data Audit |
| 16_58_iop_spacing_geometry_review_queue | Spacing: Geometry-Based Candidate Review |
| 16_59_iop_train_review_atlas | 16.59 - IOP-Compass training-only visual review atlas |
| 16_60_iop_cross_source_overlap_audit | 16.60 - IOP-Compass vs locked validation overlap audit. Screen every IOP-Compass center photograph against all 477 images in the frozen project validation set before using IOP as training-only transfer data. This notebook does not create labels or train a model. |
| 16_61_yolo26_seg_to_detect_transfer_smoke | 16.61 - YOLO26-seg to YOLO26-detect transfer smoke |
| 16_62_spacing_iop_anatomy_transfer | 16.62 - IOP Tooth-Mask Anatomy Pretraining vs Matched Spacing Baseline. Does supervised tooth-boundary pretraining on the FDI 11/21 contours in IOP-Compass improve visible midline-gap detection after fine-tuning, compared with the same COCO-pretrained YOLO26s detector trained on the exact same spacing data? |
| 16_63_spacing_prediction_error_audit | 16.63 - Spacing Prediction Error Audit. Compare the already-trained YOLO26s control and tooth-anatomy-transfer checkpoints at the prediction level. This is inference and diagnosis only; it does not retrain, tune thresholds, or change the locked validation set. |
| 16_64_spacing_ciou_nwd_ablation | 16.64 - CIoU vs CIoU-NWD Spacing Regression. Can a scale-tolerant normalized Wasserstein distance (NWD) term improve localization of tiny visible-gap boxes when combined with YOLO26's native CIoU regression objective? |
| 16_65_spacing_validation_atlas_and_artifact_collection | 16.65 - Spacing Validation Review Atlas and Artifact Collection. This CPU-only notebook has two jobs: (1) collect only the NWD experiment's pinned summary and best checkpoints from its completed Kaggle run, and (2) make a blind, image-only atlas of the complete locked 477-image validation for the predeclared camera-ready review. |
| 16_66_spacing_full_vs_camera_ready_evaluation | 16.66 - Full Validation vs Camera-Ready Subgroup |
| 16_67_spacing_train_addon_ablation | 16.67 - Train-only external-data adaptation for tooth spacing. Does adding a small, screened external source improve the spacing detector when the architecture, tooth-anatomy initialization, NWD loss, seed, training schedule, and locked validation are held constant? |
| 16_68_dentalmate_v3_train_valid_audit | 16.68 - DentalMate v3 Train/Validation Audit. This notebook checks whether the downloaded Roboflow DentalMate v3 export can contribute spacing or malalignment labels to the current project. |
| 16_69_ghqwdo_v2_spacing_audit | 16.69 - Dental Disease v2 Diastema Data Audit. This notebook audits the newly downloaded AI WideTech / Roboflow `ghqwdo-glvhdvh` v2 YOLOv8 archive as a possible **positive-only train addition** for the project's `gap_or_spacing` detector. |
| 16_70_spacing_context_crop_ablation | 16.70 - Scale-preserving context crops for diastema detection. Does restricting mixed-panel source images to a target-centered local context window help the spacing detector, while preserving the original pixel scale and annotation geometry? |
| 16_71_spacing_train_addon_quality_filter | 16.71 - Train-only spacing add-on quality filter |
| 16_72_spacing_screened_addon_ablation | 16.72 - Train-only screened-data adaptation for tooth spacing. Does a predeclared image/task-compatibility screen on an external train-only source improve the spacing detector when the architecture, tooth-anatomy initialization, NWD loss, seed, training schedule, and locked validation are held constant? |
| 16_73_spacing_negative_filter_ablation | 16.73 - Train-only negative-label filtering for tooth spacing. Does excluding likely incomplete-label negatives improve a single-class spacing detector? |
| 16_74_spacing_auxiliary_detection | 16.74 - Auxiliary malposition supervision for spacing detection. Does training a shared YOLO26s detector to recognize both `gap_or_spacing` and the already-annotated `malposition_present` class improve spacing detection? |

## APPENDIX C. TRAINING AND EVALUATION PROCEDURES

### Training playbook

**Purpose:** a reusable, evidence-based guide for preparing data, training, evaluating and promoting models across the project's current dental labels.

**Evidence cutoff:** 24 November 2026. This guide summarizes collected local/Kaggle evidence; it does not claim a new experiment or a clinical validation. Follow the linked result reports for exact commands, manifests, input versions, checkpoints and caveats.

#### 1. Project-wide rule

The biggest gains and the biggest metric failures in this project have come from the data definition and evaluation protocol. Treat every experiment as a controlled comparison: keep the task, split, validation rows, evaluation code and most training settings fixed; change one meaningful block at a time. A higher number is not a better model if it was obtained by changing the validation cohort, removing difficult examples, or confusing a diagnostic subset with the primary evaluation.

![Promotion criteria for subsequent training runs.](figure/36_inline_08.png)
**Figure 36. Promotion criteria for subsequent training runs.**

#### 2. Define the metric before training

**Table 46. Define the metric before training.**
| Task | Primary measures | What they answer | Do not substitute |
|---|---|---|---|
| Bounding-box detection | mAP50, mAP50-95; also precision and recall | Whether boxes are found and how well their locations agree at IoU thresholds | Classification accuracy, per-image accuracy, or a score from a different label/split |
| Multi-class image/ROI classification | Macro-F1, per-class precision/recall, confusion matrix | Whether minority and majority classes are recognized; macro-F1 weights classes equally | Overall accuracy alone |
| Tooth geometry/measurement | Agreement error, ICC/correlation, tolerance rate | Whether measurements agree with a reference measurement | Detection mAP or classification F1 |

For a detector, **mAP50** averages class AP at IoU 0.50. **mAP50-95** averages AP over IoU thresholds 0.50 through 0.95 in steps of 0.05, so it penalizes imprecise boxes more strongly. Precision and recall depend on a confidence operating point; AP integrates ranking across confidence thresholds. Report all of them when available. A model can raise precision while losing recall and mAP, as several spacing studies demonstrate.

For a classifier, report macro-F1 with per-class support and recall. If classes are ordinal, include the confusion matrix and a declared ordinal metric; do not hide errors in the class most important to the demo.

#### 3. Data preparation that protects metric validity

1. **Freeze the task schema.** Record class names, visual inclusion/exclusion rules, box convention, image-level versus instance-level labels, and whether a missing annotation means unknown or truly negative. Missing cross-disease labels are not negatives.
2. **Preserve provenance.** Keep source archive, license, version, SHA-256, original class map and a machine-readable manifest. Normalize into a separate derived dataset; never silently edit the source.
3. **Audit the annotations.** Check image/label pairing, malformed rows, class IDs, box bounds, empty-label meaning, duplicate boxes, tiny/degenerate boxes, and visual overlays. Quarantine with a reason; do not silently clip or relabel.
4. **Group before splitting.** Join exact duplicates and plausible same-scene/session near duplicates using hashes and visual review. Split groups, not files. Claim patient independence only when verified patient IDs support it.
5. **Lock evaluation membership.** Save manifest hash, image/label hashes and split summary. Do not use test for training, model selection, threshold choice, pseudo-labeling, filtering or repeated inspection.
6. **Use a two-view evaluation only when predeclared.** A primary fixed validation and a sensitivity/quality-stratified view may both be reported, but neither is replaced after seeing the result. Show cohort size and positive/box support for each.
7. **Inspect representative errors.** Use prediction overlays and per-image summaries to diagnose label policy, scale, context, source domain and missed objects. Visual inspection after evaluation may guide a future train-only change, not validation relabeling.

#### Safe interpretation of two validation cohorts

Use a **fixed primary cohort** for promotion and a **separately defined sensitivity cohort** to test robustness to a documented issue such as known cross-source overlap. A curated clean/quality subset can be a diagnostic slice, never the headline score. Report the full cohort first, then the slice with its selection rule, count and overlap caveat. Never construct a "good metric" validation set by dropping hard images or choosing examples after inspecting predictions.

#### 4. Training protocol and experiment design

#### Matched baseline

- Start with a stable, readily reproducible baseline for that task. Record architecture/weights, library version, input size, optimizer, learning rate, batch, epochs, early-stop policy, augmentation, random seed, GPU, data version and command.
- Establish that a repeated run can reproduce the baseline within expected seed variation before adding complexity.
- Keep all arms on the same locked validation and use identical evaluation settings. For method comparisons, retain a control arm in the same run when possible.

#### Large method changes before small tuning

When a baseline is weak, investigate the evidence that could explain the ceiling and choose a meaningful block:

**Table 47. Large method changes before small tuning.**
| Evidence from audit | Candidate block to test | Required control |
|---|---|---|
| Tiny boxes or low-resolution tooth detail | Higher-resolution input, P2/high-resolution head, or crop/sliced training | Same source rows and evaluator; report latency/memory if inference changes |
| Context helps distinguish target from normal anatomy | Context-aware crop or paired local/context features | Compare to full-frame/uncropped control; check recall as well as AP |
| External source hurts due to style/annotation shift | Train-only source screening, domain adaptation or anatomy transfer | Preserve source and project-only controls; deduplicate across splits |
| Many target-negative images may contain other dental findings | Auxiliary class/task to teach shared anatomy, or a carefully justified negative policy | Keep eligible target examples; compare with the same base model and fixed target metric |
| Class imbalance in classification | Weighted loss, Balanced Softmax, ordinal objective, or carefully sampled batches | Matched seed/split/augmentation and per-class recall |
| Similar-looking classes are confused | Better crop scale, source detail, representation or label definition | Error-based hypothesis and a matched ablation, not a model-name swap |

Change one interpretable block per comparison. If several changes are combined, call it a package comparison and do not attribute the gain to an individual component. Use at least two seeds for a final claim when feasible; otherwise label it single-seed evidence.

#### Image preprocessing and augmentation

- Resize/letterbox consistently and preserve the mapping from source coordinates to model coordinates. Use the same evaluation transform across arms.
- For small lesions, inspect the **effective target size after resize**. If critical structure disappears, test higher resolution or crops; avoid assuming larger is better without a matched full-split experiment.
- Crop training examples around a target only using train annotations. Keep enough surrounding context to preserve anatomy and avoid crop artifacts. Do not crop validation differently to inflate AP.
- Use geometric/color augmentation only when it plausibly represents capture variation and preserves label semantics. Record exact probabilities and magnitudes. Strong mosaic/mixup can harm tiny dental targets or local context; ablate rather than assume.
- Test-time augmentation, SAHI/slicing and WBF are inference methods, not new trained models. Compare full validation, runtime and memory, and keep the single-model result beside the ensemble result.
- For phone-domain claims, use separately consented and labeled phone captures with a predeclared protocol. Synthetic blur/darkness/JPEG stress is useful for robustness checks but does not replace real capture validation.

#### 5. Current label evidence and lessons

The table below separates collected metrics by task and source view. Values are **not directly comparable across different labels or datasets**. If a newer run is still active or has not been collected, it is not a result.

**Table 48. Current label evidence and lessons.**
| Label / task | Verified reference in current reports | What the evidence says | Promotion / reporting note |
|---|---|---|---|
| Caries detection | YOLO26n source-validation audit: mAP50 94.12%, mAP50-95 73.01%; YOLOv8n 93.54% / 72.73% | Strong source-validation localization on the prepared cohort; synthetic stress shifts scores only modestly | Not phone accuracy or independent clinical validation. Report the validation source and that the test split was not used. See `docs/reports/post09/FINDINGS_2026-10-22.md`. |
| Gingival appearance / ROI classification | Best observed macro-F1 remains 57.40% (R2), near-tied with R1 57.26% | Context, ordinal loss and foundation features did not create a reliable high-performing three-class screen; partial DINOv3 adaptation missed all 49 no-visible validation crops | Do not describe this classifier as usable clinical screening. See `docs/reports/training/ROI_09_COMBINED_FINDINGS_2026-10-22.md` and `docs/reports/synthesis/FINDINGS.md`. |
| Gingival-region detection | YOLOv8n: mAP50 95.45%, mAP50-95 55.78%; YOLOv8s: 95.19% / 56.33% | High AP50 on 160 source validation images and 1,870 boxes, but no fully annotation-negative validation images | Region-localization metric does not measure image-level false alarms or phone performance. See `docs/reports/gingivitis_binary/BASELINE_RESULTS.md`. |
| Calculus detection | Conservative grouped full-image baseline: YOLOv8s 49.33% / 22.15% on 239 images. Highest recent full-image-view score in the dual-view crop studies: YOLO26s mixed dual, 54.50% / 24.60% on 26 images. Highest close-up score: YOLO26s extra-COCO, 81.11% / 33.80% on 127 crops; extra-transfer instead has the highest crop mAP50-95 at 35.39% (79.83% mAP50) | These are different views/support sizes. Crop checkpoint selection used the reused close-up view; validation views may overlap and patient independence is unverified. The 81.11% is not a whole-image score | Report the input view and cohort with every value. For a broad full-image reference, retain the 239-image grouped result; if presenting close-up inference, disclose the separately derived 127-crop validation. See `docs/reports/calculus_grouped/RESULTS.md` and `data/runs/calculus_{mixed_dual_yolo26s_v1,extra-coco-26_v1,extra-transfer-26_v1}/summary.json`. |
| Crowding detection | YOLO26s + screened FIPDZ train add-on single model: mAP50 69.76%, mAP50-95 32.76% on the full GigiKita validation | This is the strongest verified single-model Ultralytics headline. Re-evaluation of the same add-on checkpoint with the common COCO evaluator gives 68.69% / 32.87%; WBF gives 69.73% / 31.31%. Evaluator metrics should not be mixed as if they were one matched table | State the metric implementation. For the project's historical headline, cite 69.76% / 32.76%; when comparing ensemble and single model, use the common COCO table throughout. See `docs/reports/alignment/crowding_train_review_2026-11-22/REPORT.md` and `docs/reports/alignment/CROWDING_CURRENT_WBF_RESULTS_2026-11-22_V2.md`. |
| Spacing / diastema detection | Official YOLO26s + CIoU-NWD reference: 60.68% / 24.29%, recall 59.53%, on fixed primary 477-image view. Context-crop candidate: 62.29% / 24.75%, recall 57.67% | Context crops improved both AP measures on primary and sensitivity views, but recall dropped 1.86-1.87 percentage points and missed the declared promotion gate. Raw add-on, screened add-on and negative filtering reduced AP | Keep the project-only reference official. Treat context crop as a research candidate, not promoted model. Never alter the 477/473 image views. See the 16.70/16.67/16.72/16.73 result reports under `docs/reports/alignment/`. |

#### Why some published/high historical numbers are not the current baseline

The historical calculus AP50 of 78.03% was obtained on a split with repeated scenes across train/validation and a larger training set. The later grouped split removes connected training images and fixes the optimizer/seed recipe. The later score is the more defensible estimate for that split; the difference is not a clean estimate of leakage alone because multiple protocol factors changed. Similarly, published paper metrics on different modalities, label taxonomies, box conventions or IoU definitions are method references, not directly comparable target scores.

#### 6. Practical Kaggle T4 x2 execution

1. Preflight the exact dataset version, manifest SHA, expected counts, class map, notebook checksum, accelerator and output paths.
2. Run a short smoke to validate imports, data resolution, one batch, checkpoint writing and final metric serialization. A smoke is not a model result.
3. For two independent arms, assign one worker/process per GPU and log the selected device. Avoid two workers competing for the same GPU unless the notebook explicitly benchmarks that setup.
4. Budget below the 12-hour session limit. Save regular epoch checkpoints and a resumable state; make the output collector version-pinned. Reserve time for final validation and packaging.
5. Log epoch/heartbeat and use bounded timeouts. If a run fails, classify it as setup, data, runtime, quota or serialization failure before restarting; do not silently launch duplicate versions.
6. After completion, collect logs, history, best/last weights, metrics JSON, environment and hashes. Revalidate the saved best checkpoint on the same fixed view before reporting.
7. Keep one account/session available for a distinct, predeclared track; do not spend both GPUs repeating nearly identical configurations while a more informative controlled comparison remains.

#### 7. Promotion gate and reproducibility record

A candidate replaces the reference only when all predeclared conditions are satisfied:

- Same task definition, fixed evaluation membership and evaluator as the reference.
- Data/weights/config versions and run completion are verified; saved checkpoint hash matches the report.
- The primary metric improves by a meaningful margin, without an unacceptable recall or per-class regression. Set the margin and trade-off gate before seeing results.
- Sensitivity views do not reveal a material failure, or the limitation is stated and accepted for the intended use.
- Runtime/size/latency is acceptable for the intended deployment; AP gain alone does not establish mobile feasibility.
- Single-seed results are labeled exploratory; repeat or report uncertainty before claiming robust superiority.

Save at minimum: source/license/version, source and derived hashes, manifest and split hashes, label schema, train/validation/test counts and positives, exclusions with reasons, code/notebook hash, package/model versions, seed, full config, logs, checkpoint hashes, metrics JSON, plots, error examples and a promotion decision.

#### 8. Common failure modes and response

**Table 49. Common failure modes and response.**
| Failure | Likely cause to investigate | Correct response |
|---|---|---|
| High AP50 but low AP50-95 | Boxes are found but localization is loose/inconsistent | Review box policy/overlays and localization errors; report both metrics |
| Precision rises while recall/AP fall | Model became conservative or train distribution changed | Keep the old reference; inspect thresholds and missed positives, but do not tune validation membership |
| External data lowers performance | Domain, target definition, class map, negative policy or image context mismatch | Run a matched train-only add-on/screening experiment; volume alone is not evidence |
| Large gains on a tiny/clean subset | Selection effect and small sample support | Keep the fixed full cohort headline; treat subset as descriptive diagnostic only |
| Baseline changes after split cleanup | Fewer training examples, less leakage, new optimizer or protocol | Document all changes; do not attribute the score change to one cause |
| Train loss improves but validation does not | Overfit, noisy labels, source shift, weak target support | Inspect train-only audit and fixed-view errors; test a new hypothesis, not random hyperparameter tweaks |
| Good source validation, weak phone demo | Capture domain differs in angle, focus, lighting, saliva/occlusion or framing | Gather a consented, labeled phone pilot; report failure/abstention behavior and do not imply clinical accuracy |

#### 9. Resume checklist for the next agent/session

- Read `README.md`, `docs/STATUS.md`, this playbook and the label-specific result report.
- Check the exact Kaggle version/state only if the user resumes training work; follow the 20-minute polling cadence in the current status checkpoint.
- Collect any already-running output before deciding on more training. Never replace a collected result with an uncollected/latest-version assumption.
- Preserve fixed validation and test boundaries; check git status before editing or publishing.
- Update `docs/STATUS.md` only with observed evidence and the next executable action.

## APPENDIX D. METRIC VERIFICATION

### Archived evaluator outputs

The values below were read from collected Kaggle result files or the explicitly identified local re-evaluation. Each percentage is the recorded fractional value multiplied by 100 and rounded to two decimals. Detector columns are mAP at IoU 0.50 and mean AP across IoU 0.50–0.95. All five headline measurements are development-validation results.

**Table 50. Archived evaluator outputs.**
| Target and evaluation view | Notebook | mAP50 | mAP50–95 | Scope |
|---|---|---:|---:|---|
| Caries, clean full images | 04 and 10.2 | 94.12% | 73.01% | 327 images, saved-weight CPU re-evaluation |
| Gingival regions | 15.2n | 95.45% | 55.78% | 160 images, 1,870 boxes, no fully annotation-negative image |
| Calculus, close-ups | 14.47 | 81.11% | 33.80% | 127 crops; same weight on 26 hard full photos yields 52.26% / 24.93% |
| Crowding, GigiKita | 16.42 and 16.44 | 69.76% | 32.76% | Full 1,357-image validation; screened FIPDZ data added to training |
| Spacing, primary view | 16.64 and 16.70 | 60.68% | 24.29% | 477 images; reference recall 59.53% |

#### Tracing a result from the notebook to the output

The paths below are relative to the repository root. Kaggle training notebooks can be stored without cell output. In that case the collected JSON identifies the measured result. The version and input register in Appendix A describes how to recover each experiment.

1. Caries. Notebook 04 trained YOLO26n. Its Kaggle v4 output, `data/runs/E1_full_v4/experiments/E1_caries_seed42.result.json`, gives 94.16% / 73.20%. Notebook `10_2_caries_full_image_audit.ipynb` evaluated the saved checkpoint on clean images. Its output, `docs/reports/post09/caries/YOLO26n_clean/audit_receipt.json`, gives 94.12% / 73.01%. These distinct evaluations explain the small difference.
2. Gingival regions. The final checkpoint evaluation from notebook `15_2n_binary_gingival_yolov8n.ipynb` is recorded in `data/runs/gum_binary_v8n_v4/runs/gum_binary_v8n/metrics.json`. The separate region-classification branch uses a different endpoint. Notebook `09_2_imbalance_ablation.ipynb`, R2, gives 57.40% macro-F1 and 69.11% accuracy across 1,920 ROIs in `data/runs/ROI_09_2_v1/dentalselfie-09-2-imbalance-ablation/full/R2_raw_CBCE/metrics.json`. The confusion matrix contains 1,327 correct ROI predictions.
3. Calculus. Notebook `14_47_calculus_extra_coco_yolo26s.ipynb` reports both views in `data/runs/calculus_extra-coco-26_v1/summary.json`. The close-up metric applies to the crop input presented to the detector. Use the full-photo row from the same file when describing this weight on that secondary cohort.
4. Crowding. Notebook `16_42_crowding_fipdz_addon_yolo26s.ipynb` produced `data/runs/crowding_fipdz_addon_yolo26s_20261121/summary.json`. Notebook `16_44_crowding_dual_validation_final.ipynb` evaluates the saved weight on the primary and diagnostic cohorts. A separate checkpoint from `16_3_occlusal_source_baseline.ipynb` gave a two-class mean of 70.01% / 32.89% across 38 occlusal images (`data/runs/alignment_occlusal_v1/runs/occlusal_yolo11n/metrics.json`). In its class-wise breakdown, crowding alone achieved 57.0% / 24.5% and midline diastema 83.0% / 41.3%, the latter with six annotated boxes.
5. Spacing. Notebook `16_64_spacing_ciou_nwd_ablation.ipynb` established the CIoU–NWD reference. Notebook `16_70_spacing_context_crop_ablation.ipynb` compared the reference with the context-crop arm. The primary rows of `data/runs/spacing_context_crop_ablation_20261123/comparison.json` give 60.68% / 24.29% and 62.29% / 24.75%, respectively. Recall fell from 59.53% to 57.67%. The 1.86 percentage-point decrease exceeded the predefined 1.5-point allowance, so the reference remained selected.

This verification used archived outputs. It did not rerun training, obtain independent clinical annotations, or evaluate held-out test photographs.
