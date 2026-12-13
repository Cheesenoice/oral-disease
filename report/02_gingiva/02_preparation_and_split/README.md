# 2.2 Cleaning, grouping and derived inputs

Exclude 28 images in exact-duplicate annotation conflicts and one image with invalid geometry. The locked source split contains 747 train images, 160 validation and 160 reserved test. ROI pairs inherit their parent assignment. Notebook 05 generated 8,969 training and 1,920 validation pairs. Each pair has a local crop and a 1.5× context view. The no-visible class accounts for just 49 validation ROIs. Treat the source photo as the unit of grouping. Multiple ROIs in a mouth are correlated.

![Construction of an ROI and its context](../../figure/technical_02_context.png)

[Paired ROI input](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-roi-v1) · [Raw-resolution crops](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-raw-roi-v1) · [Binary input attached to the 15.2 kernels](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-gum-binary-v1)

| Notebook | Experiment or processing task |
|---|---|
| [01_data_audit](../../../notebooks/01_data_audit.ipynb) | 01 — Source Extraction and Data Audit |
| [02_prepare_splits](../../../notebooks/02_prepare_splits.ipynb) | 02 — Cleaning, Normalization and Locked Evaluation Splits |
| [02b_upload_kaggle](../../../notebooks/02b_upload_kaggle.ipynb) | 02b — Package and Publish the Prepared Data to Kaggle |
