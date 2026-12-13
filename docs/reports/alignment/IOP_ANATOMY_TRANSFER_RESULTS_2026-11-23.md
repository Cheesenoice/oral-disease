# IOP Tooth-Anatomy Transfer: Spacing Results

**Kaggle run:** `hngphc73/ds-spacing-iop-anatomy-transfer`, version 2, COMPLETE  
**Evaluation:** fixed, reused development validation; no source test opened  
**Spacing manifest SHA-256:** `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`

## Question

Does supervised pretraining on IOP-Compass FDI 11/21 tooth masks provide a better representation for the existing spacing detector than ordinary COCO-pretrained YOLO26s?

## Matched setup

| Item | Control | Anatomy transfer |
|---|---|---|
| Detector | YOLO26s | YOLO26s |
| Initialization | Official COCO detector | YOLO26s-seg trained on IOP central-tooth masks; compatible representation weights transferred into a fresh detector |
| Spacing labels | Frozen train manifest, 15,030 images / 8,223 boxes | Same |
| Main evaluator | Fixed 477 images / 215 boxes | Same |
| Sensitivity evaluator | Predeclared 473 images / 213 boxes | Same |
| Completed spacing epochs | 26 | 36 |
| Best-checkpoint SHA-256 | `dc10e3081b5f84c57cc156b1a38407ccbea9afb5c7dcaf30317ca5cc590e8d52` | `c420f576ca30321ba3fde12a702a9aac3d296bd3d98fc34f5b32ab0933b754c9` |

Both arms used the same downstream data and evaluation pipeline. Early stopping selected different epochs, so this is a paired screening experiment with a different initialization, not an identical-epoch comparison. The transfer receipt verified 468/468 compatible representation tensors. No spacing labels were derived from IOP masks or the quarantined IOP draft gap boxes.

## Results

All metrics below are from the pinned `comparison.json`; downloaded checkpoint hashes were independently verified locally.

| Cohort / arm | Precision | Recall | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|
| Primary 477 — COCO control | 55.76% | 55.81% | 52.64% | 22.40% |
| Primary 477 — tooth-mask transfer | 66.14% | 53.02% | 57.09% | 22.42% |
| Delta | **+10.38 pp** | -2.79 pp | **+4.45 pp** | +0.02 pp |
| Sensitivity 473 — COCO control | 55.56% | 55.87% | 52.58% | 22.40% |
| Sensitivity 473 — tooth-mask transfer | 65.17% | 53.59% | 56.81% | 22.28% |
| Delta | **+9.62 pp** | -2.28 pp | **+4.23 pp** | -0.13 pp |

## Interpretation

Tooth-mask pretraining increased AP50 and precision on both predeclared views, with a small recall decrease. AP50–95 was essentially unchanged. This pattern suggests the transfer helps rank/filter detections at the looser IoU threshold, but does not improve stricter box localization. It is therefore **not promoted as an overall winner** under the existing rule requiring gains in both AP50 and AP50–95 without a material recall loss.

The result is useful evidence: central-tooth anatomy is transferable, but this implementation did not solve the tiny-box localization bottleneck. It does not establish clinical accuracy or external generalization. The 477-image validation has been reused during development; the 473-image view is a sensitivity analysis, not a fresh test. Patient independence is unverified. The IOP mask internal validation (102 images) is not an independent benchmark, and its score is not a spacing metric.

## Runtime and artifacts

- Both spacing workers completed without a training error; the earlier v1 failure occurred before either worker launched and is excluded.
- The IOP mask pretraining stage early-stopped after 9 epochs (best epoch 3). This short adaptation may partly explain the weak effect, but is not evidence that simply training longer will improve spacing metrics.
- Kaggle logs, `results.csv`, configs, transfer receipt, manifest, comparison JSON, and best checkpoints are collected under `.venv/work/kaggle/iop_anatomy_transfer/selective_output_v2/spacing_iop_transfer/`.
- No latency or phone performance was measured.

## Next decision

Do not repeat a minor schedule sweep. First produce a prediction-level audit for both checkpoints on the fixed 477 images: per-image false negatives/false positives, best IoU for each ground-truth box, predicted-vs-target width/height/center error, AP75, and blinded overlays sampled by a fixed rule. This determines whether the next major block should address missed gaps/recall or box localization. If localization is confirmed as the primary failure, test a carefully implemented localization/assignment change (for example NWD-style distance for tiny boxes) as a separately matched arm, with standard COCO metrics retained for reporting. NWD evidence comes from tiny aerial-object benchmarks and must be treated as a cross-domain hypothesis, not a promised dental gain.

### Prediction-level audit update (16.63 v1)

Both pinned checkpoints completed inference on the same 477 images on separate T4 devices. Under this audit's explicit COCO evaluator, control scored AP50 **52.82%**, AP75 **13.01%**, AP50–95 **22.33%**; anatomy transfer scored **57.43%**, **13.12%**, **22.61%**. These differ slightly from the training-time metrics in `comparison.json` because this diagnostic uses per-image prediction calls and a separate COCO-evaluation path; retain the training-time results as the primary run metrics and use these values only for the paired error diagnostic.

At the predeclared diagnostic point (confidence >=0.25 and IoU >=0.50, one-to-one assignment), control matched 113/215 targets and had 79 unmatched predictions; anatomy transfer matched 118/215 and had 71 unmatched predictions. At IoU >=0.75, the same thresholded predictions matched only 47 and 51 targets, respectively. With confidence >=0.001, the best-overlap audit found some prediction at IoU >=0.50 for 181 and 183 targets, but many of those predictions are low-confidence. This points to a combination of ranking/confidence quality and strict box localization, not merely a lack of candidate boxes. The qualitative gallery also shows low-resolution, varied-angle photos and numerous very small target boxes.

The inference timing logged by 16.63 is **not valid latency**: it used `perf_counter` without CUDA synchronization and must not be reported. The AP75 field is still a useful paired diagnostic under the same inference path, but the evaluator path discrepancy is recorded. Notebook output, per-image JSON/CSV, logs and galleries are under `.venv/work/kaggle/spacing_prediction_audit/output_v1/spacing_error_audit/`.

The next method candidate is a matched **CIoU + NWD regression-loss** comparison from a common tooth-anatomy initialization. Use training-only median spacing-box scale to set the NWD normalizer (about 17.5 px at 640 if the frozen 14 px median at 512 is verified), retain the standard task-aligned assignment/classification/L1 terms, and keep standard COCO AP as evaluation. This is an NWD-inspired regression ablation, not the full NWD-RKA paper reproduction. Require a GPU smoke and inspect loss-component magnitudes before full training; do not assume a metric gain.

## Sources

- [Normalized Wasserstein Distance for Tiny Object Detection](https://arxiv.org/abs/2110.13389) — motivates evaluating a scale-tolerant distance for small boxes; its reported gains are not dental evidence.
- [NWD-RKA paper](https://arxiv.org/abs/2206.13996) — combines NWD with ranking-based assignment on tiny aerial objects; transfer to YOLO26 and oral images requires implementation and ablation evidence.
- [Ultralytics YOLO26 model documentation](https://docs.ultralytics.com/models/yolo26) — current model-family behavior and configuration reference.

