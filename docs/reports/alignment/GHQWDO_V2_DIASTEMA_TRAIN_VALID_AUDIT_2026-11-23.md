# AI WideTech Dental Disease v2 Audit - 23 November 2026

## Decision

Do not add this export to training as-is. It has useful diastema-positive material, but its train set mixes ordinary intraoral photographs with collages, screenshots, close-up crops and inconsistent annotation scope. The source validation has only 13 images with a diastema box, so it is too small to serve as a reliable model-selection set. Keep the project's fixed 477-image validation unchanged. A future train-only subset would need a documented visual-quality and box-scope review before use; this audit does not claim that its 572-image candidate manifest is clean or approved for training.

## Provenance and scope

| Item | Evidence |
|---|---|
| Source | [AI WideTech Dental Disease v2](https://universe.roboflow.com/ai-widetech-kpxhm/ghqwdo-glvhdvh/dataset/2) |
| License in archive metadata | CC BY 4.0 |
| Local archive | `data/raw/alignment_external/ghqwdo_glvhdvh_v2/original.zip` |
| Archive size | 59,130,549 bytes |
| SHA-256 | `5f4d9a6c974b6a43521119b1edd6f3c17cf67c24aa62e1eebb6c5b0b9b95521a` |
| Audit notebook | `notebooks/alignment/16_69_ghqwdo_v2_spacing_audit.ipynb` (executed locally) |
| Machine summary | `docs/reports/alignment/ghqwdo_v2_train_valid_audit/summary.json` |
| Source test | Not opened |

Only the source `train` and `valid` members were read. For overlap screening, only the 477 fixed project validation images were read from the published project archive; project train and test members were not inspected. The project's validation manifest SHA-256 was verified as `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`.

## Target support and archive integrity

| Split | Images / labels | Diastema boxes | Positive images |
|---|---:|---:|---:|
| Source train | 1,455 / 1,455 | 941 | 588 |
| Source validation | 49 / 49 | 18 | 13 |

All inspected images decoded; there were no missing/orphan label pairs, malformed YOLO rows or empty labels. The export contains five classes: `diastema`, `fractured`, `multiple tooth loss`, `tooth decay`, and `tooth loss`. The README describes resizing to 640×640 with black-edge padding and augmented variants including horizontal flip and brightness changes. The 49-image source validation remains only a small source diagnostic, not an independent final evaluation.

## Duplicate and split-leakage screen

The audit used exact image SHA-256 plus mirror-invariant perceptual hashing (pHash, candidate threshold Hamming distance ≤ 8), with pair galleries inspected visually. Filename prefixes were not treated as image identity: different source images can share a prefix, while transformed copies can have different generated filenames.

The export has 461 repeated filename-prefix groups in train; that count is a provenance clue only, not a count of independent cases or duplicate groups.

| Screen | Finding | Action |
|---|---:|---|
| Target-related near-duplicate pairs within source train | 12 | Grouped into content components |
| Components with inconsistent diastema box counts | 3 | Exclude the whole component from candidate manifest |
| Positive source-train images matching source validation | 5 pairs / 4 train components | Exclude those train components |
| Candidate positive train images matching project validation | 0 exact / 0 pHash≤8 | No candidate overlap found under this screen |
| Remaining deduplicated positive train candidates | 572 images / 917 boxes | Candidate only, not training-approved |

These are image-similarity checks, not proof of patient independence. The archive has no verified patient identifiers. The audit does not claim that every non-matching image is independent.

## Why the candidate is not approved yet

The audit's 12-image overlay gallery (`.venv/work/audit_ghqwdo/cell_18_gallery.png`) was supplemented by a coarse visual screen of all 572 candidates in 29 red-box contact sheets (`.venv/work/audit_ghqwdo/candidate_review/`). Many records combine multiple photos or views in one image, use screenshots/promotional material, or have heavy letterboxing and varied camera framing. Some single-view positive examples are present, but the export is not consistently single-view. In composites the target box often belongs to only one panel while the detector receives the full multi-panel canvas; this adds unrelated content and shrinks the visible target. The box scope is not evidently consistent with the project's visible-gap target in every case. This is sufficient to reject the export as-is, but not a per-image clinical adjudication. Merely removing duplicate images does not fix that label/domain mismatch.

The source's 13 positive validation images are insufficient to establish a dependable source metric. Do not select, filter or relabel the project's locked validation to improve reported scores. The source validation may be shown separately as a small diagnostic with its sample count stated.

## Reproducibility outputs

- Executed notebook: `notebooks/alignment/16_69_ghqwdo_v2_spacing_audit.ipynb`
- All inspected split rows and content hashes: `data/manifests/ghqwdo_v2_train_valid_manifest.csv`
- Conservative target-positive candidate list: `data/manifests/ghqwdo_v2_diastema_positive_train_candidates.csv`
- Pair evidence and summary: `docs/reports/alignment/ghqwdo_v2_train_valid_audit/`

The candidate manifest is a record for a possible future human quality review. It must not be mistaken for a curated or clinically validated training dataset. No Kaggle data upload or training was started from this archive.

## Next action

Wait for the already queued 16.67 matched add-on run, then decide whether a new experiment is justified. If this source is revisited, first create a train-only visual eligibility list with explicit image-layout and box-scope rules, preserve the locked validation, screen that subset for duplicates again, and compare it against the same baseline and schedule. Do not use validation performance to pick individual validation cases.
