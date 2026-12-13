# IOP gap-box compatibility audit

## Question
Can the current 15 reviewed IOP-Compass gap boxes be merged into the frozen broad `gap_or_spacing` training labels without changing target semantics?

## Evidence

- Exact SHA-256 joined all **15,034** archive training images to the frozen manifest (manifest SHA-256 `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`).
- Compared **8,225** existing training gap boxes (class 6 in the source YOLO archive) with **15** single-reviewer draft IOP boxes marked `visible_midline_gap`. The uncertain contact-seam case was excluded.
- Existing boxes: median normalized width **0.0273** and height **0.0273** (at 512 px: 14.0 × 14.0 px).
- IOP draft boxes: median normalized width **0.0270** and height **0.1299** (at 512 px: 13.8 × 66.5 px).
- Median IOP box height is **4.7×** the current-label median, while widths are similar.

## Decision

Do **not** merge the current IOP box drafts directly into broad detector training: the vertical target geometry is materially inconsistent and the IOP boxes have only one AI reviewer. This does not prove either annotation policy is clinically correct; it shows that a direct merge would teach conflicting box shapes. Keep the 477-image validation and all existing labels locked.

The useful IOP supervision is the 11/21 tooth-instance masks. The next method candidate is tooth-mask supervised representation pretraining (or a separate tooth-localization model) followed by the existing spacing detector task. Before Kaggle GPU use, verify cross-source overlap and run a small local/Kaggle CPU transfer smoke proving which YOLO26s-seg weights transfer into YOLO26s-detect. Do not infer an mAP improvement from the paper or geometry summary.

Full machine-readable evidence: [JSON receipt](IOP_GAP_BOX_COMPATIBILITY_AUDIT_2026-11-23.json). The image-label example and underlying drafts remain under the ignored pilot/work folders; the source split membership of these drafts is unverified.
