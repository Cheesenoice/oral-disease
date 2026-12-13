# 1. Sources and annotation

| Source | Annotation available | Use |
|---|---|---|
| Singh868 D3 v1 | Multi-class oral-disease boxes | Extract calculus boxes for the original full-image benchmark. |
| oralhygienedetection2 v1 | Close-up photos with calculus boxes | Build a separate positive-only crop benchmark. |
| Additional screened calculus exports | Source boxes | Supplement training after comparison to the validation views. |
| PKNU | Image-level positive/normal labels | Investigate negative training and weak supervision. Pseudo-boxes were experimental training targets. |

[Original Kaggle data](https://www.kaggle.com/datasets/singh868/multi-class-oral-disease-detection-dataset) · [Additional-source preparation record](../../../docs/reports/calculus_grouped/additional_calculus_preparation_summary.json) · [PKNU source record](../../../docs/reports/calculus_grouped/pknu_summary.json)

The task is class-specific localization. The output is a normalized box on the image. The source label coverage determines which images can support evaluation. Positive-only snapshots provide little information about false alarms on mouths with no calculus.
