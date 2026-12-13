# Spacing data acquisition decision - 24 November 2026

## Decision

Do not add another Roboflow archive to the spacing training set yet. The local candidates with direct box labels have already been tested or audited and do not provide a cleaner, independent source. Keep the fixed 477-image primary and 473-image sensitivity evaluation views unchanged. Notebook 16.74 remains the active controlled method test.

## Evidence from local archives

| Candidate | Evidence | Decision |
|---|---|---|
| `teeth_gap_v1` | 119 train images / 216 boxes after the verified source split and duplicate handling; 57 visual groups. The all-data and screened-data controlled runs both reduced AP on both fixed views. The train-only visual review found mixed box scope, collages/screenshots and substantial unresolved cases. | Reject another run; retain reports and artifacts. |
| DentalMate v3 | Only 9 `spaced-teeth` boxes across 8 training images and no positive source-validation images. | Reject for this task. |
| OCCLSAL Orthodontic AI v3 | 1,419 mapped `Spacing`/`Midline diastema` boxes over 414 positive source-train images, but exact/source-lineage duplication leaves about 64 train groups and 16 validation groups after filtering. No candidate overlap with project validation was found; source test stayed unopened. | Do not expect it to raise the project metric as an add-on. Preserve as a small diagnostic source only. |
| GHQWDO v2 | Direct diastema boxes, but raw and screened train-only additions reduced both AP measures on both project views; the context-crop transform raised AP but missed its recall gate. | Not promoted; avoid repeating source-only or minor-filter variants. |

## Paper-backed leads

| Source | Relevance | Access / limitation | Next action |
|---|---|---|---|
| Nebiaj et al. (2026), 5,854 standardized intraoral photos and 15 malocclusion classes | Most directly aligned paper result; reports high AP for diastema and spacing under a standardized capture protocol. | The article says the dataset is available on reasonable request, not a public downloadable benchmark. A request draft already exists at `docs/reports/alignment/PAPER_DATA_ACCESS_REQUEST_DRAFT_NEBIAJ_2026-11-24.md`; it has not been sent. | Keep as the best exact-label access lead; do not claim a reproduction or access. |
| DCC-Net (2026), 2,604 intraoral photographs with five-level crowding categories including spacing | Useful evidence for tooth-ROI segmentation, crop extraction and crown-centroid processing; not spacing bounding boxes. | The article calls for establishing a larger public dataset; its images are not presented as an immediately downloadable public detection set. | Use only as a method reference, not as an acquired dataset. |
| MetaDent (2026), 60,669 dental images | Could support an unlabeled dental-domain adaptation experiment. | Hugging Face lists CC BY-NC 4.0 and 60,669 images (about 4.8 GB). The released rows expose image/source metadata but no target boxes or spacing labels; it is a weak, expensive lead for the current detector. | Defer download. Reconsider only if 16.74 passes and a small, overlap-screened clinical-image subset can be extracted for a predeclared teacher-student test. |

## Method candidate after 16.74

If 16.74 fails its promotion gate, the most substantive next test is **semi-supervised detection with two independent teacher views** on an audited, unlabeled clinical-photo subset. Gao et al. (ACM MM 2025) combine a hybrid-scale teacher, entropy-guided teacher, Dempster-Shafer pseudo-label fusion, and adaptive confidence thresholds; they report experiments on a dental disease set and two other small-object datasets. Adaptation to a single `gap_or_spacing` class would test whether confidence-aware, multi-view pseudo-labels help this small-box task. It is not a guaranteed gain or an exact reproduction, and the paper's dental score is not comparable to the project benchmark. Do not implement until the 16.74 smoke/full decision and an overlap-screened, licensed unlabeled pool are ready.

## Next executable sequence

1. Let the 16.74 two-GPU smoke finish; collect its version-pinned logs and artifacts on the existing 20-minute polling cadence. Smoke metrics are never promotion evidence.
2. Do not start a full run while `hngphc73` has less than the predeclared 10 GPU-hour budget. Current observed quota is insufficient; the next refresh is `2026-11-28T00:00:00Z`.
3. If the smoke passes, run the matched 16.74 full comparison after quota refresh. This is the next controlled method change, not a promised gain.
4. If 16.74 does not pass the promotion rule, do not repeat small source/filter variants. The next candidate is a paper-backed teacher-student experiment only after auditing accessible unlabeled clinical photos and duplicate overlap; keep it separate from the current 16.74 data and result.

## Integrity

- Project manifest SHA-256 remains `38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b`.
- Keep every validation image and box; report all predeclared views. Do not train, pseudo-label, calibrate, or filter using the project validation images.
- Keep source tests unopened. No source test labels or images contributed to candidate selection.
- Source-box compatibility and patient independence are not clinically verified. External-source results are not project validation metrics.

## References

- Nebiaj et al., *Multi-Class Malocclusion Detection on Standardized Intraoral Photographs Using YOLOv11* (2026): https://pmc.ncbi.nlm.nih.gov/articles/PMC12839579/
- Wang et al., *Dental Crowding Categorization Network (DCC-Net)* (2026): https://pmc.ncbi.nlm.nih.gov/articles/PMC12849715/
- Li et al., *MetaDent: Labeling Clinical Images for Vision-Language Models in Dentistry* (2026): https://arxiv.org/abs/2604.14866
- MetaDent public dataset card and license: https://huggingface.co/datasets/dengwenhui/MetaDent
- Gao et al., *Dual Teacher with Dempster-Shafer Guidance for Decision Making in Semi-Supervised Small Object Detection* (ACM MM 2025): https://doi.org/10.1145/3746027.3755530; public code: https://github.com/z316910/Dual-Teacher
- Local controlled data-addition reports: `SPACING_RAW_ADDON_ABLATION_RESULTS_2026-11-24.md`, `SPACING_SCREENED_ADDON_ABLATION_RESULTS_2026-11-24.md`, `SPACING_CONTEXT_CROP_ABLATION_RESULTS_2026-11-24.md`, and `DENTALMATE_V3_TRAIN_VALID_AUDIT_2026-11-23.md`.
