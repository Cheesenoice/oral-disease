# Spacing full-frame vs SAHI inference - results (22 November 2026)

## Decision

Do not promote SAHI for the current `gap_or_spacing` detector. On the fixed 477-image primary validation, tile-only SAHI reduces mAP50 from 51.74% to 23.70% and mAP50-95 from 21.16% to 6.88%. The full-frame-plus-tiles hybrid falls further to 17.27% / 4.85%. Both variants also take substantially longer per image. Keep standard full-frame YOLO11m@960 as the correct inference path for this checkpoint; the project-wide best remains YOLO11s@640 at 55.10% / 22.62%.

## Method and controls

The method transfer is motivated by Akyon et al.'s SAHI paper, which reported gains on VisDrone/xView aerial-object benchmarks; those results do not predict performance on dental close-ups. Notebook 16.48 version 4 evaluated the same frozen YOLO11m checkpoint under three inference arms: standard 960 px full-frame; 320 px SAHI tiles with 20% overlap; and full-frame plus tiles merged with GreedyNMM at IoU 0.50. Each Ultralytics prediction call used confidence floor 0.001, default NMS IoU 0.70 and max_det 300. In SAHI arms these are per crop/prediction call before merging, not a 300-box cap on the final image. All arms then use one common `pycocotools` COCO evaluator with standard `maxDets=[1,10,100]`. No model was retrained. [Akyon et al., IEEE ICIP 2022](https://ieeexplore.ieee.org/abstract/document/9897990).

| Item | Value |
|---|---:|
| Kernel/version | `trihuynhviprovcl/ds-spacing-sahi-inference-20261122/4` |
| Source manifest SHA-256 | `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b` |
| Checkpoint SHA-256 | `d8123a0265e0c6c49120198c2057eecfcf0457b0531bbde62e0acb78ad444e0d` |
| Primary validation | 477 images / 215 boxes |
| Sensitivity cohort | 473 images / 213 boxes; four known duplicate counterparts excluded |
| Source test | Not opened |

## Results on fixed primary validation

| Inference arm | mAP50 | mAP50-95 | Seconds/image | Relative latency |
|---|---:|---:|---:|---:|
| Full-frame | 51.74% | 21.16% | 0.094 | 1.00x |
| SAHI tile-only | 23.70% | 6.88% | 0.313 | 3.34x |
| Hybrid | 17.27% | 4.85% | 0.393 | 4.18x |

| SAHI arm | Delta mAP50 vs full-frame | Delta mAP50-95 vs full-frame |
|---|---:|---:|
| SAHI tile-only | -28.04 pp | -14.28 pp |
| Hybrid | -34.47 pp | -16.30 pp |

## Sensitivity and metric caveat

On the 473-image sensitivity cohort, the standard arm scored 51.34% / 21.12%, tile-only 23.54% / 6.90%, and hybrid 17.56% / 4.92% (mAP50 / mAP50-95). The direction and scale of the result are consistent with the primary cohort.

AP75 is recorded as `-1` by this run and is **not a valid metric**. The evaluator built IoU thresholds with `np.arange(0.50, 0.96, 0.05)`, whose value for nominal 0.75 is 0.7500000000000002; COCO summary matches the requested 0.75 by exact equality and therefore returns -1. AP50 and AP50-95 are valid; AP50-95 averaged the ten thresholds and uses maxDets 100. The Ultralytics full-frame cross-check was 51.92% mAP50 versus 51.74% from the common evaluator (0.18 pp difference); all arm comparisons use the common evaluator.

## Interpretation and limits

- Slicing does not restore detail absent from these 512 px images. It introduces tile boundaries/context loss and merges more fragmented candidates; both SAHI arms perform much worse on this benchmark.
- SAHI tile-only is 3.34x slower and hybrid 4.18x slower than full-frame based on the measured T4 run. These timings are notebook inference means, not device/mobile measurements.
- The 477-image development validation was reused during model selection. Patient independence is unverified; broad source annotations have not been clinically adjudicated. These are dataset metrics, not clinical performance claims.
- The 473-image set is a predeclared sensitivity check, not an independent test. No test images were opened.

## Artifacts

- Executed notebook: [`16_48_spacing_sahi_inference.ipynb`](../../../notebooks/alignment/16_48_spacing_sahi_inference.ipynb)
- Collected Kaggle output and per-file hashes: [`data/runs/spacing_sahi_inference_20261122_v4`](../../../data/runs/spacing_sahi_inference_20261122_v4/)
- Kaggle summary SHA-256: `83e72a58ba6a1ee253a11b86037ff96bb9bfc0d9a7083e4af7476ecd6f3432f9`

## Next step

Close the SAHI branch as a negative inference-method result. Continue the separate matched YOLOv8s-P2 architecture experiment already running. Use the freed Kaggle slot for the predeclared crowding YOLO26s base-vs-FIPDZ-add-on WBF comparison; do not retune these validation cohorts.
