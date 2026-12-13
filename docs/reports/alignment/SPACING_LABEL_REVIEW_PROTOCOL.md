# Review of spacing annotations

The geometry audit found valid coordinates and no duplicate target rows. It also found 4,305 of 8,225 targets narrower than 15 source pixels. A zoomed training gallery shows tight gaps, ambiguous tooth edges and views where the neighboring teeth are hard to distinguish. Box geometry alone cannot confirm the label.

| Step | Operational rule |
|---|---|
| Sample | Use the existing 48 training images for rubric calibration. For a subsequent prevalence estimate, select a new seeded group-distinct sample without model confidence. Include target-negative train images to check for omitted boxes. |
| Review | Inspect the 512 px frame and a magnified neighborhood together. Record whether both neighboring teeth belong to the same arch and are visible, whether an opening between them is discernible, and whether the source box encloses that opening. |
| Resolve | Record keep, clear placement error, ambiguous, or possible missing target. Retain original coordinates, reviewer and reason. A second reviewer adjudicates ambiguous or missing targets before generating any training-label revision. |
| Compare | If corrections materially affect the available training set, compare the corrected version with the full-frame 16.52 control in a matched rerun. Use the same 477 development images and compare AP50, AP50–95 and timing. |

The initial observations are qualitative. The inspected gallery and geometry audit do not establish an annotation error rate or authorize automatic box edits. [Train gallery and provenance](spacing_train_review_2026-11-22/REPORT.md) · [Geometry counts](spacing_train_geometry_audit.json)
