# Spacing paper-recipe experiment - results (21 November 2026)

## Decision

Do **not** promote YOLO11m as the best spacing detector. Its 960-pixel result improves on the matched YOLO11s-at-960 reference, but remains below the strongest existing YOLO11s-at-640 result on the same fixed primary validation. This is a useful resolution-sensitive method comparison, not a 70-80% mAP50 result.

## Experiment

Notebook `16_43_spacing_paper_recipe_yolo11m.ipynb` trained COCO-pretrained YOLO11m with a 960-pixel input, AdamW, RandAugment, random erasing and a 9-hour epoch-boundary guard. It reached the guard after **66 of 100 requested epochs** and **9.134 measured training hours**. The best checkpoint is `data/runs/spacing_paper_recipe_yolo11m_v1/weights/best.pt`.

The method is motivated by the 2026 YOLO11 orthodontic study, which uses YOLO11m, high-resolution images and a comparable augmentation/optimizer recipe. This is a **paper-motivated transfer**, not an exact reproduction: the study's images, label/view policy and data are not the same as this project's data. [Nebiaj et al., Dentistry Journal 2026](https://www.mdpi.com/2304-6767/14/1/60).

| Item | Value |
|---|---|
| Kernel/version | `trihuynhviprovcl/ds-spacing-paper-recipe-yolo11m/1` |
| Source manifest SHA-256 | `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b` |
| Training split | 15,030 images; 8,223 `gap_or_spacing` boxes |
| Primary validation | Fixed 477 images; 215 boxes |
| Sensitivity cohort | 473 images; 213 boxes, excluding four known overlap pairs |
| Test split | Not opened |
| Candidate best checkpoint SHA-256 | `d8123a0265e0c6c49120198c2057eecfcf0457b0531bbde62e0acb78ad444e0d` |
| Matched YOLO11s reference SHA-256 | `d238b1fa2496648c08e4aae42dce655df7087d55d1c4795fd3f51aaa130720a1` |

## Fixed validation results

| Model | Cohort | Eval size | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---:|---:|---:|---:|---:|
| YOLO11s reference | Full 477 | 640 | 65.48% | 53.49% | 55.10% | 22.62% |
| YOLO11m paper recipe | Full 477 | 640 | 55.97% | 44.94% | 45.96% | 18.38% |
| YOLO11s reference | Full 477 | 960 | 56.91% | 50.70% | 48.81% | 18.90% |
| YOLO11m paper recipe | Full 477 | 960 | 61.23% | 50.68% | 51.92% | 21.09% |
| YOLO11s reference | Sensitivity 473 | 640 | 65.25% | 53.52% | 54.70% | 22.50% |
| YOLO11m paper recipe | Sensitivity 473 | 640 | 55.13% | 45.07% | 45.71% | 18.35% |
| YOLO11s reference | Sensitivity 473 | 960 | 56.69% | 50.70% | 48.64% | 18.81% |
| YOLO11m paper recipe | Sensitivity 473 | 960 | 61.01% | 50.68% | 51.51% | 21.03% |

## Interpretation

- At matched **960-pixel evaluation**, YOLO11m improves on YOLO11s by **+3.11 percentage points mAP50** and **+2.19 points mAP50-95** on the full 477-image cohort. The 473-image sensitivity result shows a similar gain: +2.87 and +2.22 points.
- At matched **640-pixel evaluation**, YOLO11m is worse: **-9.14 points mAP50** and **-4.24 points mAP50-95**.
- The best existing result remains YOLO11s at 640: **55.10% mAP50 / 22.62% mAP50-95**. Against that reference, the best YOLO11m result (960) is still **-3.18 / -1.53 points**. Neither result reaches the aspirational 70-80% mAP50 range.
- Removing the four known overlap-pair images from validation changes YOLO11m-at-960 from 51.92/21.09 to 51.51/21.03. This small change suggests those four pairs do not explain the score, but it does not establish patient independence or rule out other lineage overlap.
- Training `results.csv` has 66 epochs; its highest validation mAP50-95 occurs at epoch 26 (21.07%). The same source validation was used during checkpoint selection and final evaluation, so these are development metrics, not an untouched test estimate.

## Evidence and limits

Kaggle reported `COMPLETE`. The local `best.pt` hash matches the checkpoint hash printed for every candidate evaluation record. `results.csv`, training/evaluation plots and validation prediction mosaics are retained in [`data/runs/spacing_paper_recipe_yolo11m_v1`](../../../data/runs/spacing_paper_recipe_yolo11m_v1/). The JSON [`summary_from_kaggle_log.json`](../../../data/runs/spacing_paper_recipe_yolo11m_v1/summary_from_kaggle_log.json) is explicitly reconstructed from the authenticated, version-pinned Kaggle API log because the output pull did not expose the notebook's own `spacing_paper_recipe_artifacts/summary.json` file.

Patient IDs are unavailable, patient-disjoint validation is unverified, the validation set has been reused during model development, and the broad source boxes have not been clinically adjudicated. The 473-image cohort is secondary sensitivity analysis; the fixed full 477-image validation remains primary. No test data was opened or tuned on.

## Next decision

Keep YOLO11s-at-640 as the current best spacing detector. Finish the corrected, matched YOLOv8s versus YOLOv8s-P2 experiment before choosing the next method block. If P2 is neutral or worse, use the evidence-backed next step already planned: a train-only, visually reviewed annotation-quality ablation with the full 477-image primary validation unchanged. Do not modify validation labels or select a “clean” subset to inflate the reported score.
