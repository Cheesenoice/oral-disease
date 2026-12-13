# 1.3 Controlled model comparison

Start with the pretrained YOLOv8n detector. Change the architecture to YOLO26n while retaining the task, prepared source and validation manifest. The two shared training notebooks also contain a separate gingival task. Recover the completed v4 checkpoints from the [results package](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-yolo-v4-results). Notebook 10.2 reuses both weights across clean, blurred, darkened and JPEG-compressed copies of the same photos.

| Notebook | Experiment or processing task |
|---|---|
| [03_yolov8n_baseline](../../../notebooks/03_yolov8n_baseline.ipynb) | 03_yolov8n_baseline |
| [04_yolo26n_comparison](../../../notebooks/04_yolo26n_comparison.ipynb) | 04_yolo26n_comparison |
| [10_2_caries_full_image_audit](../../../notebooks/10_2_caries_full_image_audit.ipynb) | 10.2 Caries full-image audit |
