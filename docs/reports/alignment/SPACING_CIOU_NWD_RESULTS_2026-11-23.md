# CIoU-NWD Spacing Ablation Results

**Kaggle run:** `hngphc73/ds-spacing-ciou-nwd-ablation`, version 2, COMPLETE  
**Metric source:** version-pinned Kaggle `comparison.json` downloaded from version 2; both checkpoint SHA-256 values were independently checked against that manifest  
**Manifest:** `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`

## Paired method

Both arms start from the same reconstructed anatomy-transfer initialization (SHA-256 `79cd1f987d0dc53a68bbd7ea68dca69d2f71fe51fb5abd86c657b552a85723be`). One T4 trained the native CIoU control and the other trained the 50/50 CIoU-NWD box regression variant. Data, seed, detector, assignment, classification, L1 term, schedule and evaluator were matched. NWD scale `C=17.787811838447134` pixels was derived from the 8,223 frozen train boxes only. No validation labels contributed to the scale. No IOP gap boxes or source test data were used.

## Results

Percentages below are from the pinned `comparison.json` printed in the version-2 Kaggle logs. Both checkpoint hashes were independently rechecked against the downloaded files; see the artifact verification section below.

| Cohort / arm | Precision | Recall | AP50 | AP50–95 | Epochs |
|---|---:|---:|---:|---:|---:|
| Primary 477 — CIoU control | 66.14% | 53.02% | 57.09% | 22.42% | 36 |
| Primary 477 — CIoU-NWD | 66.34% | 59.53% | 60.68% | 24.29% | 59 |
| Delta | +0.20 pp | +6.51 pp | **+3.59 pp** | **+1.87 pp** | — |
| Sensitivity 473 — CIoU control | 65.17% | 53.59% | 56.81% | 22.28% | 36 |
| Sensitivity 473 — CIoU-NWD | 65.85% | 59.62% | 60.33% | 24.10% | 59 |
| Delta | +0.68 pp | +6.03 pp | **+3.52 pp** | **+1.83 pp** | — |

The control's primary metrics exactly reproduce the prior anatomy-transfer result, supporting the shared initialization and downstream control setup. The NWD candidate passes the project's screening gate on both predeclared views: it improves AP50 and AP50–95 and raises recall rather than reducing it. This is the strongest controlled spacing method result from the current clean run matrix.

## Interpretation and limits

The NWD objective appears to improve both loose and stricter localization while recovering recall. This result supports continuing with the loss for a seed repeat, but it does not establish stable generalization yet. The full 477 validation and 473 sensitivity view have been used repeatedly during model development; neither is an independent clinical test. Patient independence is unverified. The 473 rows are a sensitivity analysis, not a second independent validation cohort. No latency or mobile-runtime result was measured.

The result is a project-specific empirical outcome, not a reproduction of NWD-RKA. The experiment changes the box regression term only: native Task-Aligned assignment remains in use. Cross-domain tiny-object papers motivate the method but do not predict its dental performance. Preserve the negative and positive arms, logs, configs and hashes after collection.

## Artifact verification - 23 November 2026

The following artifacts were downloaded from `hngphc73/ds-spacing-ciou-nwd-ablation`, version 2, into `.venv/work/kaggle/nwd_artifact_verify_v2/spacing_nwd/`. The SHA-256 values of both local checkpoint files exactly match the corresponding entries in the pinned `comparison.json`:

| Arm | Checkpoint SHA-256 | Local file |
|---|---|---|
| CIoU control | `9f2e23680d6c66995b6b754673dcac5adb9d6e44d12e05bf6cd67eed5c9328e9` | `ciou_control_best.pt` |
| CIoU-NWD | `1acdcde12363e3e36a3f9cdb601923e1c0b01c59d04fa47db24095162f419197` | `ciou_nwd_best.pt` |

The downloaded comparison file SHA-256 is `12a3272cc4476b197dc50f1aefcfde6bbd41e49841a5d51af10822358dcad725`; its locked manifest hash, epoch counts and full-cohort metrics match the values reported above. This verifies artifact identity, not independent generalization.

## Next steps

1. Continue the predeclared 16.67 external train-add-on comparison; do not replace its fixed validation.
2. If 16.67 completes, collect version-pinned logs and checkpoint hashes before deciding whether the context-crop ablation 16.70 should run.
3. Keep the NWD checkpoints and report as the current verified control/candidate; any seed repeat must use the same manifest and scale rule, and cannot tune the 477-image validation.

## Research references

- Wang et al., *A Normalized Gaussian Wasserstein Distance for Tiny Object Detection*: [paper](https://arxiv.org/abs/2110.13389), [SciSpace record](https://scispace.com/papers/a-normalized-gaussian-wasserstein-distance-for-tiny-object-4rshg778g0). The paper motivates a smoother similarity for tiny boxes; results are from AI-TOD, not dental imagery.
- Wang et al., *Detecting Tiny Objects in Aerial Images: A Normalized Wasserstein Distance and a New Benchmark*: [paper](https://arxiv.org/abs/2206.13996), [official NWD-RKA code](https://github.com/Chasel-Tsui/mmdet-aitod). Its ranking assignment is not implemented in this experiment.
- Zhang et al., *Confidence-driven Bounding Box Localization for Small Object Detection*: [paper](https://arxiv.org/abs/2303.01803), [SciSpace record](https://scispace.com/papers/confidence-driven-bounding-box-localization-for-small-object-3dkts2d4). This is a possible later alternative because the audit found weak AP75/ranking; it requires a more invasive head change and is not combined into the current run.

