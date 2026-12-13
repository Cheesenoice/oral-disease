# Experiment plan for tooth crowding and interdental spacing

**22 November 2026 · Two independent single-class detectors**

## Active execution checklist

1. Poll both Kaggle runs every 20 minutes. Crowding is `trihuynhviprovcl/ds-crowding-mosaic-ablation-20261122` v1. Spacing is `trihuynhviprovcl/ds-spacing-tile-training-20261122` v1. The earlier spacing run under `hngphc73` failed before training because the validation output directories were missing.
2. On error, inspect the traceback and available output first. Reuse verified checkpoints for evaluation-only failures. For a recoverable failure before training, fix the cause and submit a corrected version with the same split and comparison.
3. On completion, collect the summary, training histories and checkpoint hashes. Compare crowding on all 1,357 images and spacing on all 477 images. Record both AP measures, the matched deltas and the actual epoch counts in STATUS.
4. For crowding, advance the candidate to a seed repeat only when the screening rule below passes. For spacing, use the 16.52 results and prediction errors to decide whether cropping advances or the train-label audit takes priority. Run an eligible follow-up as soon as its evidence and a Kaggle slot are available.

| Finding | Next experiment | Primary development validation |
|---|---|---|
| Crowding | Compare ordinary full-frame training with training that preserves the whole dental arch by disabling mosaic. Both arms use YOLO26s and the same GigiKita + screened FIPDZ data. | 1,357 GigiKita images |
| Spacing | Collect 16.52 and compare training on full frames versus overlapping crops. A previous YOLO26s run with the four known train duplicates removed reached **52.64% AP50 / 22.40% AP50–95** after 27 epochs. Its historical overlap-affected counterpart scored about 59% AP50. [Recovered checkpoint report](SPACING_CLEAN_TRAIN_SENSITIVITY_2026-11-21.md) | 477 visible-alignment images |

## Crowding experiment and decision

Adding 267 screened FIPDZ training images with 451 boxes took YOLO26s from 68.75% / 31.33% to **69.76% / 32.76%** on the same full validation. The fixed 765-image quality subset scored 68.45% / 33.82%. Use the full set for model selection. Both numbers refer to source-defined crowding boxes. [Matched results and dataset hashes](CROWDING_FIPDZ_ADDON_DUAL_VALIDATION_2026-11-21.md)

**Hypothesis.** The relative positions of neighboring teeth help identify crowding. In a seeded sample of 48 training images, the 80 target boxes had median width 133 px at 640 px input. Several covered an arch segment. Mosaic can shrink those regions or cut off their neighbors. The proposed ablation asks whether preserving that context helps. The published DCC-Net work motivates preserving arch geometry through tooth masks and coordinates. Its endpoint was severity classification. [Training overlays and size distribution](crowding_train_review_2026-11-22/REPORT.md) · [DCC-Net](https://pmc.ncbi.nlm.nih.gov/articles/PMC12849715/)

| Step | Implementation |
|---|---|
| Check the hypothesis cheaply | Inspect the saved add-on training arguments and one seeded batch of transformed training overlays. Confirm the original recipe actually enabled mosaic and that examples show loss of adjacent tooth context. If mosaic was already disabled or the transforms preserve context throughout the sample, skip this experiment and retain the reference. |
| Train on Kaggle | One worker per T4. Restore the successful add-on recipe in both arms using its COCO initialization, 5,516 base + 267 screened training images, seed 42, 640 px input and 35 epochs. Arm A reproduces the saved augmentation settings. Arm B changes only mosaic probability to zero. Use the same checkpoint rule and save both effective configurations. |
| Evaluate | Run single-pass inference on complete images for both arms using the same pinned Ultralytics evaluator as the 69.76% reference. Record precision, recall, AP50 and AP50–95 on all 1,357 images and report the pre-existing quality subset separately. TTA reduced both AP metrics and fusion traded stricter localization for AP50 in earlier comparisons. [TTA](CROWDING_TTA_RESULTS_2026-11-22.md) · [Fusion](CROWDING_CURRENT_WBF_RESULTS_2026-11-22_V2.md) |
| Decide | Aim for at least 70% AP50 on full validation. Advance B to a seed repeat only if it also beats matched A by at least 1 percentage point AP50 and matches or improves A on AP50–95. Keep the existing checkpoint if the improvement fails to repeat. These thresholds govern this experiment. |

The crowding notebook can run independently of 16.52 when a separate GPU session is available. The following sections apply to **spacing**.

## Executive decision

Do not change validation membership to make the score look higher. The most defensible route to a real gain is:

1. Finish the already-running 16.52 experiment. It compares full-frame training with 320 px sliced training after removing four known train-side near-duplicate images. Keep the 477-image primary validation unchanged.
2. Audit image resolution and annotation consistency, then correct only objectively wrong **training** labels with a recorded review trail. Never delete difficult validation images or expand boxes only on validation.
3. If 16.52 does not help, test one substantial method block: a DINOv3-LoRA dental detector against a clean YOLO26s control. A dental benchmark supports trying it, but its gains are modest and its scores are not transferable guarantees.
4. If localization remains the dominant failure, test an NWD/GWD-style box objective as a separate experiment. Do not bolt the loss into YOLO26 without verifying that its assignment and loss implementation matches the paper.

The paper results show that 70-90% AP50 is possible under other standardized datasets and annotation protocols. They do **not** establish that 70-80% is achievable on this 512 px source. No reliable score promise is justified before the clean run and audit.

## What the experiments actually say

| Evidence | Primary result | Interpretation |
|---|---:|---|
| Historical YOLO26s spacing checkpoint | 59.02% mAP50 / 24.02% mAP50-95; its native TTA audit gives 59.38% / 23.90% | Highest observed spacing result, but the checkpoint trained on four known train/validation near-duplicate counterparts and the validation has been reused. Treat as exploratory, not a clean final result. |
| YOLO11s reference | 55.10% / 22.62% | Useful historical reference; evaluator/device differences mean future comparisons must be rerun with one common evaluator. |
| YOLOv8s-P2 at 960 px | 49.15% / 20.10%, versus matched standard 53.48% / 20.95% | P2 added recall but lost AP. Do not repeat a P2-only sweep. |
| SAHI inference | Full frame 51.74% / 21.16%; tiles 23.70% / 6.88%; hybrid 17.27% / 4.85% | Inference tiling hurt this dataset substantially. Do not assume a small-object paper transfers to intraoral photos. |
| TTA | Native 59.38% / 23.90%; TTA 58.68% / 23.48% | TTA lowered both AP metrics. Keep single-pass inference. |
| Crowding best | 69.76% / 32.76% | **Different label and dataset. It is not the spacing score.** |
| 16.52 sliced-training | Kaggle version 1 is currently RUNNING | No result exists yet. It trains matched full-frame and sliced-training arms on 15,030 cleaned train images / 8,223 boxes; validation is 477 images / 215 boxes. |

These are detection AP metrics, not “diagnostic accuracy.” mAP50–95 is much lower than mAP50, which signals that localization quality across stricter IoU thresholds needs attention. The 512 px export has a median spacing-box width of about 15 px. Source annotation rules and patient independence are not verified.

## Ranked causes and method choices

| Rank | Likely bottleneck | Evidence | Action |
|---:|---|---|---|
| 1 | Label/view mismatch and limited pixels | The current source has no matching clinical box guide; target boxes are tiny. Recent dental studies use standardized views and explicit box rules. | Audit train annotations and recover higher-resolution originals if they exist. Freeze one operational definition for the target box. |
| 2 | Small-object representation | 15 px median box width; ordinary resize can erase edge detail. P2, generic SAHI inference, and TTA already failed here. | Read 16.52 first. Slicing is useful only if the sliced-trained model improves under the same full validation and inference setup. |
| 3 | Validation reuse and known overlap | Four near-duplicate train/validation pairs were confirmed; historic best weights saw train counterparts. No patient IDs. | Use the 16.52 clean-train control as the new reference. Keep all 477 validation images; disclose reuse and remaining independence limits. |
| 4 | Backbone/domain gap | DinoDental (2026) directly studies DINOv3 on dental images and compares frozen, full tuning, and LoRA. | If crop training fails, run DINOv3-LoRA as a major architecture change, with a matched clean YOLO26s control. |
| 5 | Box regression/assignment sensitivity | Small boxes make IoU-based assignment/regression sensitive to slight coordinate errors. | NWD/GWD is a research-backed candidate, but it is an adaptation, not a guaranteed improvement. Run only after error analysis and a correct implementation audit. |

## Data and validation rules

### Keep the benchmark honest

- Primary validation remains the complete locked 477-image set. Do not create a “good validation” by selecting high-scoring or easy images.
- The predeclared 473-image known-pair sensitivity view is a sensitivity analysis, not a new independent test.
- Review validation labels only under a written rule and without looking at model predictions. Preserve original labels and report both original-label and corrected-label sensitivity metrics if a clear annotation error is verified.
- Label uncertainty as uncertain; do not silently turn missing annotations into negatives.
- Build a separate final holdout only by freezing group-aware IDs **before** the next final-model training. Retrain without those IDs, and open the holdout once after the method and metric are frozen. Patient independence remains unclaimed unless patient IDs are verified.
- Bootstrap confidence intervals by known image/duplicate groups where possible; these are not patient-level intervals.

### Focused audit to run before the next model block

1. Report original image dimensions, compression, blur, exposure, target box width/height/area, and source/view type.
2. Review a seeded train sample plus all train-side suspicious labels. Make corrections only where the source image and annotation rule make the error unambiguous.
3. Create overlays at full frame and 3x/5x zoom, with the source box and proposed corrected box side-by-side.
4. Record every correction, exclusion, reviewer, reason, and before/after hash. This is technical label QA, not clinical adjudication.
5. Do not alter the primary validation to improve the headline metric.

## Crop, zoom, and image handling

| Stage | Recommended operation | Guardrail |
|---|---|---|
| Source | Prefer original-resolution images over 512 px exports when legally available. | Upscaling a 512 px image enlarges pixels; it cannot recover missing detail. |
| Training crop | Use crops that retain the entire target plus neighboring tooth/context. Transform boxes exactly into crop coordinates. Keep the full-frame arm as the context control. | Never crop using validation/test ground-truth boxes. Do not let the target touch a crop edge. |
| Sliced training | 16.52 uses 320 px tiles with overlap and the same target IDs/recipe as the full-frame control. | Promote only if same-evaluator AP improves; tile inference is a separate speed/accuracy decision. |
| Augmentation | Mild rotation/flip and realistic brightness, white balance, JPEG, and slight blur perturbations, applied to training only. | Avoid aggressive perspective, mosaic, synthetic copy-paste, or color shifts that change tooth-gap appearance. |
| Validation/inference | Evaluate full-frame first. Evaluate matching tiles only as a predeclared arm; map boxes back to original coordinates and merge with a fixed NMS rule. | Prior SAHI/TTA results were negative. Do not select tiles/thresholds after repeatedly inspecting validation. |

## Research-backed next experiments

### Gate 1 — finish 16.52

Compare the full-frame control and sliced-trained model on the same 477 images, manifest, COCO evaluator, and checkpoint rule. Report full-frame inference and tile/hybrid inference separately. Include mAP50, mAP50–95, AP75, precision/recall, per-image errors, and latency. Do not promote a tile arm just because recall rises if AP or cost worsens.

### Gate 2 — one large model-method change

**Preferred candidate: DINOv3-LoRA detector.** DinoDental (2026) reports DINOv3-L LoRA box AP of 27.5 vs 26.7 frozen on AlphaDent, and 37.2 vs 32.9 frozen on DentalAI. That is evidence that LoRA is worth testing on dental images; it is not comparable to our one-class spacing mAP or a prediction of our score. Its public repository has no root license and lacks datasets/checkpoints, so use the paper as a method reference and implement with appropriately licensed components and official weights only. Preflight access, T4 memory, and a short smoke run before a full job.

Use the cleaned 16.52 train IDs and a YOLO26s control. Keep the fixed 477 validation and evaluator. Compare one declared DINOv3 scale/resolution and LoRA configuration; do not combine LoRA with new labels, new validation, and loss changes in the same run.

### Gate 3 — localization-focused alternative

If the error audit shows that boxes are found but poorly localized, implement one NWD/GWD-style regression/assignment comparison. NWD-RKA improved AP on the tiny aerial AI-TOD benchmark; those images are not dental photos. The method is a hypothesis for 15 px boxes, not evidence of an expected gain here. Keep evaluation as standard COCO mAP so the score remains comparable; document that training used a different objective. Verify the detector family’s assignment/loss compatibility before training.

### Optional paper-level method

If a lawful, view-compatible tooth-mask/keypoint dataset can be obtained, test a **tooth-anchored local-to-global pipeline**: (1) tooth masks/landmarks identify adjacent visible tooth pairs; (2) pair geometry proposes a bounded inter-tooth ROI with context; (3) a spacing detector predicts boxes in the ROI; (4) map boxes to the full frame and compare with YOLO26s. A 2026 smartphone-derived mandibular tooth dataset has masks and inter-tooth landmarks under CC BY 4.0, but has only 27 volunteers, no spacing boxes, and metadata without verified participant IDs. It may support anatomy pretraining, never negative spacing labels. Gate this branch on archive/split/view audit.

This is a testable project method, **not a claim of algorithmic novelty**. Before calling it a new paper contribution, complete a focused prior-art search and show the matched experiments, error analysis, and independent evaluation.

## Stop/go criteria and reporting target

Pre-register a candidate as promising only if it improves the same primary validation by at least **2 percentage points in mAP50 and 1 point in mAP50–95**, does not materially reduce recall, and the direction is stable on the predeclared sensitivity view. This is a screening threshold, not statistical significance. Repeat the selected candidate/control with at least three seeds or evaluate a newly frozen holdout before making a final claim.

Treat 70% mAP50 as an aspiration, not a deliverable; treat 80% as unsupported for this data until demonstrated. If the clean control falls below the historical leakage-affected score, report that honestly: it means the earlier headline was optimistic, not that the clean experiment failed.

## Execution handoff for the next coding agent

1. **Do not alter or republish the running Kaggle version.** Collect version 1 only after terminal status; verify manifest, checkpoint hashes, train counts, source-test flag, and both worker summaries.
2. Decide whether sliced training improves the full-frame control on the same evaluator. Keep whichever arm wins; preserve both.
3. Create only the next planned notebook after this result: a readable, cell-by-cell train-label/image-scale audit. No mobile or app work.
4. Then run DINOv3-LoRA and clean YOLO26s control as one matched method block, provided weights/license/access and GPU smoke checks pass.
5. Use NWD/GWD only if the error audit supports localization as the limiting error.
6. Never tune on a final holdout, never fabricate an easier validation headline, and retain negative experiments.

```mermaid
flowchart TD
  A[16.52 running: full frame vs sliced training] --> B{Same-evaluator AP gain?}
  B -->|Yes| C[Keep winning train/inference pair]
  B -->|No| D[Close slicing branch]
  C --> E[Blind image and train-label audit]
  D --> E
  E --> F{Image/label bottleneck found?}
  F -->|Yes| G[Correct train data with provenance; clean YOLO26s control]
  F -->|No| H[DINOv3-LoRA vs clean YOLO26s]
  G --> H
  H --> I{Localization errors dominate?}
  I -->|Yes| J[NWD/GWD matched loss experiment]
  I -->|No| K[Freeze candidate and evaluate once on new grouped holdout]
  J --> K
```

## Sources

1. Akyon et al. (2022), SAHI: [paper](https://arxiv.org/abs/2202.06934). Reported gains on VisDrone/xView; our dental SAHI test was negative.
2. Wang et al. (2021/2022), normalized Wasserstein distance for tiny boxes: [arXiv](https://arxiv.org/abs/2110.13389), [journal article](https://doi.org/10.1016/j.isprsjprs.2022.06.002). AI-TOD results are aerial-domain evidence only.
3. Tang et al. (2026), DinoDental: [paper](https://arxiv.org/abs/2603.28297), [method repository](https://github.com/tangkunszu/DinoDental). The repository's license and artifact availability must be checked before reuse.
4. Nebiaj et al. (2026), YOLOv11 on standardized intraoral views: [full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC12839579/). High AP50 is protocol-specific; its data are not the current public split.
5. Hatoum et al. (2025), upper-arch spacing/crowding measurement with YOLOv8 Pose: [paper record](https://www.researchsquare.com/article/rs-6898322/latest.pdf). This is measurement agreement, not box mAP.
6. MMD smartphone tooth masks/keypoints: [Scientific Data paper](https://www.nature.com/articles/s41597-026-08627-9). Anatomy pretraining candidate only; it does not annotate spacing boxes.
7. DCC-Net geometry pipeline: [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12849715/). Supports tooth ROI/centroid features; its classification F1 is not detector mAP.
8. Project evidence: `SPACING_TTA_RESULTS_2026-11-22.md`, `SPACING_P2_FULL_SPLIT_RESULTS_2026-11-22.md`, `SPACING_PAPER_RECIPE_RESULTS_2026-11-22.md`, `SPACING_CROWDING_RESEARCH_UPDATE_2026-11-22.md`, and the currently running Kaggle kernel `hngphc73/ds-spacing-sliced-training-20261122` v1.

