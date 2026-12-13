# 1.2 Cleaning and splitting

The audit quarantined 4,090 distinct images. Missing annotation accounts for 4,038 cases. Additional flags include unknown shapes or classes, invalid boxes and unresolved EXIF orientation. Flags can overlap. Retained images were normalized to RGB JPEG quality 95, maximum edge 1,280 pixels, without upsampling.

The seed-42 project split used observable groups and duplicate checks. Train contains 1,522 images / 4,651 boxes, validation 327 / 1,054, and reserved test 326 / 952. Patient identity was unavailable. Use the [prepared Kaggle input, version 1](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-data-v1/versions/1).

| Notebook | Experiment or processing task |
|---|---|
| [01_data_audit](../../../notebooks/01_data_audit.ipynb) | 01 — Source Extraction and Data Audit |
| [02_prepare_splits](../../../notebooks/02_prepare_splits.ipynb) | 02 — Cleaning, Normalization and Locked Evaluation Splits |
| [02b_upload_kaggle](../../../notebooks/02b_upload_kaggle.ipynb) | 02b — Package and Publish the Prepared Data to Kaggle |
