# Frozen detector evaluation against slide 86

Validation numbers are the archived presentation results, rounded to two decimals. Test metrics below were computed locally from frozen PyTorch checkpoints. Differences are percentage points against the rounded reference. Neither weights nor settings were selected from these runs. These source tests are now opened. They are not a fresh benchmark for further model selection.

## Results

The first row per cohort is the source test view. The second is a post-hoc sensitivity check excluding flagged images, not a newly independent test. P and R are Ultralytics operating-point summaries, not fixed app thresholds. Positive counts images with target boxes.

| Cohort | Images | Positive | Boxes | P | R | AP50 | AP50–95 | Val50 | Val50–95 | Δ50 | Δ50–95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| caries | 326 | 322 | 952 | 86.37 | 87.18 | 92.69 | 71.44 | 94.12 | 73.01 | -1.43 | -1.57 |
| caries_screen | 315 | 311 | 922 | 86.38 | 87.31 | 92.52 | 71.23 | 94.12 | 73.01 | -1.60 | -1.78 |
| gingiva | 160 | 160 | 1877 | 93.28 | 95.36 | 96.16 | 54.74 | 96.00 | 56.22 | 0.16 | -1.48 |
| gingiva_screen | 126 | 126 | 1490 | 93.35 | 95.11 | 96.67 | 54.82 | 96.00 | 56.22 | 0.67 | -1.40 |
| crowding_gigi | 790 | 316 | 586 | 69.84 | 68.94 | 72.50 | 34.29 | 70.53 | 32.55 | 1.97 | 1.74 |
| crowding_gigi_screen | 361 | 138 | 271 | 66.49 | 68.84 | 69.53 | 34.01 | 70.53 | 32.55 | -1.00 | 1.46 |
| spacing_dental | 478 | 147 | 225 | 63.99 | 53.70 | 56.76 | 22.04 | 60.68 | 24.29 | -3.92 | -2.25 |
| spacing_dental_screen | 468 | 144 | 222 | 64.29 | 53.52 | 56.72 | 21.82 | 60.68 | 24.29 | -3.96 | -2.47 |
| calculus_close | 18 | 18 | 18 | 100.00 | 88.38 | 97.93 | 50.55 | 81.11 | 33.80 | 16.82 | 16.75 |
| calculus_close_screen | 1 | 1 | 1 | 96.84 | 100.00 | 99.50 | 79.60 | 81.11 | 33.80 | 18.39 | 45.80 |
| calculus_full | 122 | 122 | 798 | 41.57 | 44.74 | 38.63 | 17.39 | 52.26 | 24.93 | -13.63 | -7.54 |
| calculus_full_screen | 5 | 5 | 30 | 22.85 | 36.67 | 16.82 | 5.63 | 52.26 | 24.93 | -35.44 | -19.30 |
| crowding_fipdz | 116 | 116 | 185 | 77.31 | 68.11 | 76.42 | 40.86 | — | — | — | — |
| crowding_fipdz_screen | 20 | 20 | 31 | 81.59 | 64.52 | 73.98 | 41.19 | — | — | — | — |
| calculus_app | 5 | 5 | 14 | 0.18 | 14.29 | 0.43 | 0.09 | — | — | — | — |
| calculus_app_screen | 3 | 3 | 9 | 0.32 | 22.22 | 0.92 | 0.20 | — | — | — | — |
| calculus_gigi | 37 | 37 | 144 | 16.81 | 40.28 | 12.66 | 3.71 | — | — | — | — |
| calculus_gigi_screen | 4 | 4 | 15 | 18.74 | 26.67 | 11.72 | 1.80 | — | — | — | — |

## Interpretation and limits

- D1 caries and D2 gingiva use the frozen project test splits. Verified group disjointness, hashes and normalized labels against split manifests. D2 keeps grades 1 and 2 as one class and drops grade 0 boxes. All 160 test images have a target, so these data cannot establish performance on healthy mouths.
- GigiKita and Dental v1 use all source test images including empty target labels. GigiKita has 270 visual flags and 159 additional same-stem flags. Generic numbered filenames can collide. FIPDZ is a separate positive-only check with 96 of 116 flagged. No patient independence is established.
- Calculus follows the positive-only design of the two validation cohorts. Oral Hygiene has 18 target-positive images of 47, Singh868 has 122 of 867. GigiKita and Dental App are supplemental sources with 37 of 790 and 5 of 20. No negatives were inferred from other disease labels. After screening only 1 close-up and 5 Singh868 images remain. Do not use either screened score as a reliable estimate. The raw scores may be affected by source reuse.
- Potential overlap was screened without using predictions. D1 and D2 used group and SHA checks plus visual screening. ZIP cohorts used same-source pre-Roboflow stems, SHA-256 and 64-bit DCT perceptual hashes within six bits including horizontal reflection. Calculus also used SIFT matching with a 0.72 ratio test and at least eight RANSAC homography inliers (5 px, 512 square) against the selected 287 train and 153 val references. SIFT logs the first qualifying hit. Flags can over- or under-detect reuse. Screening excludes neither all possible cross-dataset reuse nor patient-level overlap. It does not cover ancillary pretraining sources such as IOP or MIO.
- The 16.64 spacing paper checkpoint and the app source project_control_best.pt have different file hashes but all 708 model state entries matched exactly via torch.equal. Other four checkpoints match the app source manifest. This is not an Android ONNX benchmark. Runtime or batch shape differences from historical Kaggle validation can affect comparisons.

## Reproduction

From the project root with the project virtual environment active, run these commands in order using a fresh .venv/work/heldout staging directory. Source archives, manifests and weights must match the recorded versions. No training occurs. Ultralytics requires train and val YAML keys, which are placeholders in this test-only staging area. Never use these files for training.

```powershell
python src/scripts/evaluate_frozen_holdouts.py caries gingiva
python src/scripts/stage_frozen_holdouts.py
python src/scripts/evaluate_frozen_holdouts.py calculus_close calculus_full calculus_app calculus_gigi spacing_dental crowding_gigi crowding_fipdz
python src/scripts/screen_d1_d2_holdouts.py
python src/scripts/screen_frozen_holdouts.py calculus crowding spacing
python src/scripts/score_screened_holdouts.py caries gingiva calculus_close calculus_full calculus_app calculus_gigi crowding_gigi crowding_fipdz spacing_dental
```

Each cohort JSON contains the model digest, parameters, runtime and raw scores. CSV files contain input digests and box counts. The flags files record screening decisions. sources.json lists the raw ZIP checksums. comparison.csv is the archived comparison snapshot.
