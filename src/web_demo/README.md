# DentalSelfie local web demo

This prototype provides two branches: oral disease screening and visible aesthetics/alignment. It loads one selected checkpoint per source label from `models.json`; it does not run the research ablations, smoke checkpoints, or ROI-only gingival classifiers. The ROI classifiers expect pre-cropped gum inputs and are not full-image detectors.

## Run

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe src/web_demo/server.py
```

Open `http://127.0.0.1:8765`. Stop the server with `Ctrl+C`. The server binds only to loopback, runs inference on CPU, and never persists or forwards uploaded images. If the environment does not have the project venv yet, install the base dependencies and Ultralytics:

```powershell
uv sync --extra research
.\.venv\Scripts\python.exe -m pip install ultralytics==8.4.183
```

The app reads the checkpoints directly from `data/runs/`. The `models.json` registry records the chosen checkpoint, source validation evidence, labels and known limits. These metrics are not phone-domain performance or clinical validation.

## Demo images

See the local-only images in `data/demo_images/images/` and their source/split manifest in `data/demo_images/demo_manifest.csv`. They are positive examples sampled from source validation splits to make the UI easy to demonstrate. They are not independent test images and do not establish accuracy.
