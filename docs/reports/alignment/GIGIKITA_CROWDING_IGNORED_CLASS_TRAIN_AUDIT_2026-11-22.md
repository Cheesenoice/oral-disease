# GigiKita crowded-label filtering audit - 22 November 2026

## Question

Does reducing the seven-class GigiKita source to a one-class `crowded` detector suppress other annotated objects as background in the frozen training split, and could that be a major metric bottleneck?

## Method and split controls

- Audited only the exact 5,516 rows marked `train` in the prepared crowding manifest. No validation or test image/label contents were read from the source archive.
- Verified all 5,516 source image byte hashes against the frozen manifest and confirmed each source label's `crowded` box count.
- Read source class IDs from the archive `data.yaml`; class ID 2 is `crowded`.
- Parsed the source's two annotation encodings: 13,114 box rows and six polygon rows. Polygon overlaps were screened by their axis-aligned extents, a conservative candidate test that can overstate true polygon overlap.
- Reproducible command: `python src/scripts/audit_gigikita_crowding_ignored_classes.py`.

| Provenance | SHA-256 |
|---|---|
| Source ZIP | `3cfa9499e0fe563b487a4db6a357668da75068ea3726e1f384fc6dedf74049d3` |
| Frozen crowding manifest | `44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488` |

## Findings on train only

| Source class | Images with class | Annotation rows |
|---|---:|---:|
| Crowded | 2,224 | 4,165 |
| Caries | 895 | 2,296 |
| Gingivitis | 692 | 3,216 |
| Hypodontia | 771 | 1,540 |
| Open bite | 442 | 463 |
| Discoloration | 302 | 701 |
| Calculus | 193 | 739 |

All 4,165 `crowded` target annotations are box rows; the six polygon rows occur only in calculus and gingivitis. Only three crowded-positive images contain another annotated class: two co-occur with caries and one with calculus. Across these images, no target/non-target pair has overlapping axis-aligned extents. All 3,292 source-negative train images have at least one explicit non-crowding annotation; none has an empty label file. The source therefore supplies explicit target-negative examples under this one-class label policy, though this does not prove source-label completeness.

## Decision

The evidence weakens the specific hypothesis that dropping the other six classes creates a substantial number of overlapping background targets in the current training set. A seven-class auxiliary detector is therefore not the next high-priority method block for improving the one-class crowding metric. Keep the target-only model and data policy unchanged for now.

This is a source-label geometry audit, not a clinical review. It cannot establish that every source annotation is exhaustive or clinically correct. The negative label means “no `crowded` annotation in this export,” not clinically normal. No boxes, split members, or labels were modified.

Machine-readable output: [`gigikita_crowding_ignored_class_train_audit_2026-11-22.json`](gigikita_crowding_ignored_class_train_audit_2026-11-22.json).
