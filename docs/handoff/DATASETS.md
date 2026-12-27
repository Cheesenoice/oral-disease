# Source archives and versioned Kaggle inputs

[Restore the original archives](RESTORE_ORIGINALS.md) · Direct downloads, versioned exports and PowerShell integrity checks.

[Public inputs and public backup](PUBLIC_DATASETS.md) · [Handoff](README.md) · [Checkpoint selection](MODELS.md) · [All project datasets and notebooks](KAGGLE.md)

For a training replay use the prepared links. For a data audit obtain the original releases, store them under the exact [original archive paths](originals.json) and check the digests. The 17 local archives include exploratory datasets. Only the inputs listed for a given track are required. IOP was read on Kaggle and is separate from the 17 archives. The project does not grant permission to redistribute third-party images.

## Publisher to prepared input

| Task | Original source | Kaggle input for the reported run |
|---|---|---|
| D1 caries | [Zenodo 14827784](https://zenodo.org/records/14827784), Dataset.zip | [D1 and D2 v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-data-v1/versions/1) and [training code v10](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-code/versions/10) |
| D2 gingival regions | [Mendeley 3253gj88rr v1](https://data.mendeley.com/datasets/3253gj88rr/1), Dataset.rar | [Binary regions v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-binary-v1/versions/1) |
| Gingival weak supervision | [MIO, Zenodo 22047269](https://zenodo.org/records/22047269), SANO.zip and GINGIVITIS.zip | Notebook 15.12 downloads both archives. Enable Internet. Use the 15.2n v4 teacher. |
| Calculus, full views | [Singh868 oral dataset](https://www.kaggle.com/datasets/singh868/multi-class-oral-disease-detection-dataset/versions/1) | Same v1 input, filtered by the notebook |
| Calculus, close views | [OralHygieneDetection2 v1](https://universe.roboflow.com/oralhygienedetection/oralhygienedetection2-pqbvd/dataset/1) | [Crop benchmark v1](https://www.kaggle.com/datasets/trihuynhviprovcl/ds-calculus-crop-benchmark/versions/1) |
| Calculus, extra training positives | [Dental App v8](https://universe.roboflow.com/dental-app/dental-app/dataset/8) and [GigiKita v1](https://universe.roboflow.com/gigikita/discloration-and-6-cases-yaubs/dataset/1) | [Additional positives v1](https://www.kaggle.com/datasets/trihuynhviprovcl/ds-additional-calculus-positives/versions/1) |
| Crowding, core | [GigiKita v1](https://universe.roboflow.com/gigikita/discloration-and-6-cases-yaubs/dataset/1) | [GigiKita v1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-crowding-gigikita-v1/versions/1) |
| Crowding, additional training | [FIPDZ v1](https://universe.roboflow.com/dental-examination/crowded-teeth-fipdz-o7tqa/dataset/1) | [Screened add-on v2](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-fipdz-crowding-train-addon-v1/versions/2) |
| Spacing | [Okasha Dental v1](https://universe.roboflow.com/okasha/dental-ktzqf/dataset/1) | [Visible alignment v2, Kaggle version 1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-visible-alignment-v2/versions/1) |
| Central tooth masks | [IOP-Compass mirror](https://www.kaggle.com/datasets/ahmedbassuni/iop-compass-teeth-dataset) | Same input. 16.62 staging did not pin the mirror version. Prefer the archived mask teacher for 16.64. |
| Spacing crop comparison only | [AI WideTech v2](https://universe.roboflow.com/ai-widetech-kpxhm/ghqwdo-glvhdvh/dataset/2) | [GHQWDO v1](https://www.kaggle.com/datasets/trihuynhviprovcl/ghqwdo-v2-diastema-train-only/versions/1), required by the 16.70 comparison, excluded from its selected control |

File listings for these Kaggle inputs plus the [v4 detector results](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-yolo-v4-results/versions/1) were accessible at handoff. A listing checks current access only. It does not validate every byte of an older version. Roboflow links point to version pages from the downloaded YAML files. Choose YOLOv8 export. Regenerated ZIP metadata can change. Preserve the original and compare member and manifest hashes before accepting a replacement.

## If the prepared inputs disappear

Work in a disposable copy. Several preparation scripts write outputs under existing paths. Compare new results to the committed receipts before adopting any changes.

1. **D1/D2.** Place the archives at `data/raw/caries/Dataset.zip` and `data/raw/gum/Dataset.rar`. Use a RAR extractor supported by the local toolchain. Follow [01 audit](../../notebooks/01_data_audit.ipynb) and [02 normalization](../../notebooks/02_prepare_splits.ipynb). Convert LabelMe regions to enclosing boxes. Use the approved class map, group constraints and seed 42. The [data card](../reports/data_preparation/DATA_CARD.md) and [split locks](../../data/manifests/) give expected counts and hashes. D1 has 1,522 / 327 / 326 and D2 has 747 / 160 / 160 train / validation / test images. Notebook 02b publishes data and is unnecessary for local recovery.
2. **Gingiva.** [15.1](../../notebooks/gingivitis/15_1_binary_gingival_data.ipynb) merges grades 1 and 2, drops grade 0 boxes and preserves the source splits. [Prepare the binary package](../../src/scripts/prepare_gingival_kaggle.py). The [ROI](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-roi-v1) and [source-resolution ROI](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-raw-roi-v1) datasets support separate classifier experiments.
3. **Calculus.** Follow the [group membership and exclusions](../reports/calculus_grouped/README.md), [14.21 close views](../../notebooks/calculus/14_21_oralhygiene_benchmark_preparation.ipynb) and [14.25 additional positives](../../notebooks/calculus/14_25_additional_calculus_preparation.ipynb). Reuse the saved inclusion lists for the 287 training images and the 127 + 26 validation views. Do not treat missing annotations for other conditions as proof of absence.
4. **Crowding.** [16.20 source audit](../../notebooks/alignment/16_20_external_candidate_audit.ipynb) prepares the workspace used by [GigiKita grouping](../../src/scripts/prepare_gigikita_crowding.py). Keep class 2, exclude conflicting duplicate labels and retain the frozen 5,516 / 1,357 split. [Prepare the FIPDZ add-on](../../src/scripts/prepare_crowding_fipdz_addon.py) using class 0. Add 267 screened training examples only. Verify 5,783 training images in 16.54.
5. **Spacing.** [16.16 source audit](../../notebooks/alignment/16_16_roboflow_candidate_audit.ipynb) prepares visible alignment. Select source class 6, gap_or_spacing. The ZIP filename contains “version-2” but its source YAML identifies Dental **v1**. Exclude the four specified train IDs in the downstream notebook. Verify 15,030 training images and 477 validation images, with 8,223 and 215 boxes. IOP masks teach tooth anatomy, not gap labels.

## Restore checks

From the repository root, `python src/scripts/verify_handoff.py --originals .` checks the complete original archive collection. For an external recovery folder, replace the dot with the directory **containing** `data/raw`. For a single track use [originals.json](originals.json) and PowerShell `Get-FileHash -Algorithm SHA256 <file>`. Local SHA-256 values identify the team's copies. See the [publisher records](../../src/configs/sources.json) for independent checksums where available.

For test evaluation, restore D1/D2 prepared images and labels including test, the [source ZIPs](../reports/heldout/sources.json) and the archived weights. Kaggle training packages alone are insufficient for the full held-out protocol. The [test instructions](../reports/heldout/README.md) include duplicate screening and the complete results.
