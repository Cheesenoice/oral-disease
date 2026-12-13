# Spacing clean-train checkpoint and overlap sensitivity

## Purpose

Recover the usable output from the spacing clean-train run and check whether four known cross-split duplicate pairs explain its validation score. The 477-image cohort remains primary. The 473-image cohort is a fixed sensitivity analysis formed by excluding the four previously documented validation copies; it is not a replacement selected for a higher score.

## Run and artifact verification

Kaggle kernel `ds-spacing-clean-train-yolo26s` ended with `ERROR` in its final notebook cell. Training artifacts were still written. The run directory is `runs/spacing_clean_train_26s`; the failed pasted cell searched `runs/spacing_specialist_26s`, so its `best.pt` assertion used the wrong run name. The collected run has 27 rows in `results.csv` against a 60-epoch cap, plus `best.pt`, `last.pt`, saved periodic weights and `args.yaml`. Treat it as a partial training run, not a completed 60-epoch experiment.

The recovered `best.pt` SHA-256 is `8bfa07e7b2388bcf0afc62305f7d953dcf76278b800fea35393395a141d15295`. It was loaded and evaluated locally using Ultralytics 8.4.183, CPU, image size 640, batch 8, and the source `gap_or_spacing` labels only. The full validation manifest SHA-256 is `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`.

## Results

| Fixed cohort | Images | Target boxes | Precision | Recall | mAP50 | mAP50-95 |
|---|---:|---:|---:|---:|---:|---:|
| Full primary validation | 477 | 215 | 55.76% | 55.81% | 52.64% | 22.40% |
| Known-pair-excluded sensitivity | 473 | 213 | 55.56% | 55.87% | 52.58% | 22.40% |
| Difference (473 minus 477) | -4 | -2 | -0.21 pp | +0.05 pp | -0.06 pp | +0.00 pp |

The four known pairs have negligible effect on this checkpoint's aggregate score. The result does not improve the YOLO11s matched reference (mAP50 55.10%, mAP50-95 22.62%), nor the earlier overlap-affected YOLO26s specialist (59.96%, 24.03%). The latter is not a clean comparator because its train set retained the four known counterparts. The clean-train score is the defensible result for this run, and it remains below the user's 70-80% aspiration.

## Interpretation and limits

- The 473-image score is a sensitivity result on the same repeatedly used development split, not an independent test score.
- Removing four known train/validation overlap pairs did not materially change mAP, so those duplicates are not the main cause of the modest score.
- The run stopped after 27 of 60 planned epochs; its outcome is a valid partial-run checkpoint, not evidence about the full 60-epoch recipe.
- Patient identity is unavailable, other near-duplicates may remain, and source background labels are not clinically verified.
- No source test images were used. Do not promote the 473 cohort as the primary validation or describe either result as clinical accuracy.

## Reproduction artifacts

- Checkpoint and training logs: `data/runs/spacing_clean_retrain_2026-11-21_raw/`
- Full validation evaluation and filtered 473-image sensitivity input: `.venv/work/spacing_16_40_eval/` and `.venv/work/spacing_16_40_eval_473/`
- Source validation manifest: frozen visible-alignment manifest above; excluded IDs are recorded in `data/runs/spacing_clean_validation_eval_v2/summary_clean_evaluation.json`.
- Source test remained unopened.

