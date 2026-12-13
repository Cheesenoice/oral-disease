# Spacing Validation Design: Full-Set and Camera-Ready Views

## Decision

Keep the locked 477-image validation as the primary metric. Add a **secondary camera-ready subset** only after a blind image-quality review that never displays model predictions or scores. Report both; do not replace or pool the 477-image result with a hand-picked subset.

Because all 477 images have already been used repeatedly for development, any new quality subset carved from them is exploratory. It cannot become a fresh test set or support external-generalization claims.

## Why this is useful

The product demo asks for a user to take an anterior-tooth phone photo. The current validation mixes close and distant views, front and oblique angles, blur/lighting variation, screenshots, and multiple visible arch regions. A camera-ready subgroup can answer the narrower operational question: “How does the detector behave when a user follows the intended capture instructions?” It cannot answer the overall robustness question, so the full cohort remains primary.

## Cohorts and reporting

| Cohort | Membership rule | Use |
|---|---|---|
| Primary locked validation | All 477 existing rows; unchanged | Main continuity metric; report AP50, AP50–95, precision, recall and counts |
| Known-overlap sensitivity view | Existing predeclared 473 rows; unchanged | Sensitivity check only; not independent |
| Camera-ready subset | Every image meeting a written image-only capture rubric; reviewer sees images only, with labels/predictions hidden | Secondary, use-case-specific diagnostic; report exact denominator and positive/negative counts |
| Future untouched holdout | New source/images with matching annotation policy, no duplicates, frozen before model selection | Needed for independent final claim; unavailable at present |

Do not count the camera-ready subset twice or pool it with its parent 477 images. If new disjoint external images are acquired, report external metrics separately until source policy, overlap, class semantics and annotations are verified.

## Blind image-only rubric

Review each image without boxes, labels, confidence scores or model identity. Mark pass/fail/uncertain for each item:

1. At least four anterior teeth are visible.
2. The central incisor region is in frame and not covered by lips, fingers, braces glare or screenshot UI.
3. Focus is sufficient to distinguish adjacent tooth edges in the central region.
4. Exposure is sufficient to see the inter-tooth boundary; no severe blur, motion smear or clipping.
5. The image is close enough for the teeth to occupy a meaningful region of the frame.

Pass only when all mandatory visibility/focus conditions pass; keep uncertain cases out of this secondary cohort and list them separately. Do not use whether a gap is present, whether the model predicted correctly, or the resulting metric as a selection criterion. Preserve the image IDs, reviewer decisions, reason codes, rubric version and manifest hash.

## Guardrails for metric integrity

- The full 477 validation and its labels remain byte-for-byte fixed.
- Never optimize the rubric after seeing candidate model predictions or subgroup scores.
- Since historic model results on the 477 are already known, clearly mark the cohort as **post-hoc exploratory subgroup analysis** even though the visual review is prediction-blind.
- Always report the primary full-477 result first. Never present the camera-ready subset as “the model's validation score.”
- No label edits are allowed in this image-quality pass. A separate blinded label QA would need a written annotation policy, independent review, original/corrected sensitivity reporting and provenance.
- Do not combine internal IOP source validation/test images or their scores; their source partitions are invalid for this project after earlier exposure, and they have no compatible spacing boxes.

## Next executable action

After the running CIoU-NWD experiment reaches terminal status, create a CPU-only review atlas from the exact 477 manifest: one image per tile, no annotations or model outputs, split into fixed pages with opaque sample IDs. Freeze this rubric before review, then create a CSV of image-only pass/fail/uncertain decisions. Evaluate all candidate checkpoints on the resulting subset using one pinned inference/evaluator path and publish full and subgroup metrics side by side. Keep any subgroup comparison exploratory and do not alter the training/evaluation lock.

