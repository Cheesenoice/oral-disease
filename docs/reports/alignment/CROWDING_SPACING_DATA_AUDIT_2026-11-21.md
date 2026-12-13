# Crowd­ing / spacing data audit and metric policy — 21 November 2026

## Decision

Keep the existing locked validation as the primary development benchmark. Do not select, relabel, or remove validation images based on model predictions to reach a target score. A quality-filtered subset may be reported as a separate **clean-image diagnostic**, alongside the full benchmark, but it is reused development data and is not an independent test.

The requested 70–80 target is an aspiration, not a result or a promise. The current evidence does not support claiming that range.

## Candidate data reviewed

| Source | Available split inspected | Crowding/spacing evidence | Decision |
|---|---:|---|---|
| Current visible-alignment source | 15,034 train / 477 validation images (11-class source; target filtered for evaluation) | Locked source validation; 215 gap/spacing boxes among 477 images | Keep as primary fixed benchmark |
| Crowded Teeth FIPDZ (Roboflow) | Train 801 / validation 147; source test was not opened | 1,332 / 231 crowding boxes; every inspected split image is positive. Boxes vary in granularity (tooth, group, or broad region); no verified patient IDs or independently verified negative images | Do not merge as if label schema were equivalent. Retain as a possible training-only augmentation after annotation harmonization |
| Dental App v8 | Train 117 / validation 30 | Mixed labels; only 97 train spacing/diastema boxes and 7 validation boxes | Too small and mixed for a primary benchmark |
| Teeth Gap v1 | Train 249 / validation 45 | 213 / 38 “spaced” boxes; semantics/provenance unverified | Small, positive/negative mix not sufficient to replace the primary benchmark |
| Discoloration and 6 Cases | Train 5,559 / validation 1,584 | 4,045 / 1,239 crowd boxes; likely related to the existing GigiKita source family | Not an independent source without overlap/provenance verification |

## Duplicate and label audit limits

- Exact-byte hashing covered 24,043 train/validation images from the main archive and four local candidate archives; 24,037 unique byte hashes were found.
- Six exact duplicate groups were found; all were within one source's train partition. No exact duplicate crossed a checked train/validation boundary or source boundary.
- This is not a perceptual near-duplicate audit and does not establish patient independence.
- Random visual samples from FIPDZ showed inconsistent box scope. The review is a screening step, not expert relabeling or clinical adjudication.
- Candidate source test partitions were not opened for scoring or model selection.

## Existing crowding model: qualitative validation screen

Reviewed the saved YOLO11m validation-label and prediction sheets for the first three validation batches (`val_batch0` through `val_batch2`). This is a qualitative spot-check, not a sampled error-rate estimate or relabeling. In the visible examples, the detector sometimes emits multiple nearby boxes where the reference has one broader region, and predictions sometimes appear shifted relative to the labeled region. Some images with visibly irregular teeth have no crowding box; without an orthodontic reviewer and an explicit task definition, these are **uncertain annotations**, not confirmed false negatives. These examples reinforce that localization policy and annotation coverage may cap mAP; they do not justify editing validation labels after seeing predictions.

Evidence sheets: `data/runs/alignment_gigikita_crowding_yolo11m_v1/val_batch0_labels.jpg`, `val_batch0_pred.jpg`, through `val_batch2_labels.jpg` and `val_batch2_pred.jpg`.

## Metric reporting rule

Report (1) the full fixed validation metric as the primary result and (2) the predeclared quality-filtered subset as a secondary clean-condition diagnostic. The latter currently contains 765 reused development images (305 positive, 460 negative), selected using image-quality criteria rather than model predictions; its selection hash is `4b722db70ca898369a175564d9936af31bfad37e09e6623468fa8ae6bc99613e`. It is not independent and must not be presented as an unbiased test or substituted for the full validation score.

## Current spacing retrain result

Kaggle version 1 trained 26/60 epochs and failed only in its final reporting cell because it referenced the wrong run-directory name. The checkpoint was recovered and re-evaluated locally against the exact locked 477-image source validation (215 target boxes; test unopened):

| Model/checkpoint | Precision | Recall | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|
| YOLO26s clean-train retrain, selected best checkpoint (epoch 16) | 55.76% | 55.81% | 52.64% | 22.40% |
| YOLO11s prior reference, same evaluator/split | 65.48% | 53.49% | 55.10% | 22.62% |
| Earlier YOLO26s specialist, same evaluator/split (train overlap existed) | 69.17% | 54.26% | 59.96% | 24.03% |

The clean retrain did not improve the reference. The old specialist used overlapping training images and is not a fair clean-training comparison. Full evaluation evidence: `.venv/work/kaggle/spacing_retrain_validation_repro/evaluation.json`; recovered Kaggle files: `data/runs/spacing_clean_retrain_2026-11-21_raw/`.
+
## FIPDZ source-split metric and overlap correction

A local evaluation of the existing GigiKita-trained YOLO11m checkpoint on all 147 FIPDZ source-validation images produced P 69.12%, R 64.94%, mAP50 72.57%, and mAP50-95 39.97% (231 reference boxes). This is a descriptive score on the source's own validation export, **not independent external validation**: the duplicate-candidate refinement manifest flags 78/147 FIPDZ validation images against GigiKita training images with equal dHash and strong SIFT-match status. These are candidates rather than individually proven patient duplicates, but they are enough to invalidate an independence claim. The set is also all-positive and has a different, visually inconsistent box scope. Do not claim the 72.57% as the model's generalization metric, use it as a clean validation, or select checkpoints based on it. Exact output and hashes: `crowding_fipdz_source_validation.json`; reproducible evaluator: `src/scripts/evaluate_crowding_fipdz_source_validation.py`.

After excluding those 78 flagged images, the remaining 69 images / 112 boxes scored P 68.91%, R 61.36%, mAP50 71.93%, and mAP50-95 40.45%. This subset is post-hoc and exploratory because it was constructed after the full source-split evaluation; it is still positive-only, has no patient IDs, and inherits the annotation/domain limitations. Its fixed membership is recorded in [fipdz_overlap_screened_valid_manifest.csv](fipdz_overlap_screened_valid_manifest.csv), SHA-256 `77aaec447dea6e502617c36c4b5548a581af2fd6e3ddfec73199ee0dd24415e4`. Do not use it as a final test or select a model on this score.

The cross-source dedup audit also flags 128 FIPDZ train images against the main GigiKita validation and 407 FIPDZ train images against GigiKita train (3 images appear in both groups). A conservative source-level exclusion would leave 269/801 FIPDZ train images and 454/1,332 boxes before any box-policy review. Thus FIPDZ has little clean, non-overlapping added training volume for the fixed main validation; do not merge it wholesale. Source evidence: `docs/reports/alignment/external_candidates_2026-11-18/dhash_candidate_pair_refinement.csv`.

## OMNI literature/data lead (not adopted)

The official OMNI paper/repository describes 4,166 multi-view RGB oral photographs from 384 people, COCO-format tooth boxes, expert-reviewed labels and five standardized views. Its `TM` label combines crowding, spacing and other tooth misalignment rather than providing our separate event-level classes; the paper reports only 147 TM examples and GraphTeethNet TM AP50 51.81%. It is therefore a possible tooth-localization/relational-method reference, not a ready-to-merge high-score source for our two event detectors. Acquisition uses a Canon DSLR, retractor and mirror in a clinic, so the domain is also more controlled than casual phone captures. The official repository links to a Google Drive archive, but the GitHub repository metadata has no declared license. Do not publish or add it to Kaggle until reuse terms are clear. Sources: [official OMNI paper](https://arxiv.org/abs/2505.15637), [official repository and dataset link](https://github.com/RoundFaceJ/OMNI).


## Next executable action

Collect the active crowding paper-recipe checkpoint and logs, then evaluate on the unchanged 1,357-image GigiKita validation. Keep the 765-image quality subset secondary and the FIPDZ 72.57% diagnostic explicitly overlap-contaminated. Do not merge FIPDZ wholesale: any further use requires excluding its cross-split candidate groups and reviewing its box policy; conservative dedup leaves only 269 training photos. OMNI is not adopted until reuse terms and the label-mapping gap are resolved.

## Related research

The literature synthesis with citation markers and complete reference list is saved separately at [CROWDING_SPACING_METHOD_RESEARCH_2026-11-21.md](CROWDING_SPACING_METHOD_RESEARCH_2026-11-21.md). It distinguishes bounding-box detection from image-level severity classification and tooth-geometry measurement; headline scores across those task types are not comparable.



## FIPDZ training-only add-on preparation

A new conservative package retains 267 positive FIPDZ training images / 451 boxes after excluding 532 cross-source near-duplicate candidates and two near-whole-frame boxes (>55% normalized area). No source validation/test image or label contents were used. The add-on's box-area median/90th percentile (6.69%/12.14%) overlaps the GigiKita multi-label `crowded` source distribution (4.72%/8.94%), though box scope still varies and is not clinically adjudicated. Full workflow and hashes: [FIPDZ training add-on audit](CROWDING_FIPDZ_TRAIN_ADDON_AUDIT_2026-11-21.md). Use only alongside the main training set; keep the full fixed GigiKita validation unchanged.
