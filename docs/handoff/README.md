# DentalSelfie E11 · Engineering handoff

**[Kaggle access · 22 public and 1 private](PUBLIC_DATASETS.md)** · [E11 handoff v2](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-e11-public-handoff/versions/2)

Start with the outcome you need. A new maintainer can build the app without downloading a training image or opening Kaggle.

| Goal | Starting point | Required downloads |
|---|---|---|
| Read the thesis or deliver the defense | [English report](../../final_thesis_report/en/DentalSelfie_PTIT_Report_EN.pdf) · [Vietnamese report](../../final_thesis_report/vie/DentalSelfie_PTIT_Report_VI.pdf) · [Slides](../../defense_slides/README.md) | Git files |
| Run the phone prototype | [Android build](../../clinic-system/android-app/README.md) · [User guide](../../report/08_FEATURES_EN.md) | Git files, Node and Android build tools |
| Find a model, a score or the training method | [Five checkpoints](MODELS.md) · [Held-out evaluation](../reports/heldout/README.md) | Git files for evidence, LFS for PyTorch |
| Locate original and prepared images | [Publisher → Kaggle map](DATASETS.md) · [Dataset atlas](../../notebooks/00_dataset_atlas.ipynb) | Only the relevant sources |
| Reopen an experiment | [Kaggle notebooks by task](KAGGLE.md) · [Versioned inputs](kaggle.json) | Account access or the Git notebooks |
| Inspect RAG or the clinic workflow | [RAG and citations](../../report/07_RAG_EN.md) · [Clinic system](../../clinic-system/README.md) | Local UI for navigation. AI replies require online access. |

## 1. Clone and verify

Use PowerShell 7, Git, Git LFS and Python 3.11. The repository contains historical checkpoints. Skip automatic download of the full LFS history.

```powershell
git lfs install
$env:GIT_LFS_SKIP_SMUDGE = '1'
git clone --depth 1 https://github.com/Cheesenoice/oral-disease.git
Remove-Item Env:GIT_LFS_SKIP_SMUDGE
Set-Location oral-disease
py -3.11 src/scripts/verify_handoff.py
```

The first check uses only the Python standard library. It verifies five ONNX hashes, the links to their source manifests, the frozen data manifests and the repository paths in the Kaggle index. It does not load PyTorch objects or run inference. These checks assume a Git checkout with the line endings in .gitattributes. A GitHub source ZIP can contain small LFS pointer files. Use Git LFS for model recovery.

### Optional PyTorch recovery

```powershell
git lfs pull --include="clinic-system/android-app/models/source/*.pt,spacing_nwd/ciou_nwd_best.pt,spacing_nwd/common_anatomy_init.pt,data/runs/gum_binary_v8n_v4/**/best.pt,data/runs/spacing_iop_transfer_v2/**/best.pt"
py -3.11 src/scripts/verify_handoff.py --weights
```

For the held-out scripts, also populate the original training locations. Git LFS deduplicates identical objects.

```powershell
$archives = (Get-Content -Raw clinic-system/android-app/models/manifest.json | ConvertFrom-Json).archive -join ','
git lfs pull --include="$archives"
py -3.11 src/scripts/verify_handoff.py --weights --archive
```

The [public E11 recovery dataset](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-e11-public-handoff) contains five subject folders, output-free notebooks, input descriptions, the five selected PyTorch weights, four upstream or reference weights, an index and SHA256.json. Anyone can download the public copy. The [private E11 backup](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-e11-research-handoff) holds the original v1 files. Use [public v2](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-e11-public-handoff/versions/2) for current links. Public access does not require permission to view the backup. No training images or personal photos are in this bundle. The numbered folders organize copies without changing the original training jobs. Local-only preparation notebooks stay outside this Kaggle bundle.

To retrieve a single file with Kaggle CLI 2.2.3, sign in with your own account and run these commands. For an anonymous v2 download run `python src/scripts/download_public_handoff.py` with requests installed. See [the download options](PUBLIC_DATASETS.md).

```powershell
$bundle = 'trihuynhviprovcl/dentalselfie-e11-public-handoff'
kaggle datasets files $bundle --page-size 100
kaggle datasets download $bundle -f SHA256.json -p recovery
kaggle datasets download $bundle -f 05_spacing/spacing.pt -p recovery
```

Compare the file digest with the matching entry in SHA256.json before loading it. Use the label filenames in the Android manifest. Preserve the upstream teacher paths from [transfer.json](transfer.json). The [package builder](../../src/scripts/package_handoff.py) creates a local archive only, and requires an empty staging directory. Uploading or running a notebook is a separate decision.

## 2. Build the interface and Android APK

Install Node.js 24, JDK 17, Android SDK Platform 35 and Gradle 8.9. Set JAVA_HOME and ANDROID_HOME. Put Gradle, Node and Android platform-tools on PATH. The first build needs dependency downloads. The five FP32 ONNX files are ordinary Git assets.

```powershell
npm ci --prefix web-demo
npm test --prefix web-demo
npm run build --prefix web-demo
./clinic-system/android-app/build-local.ps1
adb install -r clinic-system/android-app/app/build/outputs/apk/debug/app-debug.apk
```

The default build is ARM64. Use the [Android guide](../../clinic-system/android-app/README.md) for x86_64 emulation and optional chat configuration. For a browser walkthrough run `npm run dev --prefix web-demo`. The Android bridge supplies local inference. The [separate Python image demo](../../src/web_demo/README.md) uses its own historical model registry. The [LAN API and portal](../../clinic-system/clinic-api/README.md) have a separate database and lifecycle.

For export parity, restore the approved validation examples under `data/demo_images/images`. Run `python clinic-system/android-app/export_models.py --skip-export` with a compatible PyTorch, Ultralytics, OpenCV and ONNX Runtime environment. Omit the flag only when generating new exports in a working copy. Review every hash and parity result before replacing the deployed assets. INT8 files are experimental. The phone package uses FP32.

## 3. Recreate the research environment

```powershell
py -3.11 -m venv .venv
./.venv/Scripts/Activate.ps1
python -m pip install -e ".[dev,research]"
python -m dentalselfie doctor
python -m pytest -q
python -m ipykernel install --prefix .venv --name dentalselfie
```

The editable install covers data tooling. Use the selected notebook's own package pins for training. For held-out CPU evaluation use a separate environment with the same project extras and the archived versions below.

```powershell
python -m pip install torch==2.11.0 torchvision==0.26.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install ultralytics==8.4.183
```

For D1 and D2 install UnRAR and put both original archives under the paths in [the data guide](DATASETS.md). The following shortcut uses the approved audit and locked membership. It checks SHA-256 and reconstructs missing prepared images and labels without redrawing the split. With both datasets already extracted you may use `--extracted` to skip archive unpacking.

```powershell
python src/scripts/restore_locked_data.py
```

Follow the [data steps](DATASETS.md) and then [held-out commands](../reports/heldout/README.md) using a disposable checkout. Test scripts write to docs/reports/heldout and stage temporary files under .venv/work. Compare with the committed CSV. Never adjust training or thresholds against those tests. A new run should log its own environment, dataset version, checkpoint digest and evaluation cohort.

## 4. Before retiring the workstation

- Verify a second checkout and keep the [source archive ledger](originals.json). Store the original archives on a separate drive with the same `data/raw` hierarchy. Run `python src/scripts/verify_handoff.py --originals X:/DentalSelfie-E11-recovery`. A backup on the same disk protects against deleting a folder, not disk failure.
- Keep approved parity photos, restricted publisher templates and any authorized local pilot studies separately. Git does not restore personal photos, API credentials, private databases, SDKs, the virtual environment or node_modules. The Kaggle recovery package does not contain those files.
- Preserve authorization and attribution for each dataset. If an input is unavailable, use its archived digest and source URL to request access. Do not silently swap to the latest dataset or present a new split as the published one.
- For another release, run the checks again from a clean checkout. No production deployment, patient-level independence or independent clinical validation is claimed.
