# DentalSelfie E11 · Public Kaggle downloads

**[Open the public handoff](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-e11-public-handoff)** · **[Original v1 ZIP, 131 MB](https://api.kaggle.com/v1/datasets/download/trihuynhviprovcl/dentalselfie-e11-public-handoff?datasetVersionNumber=1)** · [Selected model guide](MODELS.md) · [Training notebook directory](KAGGLE.md)

All 22 team datasets below returned public metadata and file listings without a Kaggle login at the release check. The original v1 ZIP was downloaded anonymously. Every v2 file was verified individually. All 49 files matched the release package, including the SHA-256 ledger. No API key is needed for this ZIP.

All 22 public datasets are hosted by **trihuynhviprovcl**. The E11 public handoff preserves the original package in v1. Use v2 for the current dataset links. Model weights and notebook code are identical in both versions.

## Download v2 without a Kaggle account

Kaggle returned HTTP 404 for the combined v2 ZIP during migration. The [downloader](../../src/scripts/download_public_handoff.py) retrieves each file using its versioned public URL. From the Git checkout with Python 3.11 and requests installed, run the following command.

```powershell
python src/scripts/download_public_handoff.py
```

It checks the ledger against the Git digest and verifies all files in `.venv/work/e11-public`. Rerun to resume. The v1 ZIP above contains the original input links, so consult [the current directory](KAGGLE.md) when replaying from v1.

## Start here

The handoff contains 18 notebooks with outputs removed, five selected PyTorch detectors, four upstream or comparison weights, and supporting metadata. Open README.md, then index/MODELS.md. The image datasets are separate. For the exact training versions use the [publisher and input map](DATASETS.md). For instance, the directory lists the current code version, while training run 04 used code v10.

| Folder | Selected model | Main notebook |
|---|---|---|
| 01_caries | caries.pt | 04, then 10.2 for the reported evaluation |
| 02_gingiva | gingiva.pt | 15.2n teacher → 15.12 |
| 03_calculus | calculus.pt | 14.47 |
| 04_crowding | crowding.pt | 16.54 training → 16.55 resolution evaluation |
| 05_spacing | spacing.pt | 16.62 transfer → 16.64 comparison → 16.70 project control |

## Verify the download

Extract the ZIP into an empty folder. Run this Python 3.11 snippet in the directory containing SHA256.json. It checks the 48 entries covered by the ledger without loading a model. Compare the selected weight hashes against the [Git manifest](../../clinic-system/android-app/models/manifest.json) before using them.

```python
from pathlib import Path
import hashlib, json

checks = json.loads(Path("SHA256.json").read_bytes())
for name, expected in checks.items():
    with Path(name).open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(name)
print(f"Verified {len(checks)} files")
```

## The other 21 public datasets

Each link opens the original Kaggle dataset. Versions in these tables reflect the availability check. The direct file links for a particular training run are documented separately in [the input guide](DATASETS.md). The original source licenses and attribution requirements still apply. Access to private kernel histories is independent of dataset access.

### Shared research inputs and outputs

| Purpose | Kaggle dataset | Latest at check |
|---|---|---:|
| D1 caries and D2 gingival regions | [trihuynhviprovcl/dentalselfie-data-v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-data-v1) | v1 |
| Project code for early runs | [trihuynhviprovcl/dentalselfie-code](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-code) | v14 |
| Archived YOLO results from v4 | [trihuynhviprovcl/dentalselfie-yolo-v4-results](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-yolo-v4-results) | v1 |
| Ensemble research weights | [trihuynhviprovcl/ds-ensemble-research-checkpoints](https://www.kaggle.com/datasets/trihuynhviprovcl/ds-ensemble-research-checkpoints) | v1 |
| Research comparison outputs | [trihuynhviprovcl/ds-overnight-research-results-20261120](https://www.kaggle.com/datasets/trihuynhviprovcl/ds-overnight-research-results-20261120) | v2 |

### Gingival appearance

| Purpose | Kaggle dataset | Latest at check |
|---|---|---:|
| Binary gingival regions | [trihuynhviprovcl/dentalselfie-gum-binary-v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-binary-v1) | v1 |
| Source-resolution gingival crops | [trihuynhviprovcl/dentalselfie-gum-raw-roi-v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-raw-roi-v1) | v1 |
| Gingival ROI crops | [trihuynhviprovcl/dentalselfie-gum-roi-v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-roi-v1) | v1 |

### Calculus

| Purpose | Kaggle dataset | Latest at check |
|---|---|---:|
| Screened oral hygiene images | [trihuynhviprovcl/dentalselfie-calculus-oralhygiene-screened](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-calculus-oralhygiene-screened) | v1 |
| Additional calculus positives | [trihuynhviprovcl/ds-additional-calculus-positives](https://www.kaggle.com/datasets/trihuynhviprovcl/ds-additional-calculus-positives) | v1 |
| Calculus crop benchmark | [trihuynhviprovcl/ds-calculus-crop-benchmark](https://www.kaggle.com/datasets/trihuynhviprovcl/ds-calculus-crop-benchmark) | v1 |

### Crowding

| Purpose | Kaggle dataset | Latest at check |
|---|---|---:|
| GigiKita grouped crowding | [trihuynhviprovcl/dentalselfie-crowding-gigikita-v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-crowding-gigikita-v1) | v1 |
| FIPDZ screened crowding add-on | [trihuynhviprovcl/dentalselfie-fipdz-crowding-train-addon-v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-fipdz-crowding-train-addon-v1) | v2 |

### Spacing and related alignment studies

| Purpose | Kaggle dataset | Latest at check |
|---|---|---:|
| Visible alignment training and validation | [trihuynhviprovcl/dentalselfie-visible-alignment-v2](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-visible-alignment-v2) | v2 |
| GHQWDO training positives | [trihuynhviprovcl/ghqwdo-v2-diastema-train-only](https://www.kaggle.com/datasets/trihuynhviprovcl/ghqwdo-v2-diastema-train-only) | v1 |
| Screened 93-image add-on | [trihuynhviprovcl/spacing-addon-screened-93-v1](https://www.kaggle.com/datasets/trihuynhviprovcl/spacing-addon-screened-93-v1) | v1 |
| Teeth Gap training add-on | [trihuynhviprovcl/teeth-gap-train-addon-v1](https://www.kaggle.com/datasets/trihuynhviprovcl/teeth-gap-train-addon-v1/versions/2) | v2 |
| Teeth Gap study | [trihuynhviprovcl/dentalselfie-teeth-gap-20261119](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-teeth-gap-20261119) | v1 |
| Alignment notebook archive | [trihuynhviprovcl/dentalselfie-alignment-notebook](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-alignment-notebook) | v3 |
| Occlusal alignment source | [trihuynhviprovcl/dentalselfie-alignment-occlusal-source](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-alignment-occlusal-source) | v1 |
| YOLO11s alignment weights | [trihuynhviprovcl/ds-visible-alignment-yolo11s-weights](https://www.kaggle.com/datasets/trihuynhviprovcl/ds-visible-alignment-yolo11s-weights) | v2 |
