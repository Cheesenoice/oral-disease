# DentalSelfie | Supervisor research report

**Current release** · [Engineering handoff](../docs/handoff/README.md) · [Selected model weights](../docs/handoff/MODELS.md) · [Source tests and screening](../docs/reports/heldout/README.md)

**English editions** · [07 · RAG, scoring and citations](07_RAG_EN.md) · [08 · Roles and walkthroughs](08_FEATURES_EN.md)

The November narrative below predates the held-out evaluation. Use the linked test record for the final comparison.

[08 · DentalSelfie feature guide by role and demo walkthroughs (Vietnamese)](08_TINH_NANG_DENTALSELFIE_VI.md)

[07 · DentalSelfie RAG methodology, scoring and storage (Vietnamese)](07_RAG_DENTALSELFIE_VI.md)

**29 November 2026 · Research and Android prototype checkpoint**

## 1. What can an oral photograph support?

A patient chooses dental health or smile alignment and takes one photograph. The research question was whether a model could mark a specific visible finding in that photograph. A box gives the dentist a region to inspect. Our first two sources annotated different findings, so we trained specialists and evaluated each against the annotations available for its task. Later experiments showed why the camera view matters as much as the choice of detector.

```mermaid
flowchart TD
    A[Oral photograph and publisher annotations] --> B[Inspect box overlays and label definitions]
    B --> C[Group duplicates and freeze the evaluation view]
    C --> D[Caries and gingival regions]
    C --> E[Calculus]
    C --> F[Crowding and spacing]
    D --> G[Compare compact YOLO detectors]
    D --> H[Grade known gingival crops with CNN and ResNet]
    E --> I[Compare close-ups and whole photos]
    F --> J[Test additional training data and localization methods]
    G --> K[Inspect misses and compare checkpoints]
    H --> K
    I --> K
    J --> K
    K --> L[Export five specialist detectors to Android]
    K --> M[Record unresolved validation limits]
```

## 2. Follow the experiments by label

Each chapter links its numbered source, preparation, experiment and evaluation folders. The experiment folder gathers repeated Kaggle comparisons. Notebook links point to the executable originals so dataset receipts, scripts and published notebook references retain their paths.

| Chapter | Question that drove the next experiment | Decision from validation |
|---|---|---|
| [1. Visible caries](01_caries/README.md) | Would changing the baseline architecture improve localization on the same 327 photos? | YOLO26n reached 94.12% mAP50. Review threshold-specific misses alongside AP. |
| [2. Gingival regions and appearance](02_gingiva/README.md) | Could a classifier distinguish three appearance grades once the region was known? | The best ROI macro-F1 was 57.40%. Binary region localization was more promising, with 95.45% mAP50 on 160 images containing annotated positives. |
| [3. Calculus](03_calculus/README.md) | Did a detector that worked on close-ups also work on whole photographs? | The same weights reached 81.11% mAP50 on 127 close-ups and 52.26% on 26 whole photos. |
| [4. Crowding](04_crowding/README.md) | Would screening a second source and using it only for training help on the original validation set? | YOLO26s with screened FIPDZ data reached 69.76% mAP50 on 1,357 GigiKita images. |
| [5. Spacing](05_spacing/README.md) | Could a localization loss or a context crop recover narrow gaps? | CIoU–NWD reached 60.68% mAP50. Context crops reached 62.29%, but the recall loss exceeded the preset allowance. |

## 3. How much data supports the results?

![Image counts in the original caries and gingival train, validation and reserved test splits](figure/supervisor_splits.png)

**Figure 1.** Each segment counts images, including the reserved test membership. The later gingival binary task merges appearance classes and changes the number of eligible boxes. The calculus and alignment chapters describe their own source and split decisions. [Split manifest summary](../docs/reports/data_preparation/split_summary.csv)

![Five selected detectors with their validation image counts and two AP measures](figure/supervisor_detectors.png)

**Figure 2.** Read each pair within its own row. mAP50 credits detections at a box overlap threshold of 0.50. mAP50–95 averages AP over ten progressively stricter overlap thresholds. Calculus close-ups and full photographs represent different tasks at inference time. [Model selection evidence and Kaggle reproduction map](../docs/FINAL_METRIC_SELECTION_2026-11-24.md)

One correction matters when presenting alignment. The occlusal pilot's **70.01% mAP50** averages two classes. Crowding alone scored **57.0% AP50**, while diastema scored **83.0%** with only six annotated instances. The 1,357-image crowding result above comes from a separate experiment. [Original per-class results](../docs/reports/alignment/OCCLUSAL_BASELINE_RESULTS.md)

## 4. What reached Android?

```mermaid
flowchart LR
    A[Camera or gallery] --> B{Patient choice}
    B -->|Dental health| C[Caries, calculus and gingival detectors]
    B -->|Smile alignment| D[Crowding and spacing detectors]
    C --> E[Local ONNX inference]
    D --> E
    E --> F[Boxes on the captured image]
    F --> G[Local photo history]
    G --> H[Patient consents to dentist review]
```

The ARM64 prototype packages five FP32 ONNX graphs. Export checks compared five approved demo photos across the five models. The Android 15 emulator exercised both routes. Physical-camera behavior, speed on the target handset and clinical performance on independently labeled phone photos remain open measurements. [Android build and export guide](../clinic-system/android-app/README.md) · [Emulator evidence](../docs/reports/android/ANDROID_EMULATOR_E2E_2026-11-25.md)

The APK manifest identifies the deployed gingival checkpoint as the weak-balanced detector and the deployed crowding checkpoint as the multi-scale variant. The latter achieved **69.80% / 32.92%** on the primary GigiKita view. Cite the checkpoint alongside its score when demonstrating the app. [Deployment manifest](../clinic-system/android-app/models/manifest.json) · [Multi-scale run receipt](../data/runs/crowding_multiscale_v1/summary_from_version_1_log.json)

## 5. Reproduce a figure or trace a run

1. Choose a label above and follow its numbered stages. Use the [notebook register](06_notebook_register/README.md) to find any of the 166 notebooks by task.
2. From the evaluation chapter, follow the run evidence to its input version, split, checkpoint and evaluator. The [training playbook](../docs/TRAINING_PLAYBOOK.md) describes the shared procedure.
3. Run the Python command below from the repository root to regenerate Figures 1–2 and the register from local records. The [October progress report](OCTOBER_PROGRESS.md) retains the initial research narrative and its detailed crop and architecture illustrations.

```powershell
.venv/Scripts/python.exe report/script/build_supervisor.py
```
