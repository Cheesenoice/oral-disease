# Spacing NWD Regression Ablation

## Why this experiment now

The anatomy-transfer experiment raised AP50 and precision but did not materially change AP50–95. The prediction audit adds AP75 and fixed-threshold one-to-one matching: AP75 was only 13.01% for control and 13.12% for anatomy transfer, despite AP50 of 52.82% and 57.43%. At confidence >=0.25 and IoU >=0.50, the arms matched 113 vs 118 of 215 boxes. At IoU >=0.75 they matched 47 vs 51. This points toward score ranking and strict box placement as remaining bottlenecks. These are reused-validation diagnostics, not external performance evidence.

The audit timing is invalid because CUDA synchronization was omitted. Its AP also uses a separate per-image prediction/COCO path; retain the pinned training-time metrics as primary and use the audit only to diagnose error patterns.

## Literature method and scope

The original NWD work models each axis-aligned box as a 2D Gaussian and compares box centers and scales using normalized Wasserstein distance. It argues that a few-pixel shift creates an unstable IoU signal for tiny boxes and introduces a ranking-based assignment strategy (NWD-RKA) on AI-TOD aerial imagery. A separate ACCV 2024 small-scale detection paper describes an equal-weight CIoU/NWD regression blend. These findings motivate a dental-domain experiment, but their reported gains do not predict this project's score.

This project will test the smaller, more isolated adaptation:

```text
L_box = 0.5 * (1 - CIoU) + 0.5 * (1 - exp(-W2 / C))
W2² = (cx_p-cx_t)² + (cy_p-cy_t)² + 0.25 * ((w_p-w_t)² + (h_p-h_t)²)
```

The native YOLO26 Task-Aligned Assigner, class BCE, and L1 distance term remain unchanged. Therefore this is **CIoU-NWD regression**, not an NWD-RKA reproduction. The model still uses standard COCO AP50/AP75/AP50–95 for evaluation.

## Matched experiment

| Control | Candidate |
|---|---|
| YOLO26s with normal CIoU box loss | Same YOLO26s with a 50/50 CIoU-NWD box loss |
| Common init from COCO detector plus compatible IOP tooth-mask representation | Identical state |
| Same 15,030 train images / 8,223 boxes | Identical |
| Seed 42, 640 px, batch 16, AdamW, augmentations, 60 epoch cap, patience 10 | Identical |
| Fixed 477 validation and 473 sensitivity view | Identical |

The IOP mask-pretraining checkpoint is reused solely as a source of initialized weights; its internal development score is not an evaluation claim. The train-only duplicate exclusions remain fixed. No IOP gap boxes or source test labels enter this detector experiment.

## Scale normalizer

NWD's constant `C` is dataset- and scale-dependent. Notebook 16.64 computes it from only the 8,223 frozen spacing **training** boxes. For each image, normalized box width/height are converted to pixels after the same aspect-preserving resize-to-640 geometry used by the model; `C` is the median geometric-mean target size. Every positive-anchor box passed to the loss is converted from feature-grid coordinates back to input pixels using that anchor's stride. The validation labels do not contribute to `C`.

## Execution and decision

Notebook [16.64](../../../notebooks/alignment/16_64_spacing_ciou_nwd_ablation.ipynb) is a matched two-GPU run for `hngphc73`: one arm per T4. It pins manifests/checkpoints, verifies the shared transferred initialization, records the NWD scale and loss weight, uses an epoch-boundary safety guard, and exports full validation results/checkpoint hashes.

Promote the NWD candidate only if it improves both AP50 and AP50–95 over its paired control, the direction is stable on the predeclared 473-image sensitivity view, and recall does not materially decline. A positive result remains a development comparison on a reused cohort. Otherwise keep the simpler CIoU objective and preserve the negative result.

## Sources

1. Wang et al., *A Normalized Gaussian Wasserstein Distance for Tiny Object Detection*, 2021/2022: [paper](https://arxiv.org/abs/2110.13389), [official code](https://github.com/jwwangchn/NWD).
2. Wang et al., *Detecting Tiny Objects in Aerial Images: A Normalized Wasserstein Distance and a New Benchmark*, 2022: [paper](https://arxiv.org/abs/2206.13996), [official NWD-RKA repository](https://github.com/Chasel-Tsui/mmdet-aitod). The original assignment strategy is not transplanted in this ablation.
3. Li et al., *Spotlight on Small-scale Ship Detection*, ACCV 2024: [paper](https://openaccess.thecvf.com/content/ACCV2024/papers/Li_Spotlight_on_Small-scale_Ship_Detection_Empowering_YOLO_with_Advanced_Techniques_ACCV_2024_paper.pdf). The paper describes a CIoU/NWD mixture on a non-dental domain.
4. [Ultralytics YOLO26 documentation](https://docs.ultralytics.com/models/yolo26) and pinned implementation `ultralytics==8.4.183`.

