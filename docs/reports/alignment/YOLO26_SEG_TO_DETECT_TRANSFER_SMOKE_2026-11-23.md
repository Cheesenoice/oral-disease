# YOLO26 Segmentation-to-Detection Transfer Smoke

## Result

Kaggle CPU notebook `hngphc73/ds-spacing-yolo26-task-transfer-smoke`, version 1, completed successfully. It loaded official YOLO26s detection and segmentation checkpoints, copied only same-name, same-shape tensors before the task head, and completed a detector forward pass after partial loading.

| Evidence | Result |
|---|---:|
| Ultralytics / PyTorch | 8.4.183 / 2.11.0+cpu |
| Compatible representation tensors | 468 / 468 |
| Compatible representation parameters | 9,045,102 / 9,045,102 (100%) |
| Detection-specific head copied | No |
| Forward pass | Passed |
| Detection checkpoint SHA-256 | `646f8bc3fe0a656803d95c294f7852321748cb29d13466a1af8862e2db384a1b` |
| Segmentation checkpoint SHA-256 | `3da1d83e31caec96f9300eb4064f4f62882c133c7c264d63dfe61a7c197837a4` |

The predeclared transfer gate was at least 90% of representation parameters; it passed. This validates architecture/key compatibility only. It does not show that tooth-mask pretraining improves spacing detection.

## Next experiment

Prepare a matched pair on the unchanged visible-alignment train/validation manifests: a standard COCO-pretrained YOLO26s spacing detector and a YOLO26s-seg model first trained on IOP-Compass FDI 11/21 tooth contours, with compatible representation tensors transferred into the detection model before identical spacing fine-tuning. Train one process on each T4 GPU under `hngphc73`. Use the fixed 477-image validation for development comparison and report it as reused; also report the predeclared 473-image overlap-excluded sensitivity cohort. Keep IOP source validation/test metrics excluded.

The IOP source JSON schema was checked against a downloaded CC0 sample and the official adapter: `teeth[]` records identify `FDI_NUM` and contain polygon `contours`; the sample's 11/21 instances each have one contour. Conversion must still audit all selected records, reject invalid/out-of-bounds contours, save a seeded overlay gallery and hash the generated manifest before training.

## Research basis

The [IOP-Compass 2026 dataset paper](https://papers.miccai.org/miccai-2026-sat/ODIN_024.html) describes standardized intraoral views and expert-verified FDI tooth-instance masks. The [official dataset adapter](https://github.com/AImageLab-zip/IOP-Compass/blob/main/src/iop_compass/data/adapter.py) confirms that tooth contours and FDI identifiers are the source annotation fields. These sources motivate a tooth-anatomy pretraining experiment; neither reports spacing-detection AP for this transfer setup, so no expected gain is inferred from their scores.
