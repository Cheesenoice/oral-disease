# YOLO11m crowding comparison — 19 November 2026

Notebook 16.24 v1 completed on Kaggle using the frozen GigiKita crowding manifest, seed 51324, batch 32, AdamW, 640 px and 37 epochs. The comparison changes COCO-pretrained YOLO11s to YOLO11m; it is a model-scale screening experiment inspired by [Nebiaj et al.](https://www.mdpi.com/2304-6767/14/1/60), not a reproduction of the paper. Both runs use the same source-labelled train/validation split; source test was unopened. No patient IDs or independent clinical adjudication are available.

| Validation metric | YOLO11s 16.23 | YOLO11m 16.24 | Change, percentage points |
|---|---:|---:|---:|
| Precision | 64.18% | 65.66% | +1.48 |
| Recall | 65.07% | 64.32% | -0.75 |
| mAP50 | 66.63% | 66.52% | -0.11 |
| mAP50-95 | 30.70% | 30.95% | +0.25 |
| Training-cell time | 0.761 h | 1.492 h | +0.731 h |

These are best-checkpoint validation re-evaluations. Model m provides no demonstrated meaningful improvement in this single-seed experiment and nearly doubles measured training-cell time. No inference latency, memory, statistical significance, patient independence or clinical performance is established. Keep YOLO11s as the provisional candidate; the validation set was used for model selection. Spacing/diastema remains limited by insufficient compatible validation annotations.

Evidence: `data/runs/alignment_gigikita_crowding_yolo11m_v1/`; `summary.json` records manifest SHA-256 `44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488` and 5,516/1,357 train/validation images. `best.pt` SHA-256 `d1671f811e1b27917b5a08d5c7e3798ef8a8121f25d5ccfa689baab7c325d6f3` was verified against the recorded value; 37 epoch rows are present. The CLI log was recovered with `PYTHONUTF8=1` after an initial Windows encoding error. It confirms two Tesla T4 GPUs, the recipe, and 37 completed epochs. The log is retained under `.venv/work/kaggle/crowding_yolo11m_output/`.
