# Spacing Train-Only Empty-Label Triage

## Purpose

Check whether spacing-negative training images may contain visual spacing examples that are not annotated. This is a data-quality triage, not clinical adjudication, and does not alter labels or model inputs.

## Locked evidence

| Item | Verified value |
|---|---:|
| Frozen manifest SHA-256 | `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b` |
| Training images / positive images / boxes | 15,034 / 4,783 / 8,225 |
| Training images with no spacing boxes | 10,251 (68.2%) |
| Of those, images with malposition boxes | 2,266 |
| Images with no project target boxes | 7,985 |
| Fixed validation | 477 images; 150 positive images; 215 boxes |
| Reviewed sample | 48 train images, 48 distinct groups; 24 per negative stratum |

The 48-image sample was selected deterministically with seed `20261124` from (a) spacing-empty images with malposition boxes and (b) images empty for both project targets. No validation or test images were selected or reviewed.

## Source integrity checks

The archive container hash is `5ba4fc0888d5ef007e3ae826ca7bbd12c254e77ddf7cf66babe48d1d4597e2b6`, differing from an older workspace note. The review script therefore does not assume that the old archive checksum identifies the current ZIP. It verifies the frozen manifest hash, matches all 15,034 manifest train image bytes against the source `train/images` members, reads the source YAML class order (`gap_or_spacing` = class 6; `malposition_present` = class 8), and checks selected source target counts against the frozen manifest. Five exact-duplicate image groups exist in the source train archive; the reviewed sample contains one item per manifest group.

The source's original labels use different class IDs and bytes from the normalized manifest labels, so source label-file hashes are not compared with the normalized `label_sha256` column. The selected target counts are compared instead. This check is sufficient for rendering the selected target overlays, not a blanket claim that every source annotation is semantically correct.

## Visual triage

The panels show source annotations for spacing (red) and malposition (blue). Images remain at source aspect ratio; labels in the captions identify only the sampling stratum, sample ID, and train-only status.

![Train-only empty-label review, panel 1](spacing_train_empty_review_20261124/train_empty_review_01.jpg)

![Train-only empty-label review, panel 2](spacing_train_empty_review_20261124/train_empty_review_02.jpg)

![Train-only empty-label review, panel 3](spacing_train_empty_review_20261124/train_empty_review_03.jpg)

![Train-only empty-label review, panel 4](spacing_train_empty_review_20261124/train_empty_review_04.jpg)

At thumbnail scale, several images in both strata appear to show possible inter-tooth gaps while carrying no spacing box. Other images are rotated, blurry, distant, partially occluded, screenshots, or do not permit a reliable judgment. This is a signal to inspect training negatives more closely; it does **not** establish an omission rate, a clinical label, or a reason to edit the fixed validation. The unverified negative labels can plausibly contribute false-negative training gradients, but this causal claim requires a controlled ablation.

## Next controlled data experiment

Once the two running add-on experiments release the GPUs:

1. Keep YOLO26s + CIoU-NWD, its initialization, training schedule, and fixed 477/473 evaluation views unchanged.
2. Run model-assisted triage on spacing-empty **training** images only. Save a deterministic ranked review queue and prediction overlays; never treat model scores as labels.
3. Create a train-only review subset with explicit outcomes: confirmed visible spacing candidate, not visible, or uncertain. Preserve original labels and record every proposed correction separately.
4. Compare the unchanged baseline against a data-only correction arm. Either add only manually reviewed, high-agreement pseudo-boxes or exclude only explicitly unresolved negative images; do not mix these interventions in one run.
5. Promote a data arm only if both fixed evaluation views improve mAP50 and mAP50-95 without materially harming recall. Report original labels, reviewed examples, exclusions, and model-assisted additions separately.

No validation filtering, relabeling, threshold tuning on a camera-ready subgroup, or test access is authorized by this triage.

## Reproduction

```powershell
.\.venv\Scripts\python.exe src/scripts/generate_spacing_empty_train_review.py
```

The generated contact sheets, selection manifest, and executed summary are stored in `docs/reports/alignment/spacing_train_empty_review_20261124/`; the source archive and frozen manifest are unchanged.
