# DentalSelfie · E11

DentalSelfie is a graduation project on local dental image analysis and clinic workflows. The Android app runs five specialist detectors on the device. A patient chooses **Dental health** or **Smile alignment**. The app displays localized findings for review. Optional online chat uses a local evidence library. Clinic roles and a separate LAN prototype demonstrate the follow-up workflow.

**[Five public models and notebooks](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-e11-public-handoff/versions/2)** · **[Kaggle access · 22 public datasets and 1 private backup](docs/handoff/PUBLIC_DATASETS.md)**

**[Start with the English handoff](docs/handoff/README.md)** · [Five selected weights and scores](docs/handoff/MODELS.md) · [Original & prepared datasets](docs/handoff/DATASETS.md) · [Kaggle directory](docs/handoff/KAGGLE.md) · [Held-out results](docs/reports/heldout/README.md)

## Find the right folder

| Area | What to open |
|---|---|
| Research | [Dataset atlas](notebooks/00_dataset_atlas.ipynb) · [Notebook guide](notebooks/README.md) · [Source and scripts](src/README.md) · [Evidence](docs/README.md) |
| Trained models | [App sources and SHA-256](clinic-system/android-app/models/manifest.json) · [Exports](clinic-system/android-app/models/exports.json) · [Research runs](data/runs/) · [Spacing comparison](spacing_nwd/) |
| Android | [Kotlin and ONNX Runtime](clinic-system/android-app/) · [React interface](web-demo/) · [Role walkthrough](report/08_FEATURES_EN.md) · [Retrieval and citations](report/07_RAG_EN.md) |
| Clinic | [Clinic API and portal](clinic-system/README.md) · [LAN demo launcher](clinic-demo.ps1) |
| Research narrative | [Supervisor report](report/README.md) · [Label chapters](report/06_notebook_register/README.md) · [IC2IT manuscript](paper/ic2it2027/Spacing_IC2IT.pdf) |
| Thesis | [English PDF](final_thesis_report/en/DentalSelfie_PTIT_Report_EN.pdf) · [Vietnamese PDF](final_thesis_report/vie/DentalSelfie_PTIT_Report_VI.pdf) · [Sources](final_thesis_report/) |
| Defense | [English slides](defense_slides/output/E11_Intro_IC2IT_2027_EN.pptx) · [Vietnamese slides](defense_slides/output/E11_Intro_IC2IT_2027.pptx) · [Earlier edition and builders](defense_slides/README.md) |

## Build from Git

Skip the historical LFS weights to build the app. The five FP32 ONNX graphs are in Git. Use PowerShell 7, Python 3.11, Node 24, JDK 17, SDK 35 and Gradle 8.9. The [build guide](clinic-system/android-app/README.md) covers environment variables and emulator targets.

```powershell
$env:GIT_LFS_SKIP_SMUDGE = '1'
git clone --depth 1 https://github.com/Cheesenoice/oral-disease.git
Remove-Item Env:GIT_LFS_SKIP_SMUDGE
Set-Location oral-disease
py -3.11 src/scripts/verify_handoff.py
npm ci --prefix web-demo
npm test --prefix web-demo
./clinic-system/android-app/build-local.ps1
```

The debug APK is written to `clinic-system/android-app/app/build/outputs/apk/debug/app-debug.apk`. For browser navigation use `npm run dev --prefix web-demo`. The [earlier APK release](https://github.com/Cheesenoice/oral-disease/releases/tag/dentalselfie-android-v0.2) can differ from this checkout.

## Research boundaries

The [data guide](docs/handoff/DATASETS.md) distinguishes the original publishers from the team's prepared Kaggle versions. Git retains manifests, evidence and LFS checkpoints. Training images, personal pilot inputs, credentials and installed dependencies stay outside Git. Download the files for the relevant track before rerunning it.

Use the [frozen comparison](docs/reports/heldout/comparison.csv) with its screening caveats. Validation was reused and source tests have been opened. The close-up calculus results cannot be generalized to full photographs. This prototype supports an academic demonstration. It has no independent clinical validation.
