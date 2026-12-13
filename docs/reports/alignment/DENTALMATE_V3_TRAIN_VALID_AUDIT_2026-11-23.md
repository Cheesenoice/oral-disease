# DentalMate v3 Train/Validation Audit - 23 November 2026

## Decision

Do not use DentalMate v3 for a spacing/diastema experiment. Its `spaced-teeth` class has only 9 boxes across 8 training images and no positive validation examples. It cannot support a meaningful spacing validation score, and its label scope is not confirmed equivalent to the project's `gap_or_spacing` definition. The archive is retained for provenance; source test contents were not opened.

## Source and reproducibility

| Item | Evidence |
|---|---|
| Source | [Roboflow DentalMate v3](https://universe.roboflow.com/dentalmate6v/dentalmate-dataset/dataset/3) |
| License stated in archive metadata | CC BY 4.0 |
| Local archive | `data/raw/alignment_external/dentalmate_v3/original.zip` |
| Archive size | 133,254,530 bytes |
| SHA-256 | `f43277174a60be6b8bc578c6c5d31a09fe4860997f62b529f6cd7bc2063f8344` |
| Notebook | `notebooks/alignment/16_68_dentalmate_v3_train_valid_audit.ipynb` |
| Train/validation manifest | `data/manifests/dentalmate_v3_train_valid_manifest.csv` |
| Machine-readable summary | `docs/reports/alignment/dentalmate_v3_train_valid_audit/summary.json` |

The executed audit reads train and validation members only. It validates image/label pairing and YOLO rows, counts classes, checks exact duplicates within and across those two splits, and displays target-centered examples. It does not inspect test image or label payloads and does not use test data for any decision.

## Audit findings

| Split | Images | Label files | Positive images | Empty labels | Boxes |
|---|---:|---:|---:|---:|---:|
| Train | 2,427 | 2,427 | 309 | 2,118 | 1,074 |
| Validation | 699 | 699 | 90 | 609 | 317 |

No missing/orphan label files or malformed YOLO rows were found in the inspected splits. Exact duplicate groups: 0 within train, 0 within validation, and 0 shared train-validation hashes. This is only an exact-byte duplicate check, not patient independence or near-duplicate proof.

| Class | Train boxes | Train positive images | Validation boxes | Validation positive images |
|---|---:|---:|---:|---:|
| caries | 762 | 235 | 231 | 68 |
| fractured-teeth | 1 | 1 | 0 | 0 |
| gingivitis | 257 | 90 | 78 | 26 |
| misaligned-teeth | 12 | 10 | 2 | 2 |
| multiple-tooth-loss | 14 | 12 | 3 | 2 |
| single-teeth-loss | 19 | 16 | 3 | 3 |
| spaced-teeth | **9** | **8** | **0** | **0** |

## Interpretation and next action

Although the overall archive is large, most images are empty for detection and the target spacing class is extremely sparse. The eight positive train images also show heterogeneous box extent; a broad box does not automatically mean an annotation is wrong, but the label definition would need review before reuse. Repeating or oversampling these images would not create independent target examples or a valid validation cohort.

Keep the already fixed project validation unchanged. Continue with the active 16.67 matched add-on experiment and search for a separate source with enough spacing-positive images and a usable target validation split. Any new source must be overlap-screened against the frozen project validation before train-only additions; do not select a validation set because it yields a higher metric.
