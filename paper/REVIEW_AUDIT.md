# IEEE-style review and evidence audit

## Decision

**Overall 5/10** on the local PaperOrchestra AgentReview scale. Originality 2/4, technical quality 2/4, clarity 3/4, and significance 2/4. The Codex CLI review rated the incoming draft at this level. The revised manuscript is suitable for supervisor review. The evidence limitations that drive the publication score are still present: one seed, unequal stopping epochs, and repeated use of the validation cohort. The scores are an internal assessment.

The six-page revision adds a detailed operating-point analysis and a reproducibility record. Further length would be useful when it carries new experiments or a stronger literature comparison.

## Metric and claim checks

| Review issue | Verification and revision |
|---|---|
| Main ablation | Read the hash-verified Kaggle 16.64 v2 output. On 477 images native CIoU reports 66.14 / 53.02 / 57.09 / 22.42 and hybrid reports 66.34 / 59.53 / 60.68 / 24.29 for precision, recall, AP50 and AP50–95. Checked both additional 473-image rows directly against the same archived JSON. |
| Context-crop ablation | Checked the 16.70 v1 output and collection receipt. The 477-image crop arm reports 70.82 / 57.67 / 62.29 / 24.75. Recomputed deltas from unrounded JSON. AP50 increases 1.62 points and recall falls 1.86 points versus its project-only control. The project plan requires at least +1.0 point primary AP50, stable or better AP50–95 on both views, and at most a 1.5-point decrease in recall. |
| Control provenance | The 16.64 hybrid and 16.70 project-only control give identical metrics on both validation views. Their saved initialization files and checkpoint files have distinct SHA-256 hashes. Table II and Methods state this explicitly. Within each ablation its two arms share the recorded initialization. |
| Precision and recall | Inspected Ultralytics 8.4.183 metric implementation. Precision and recall are obtained at the confidence index maximizing the smoothed F1 curve. Figure 5 instead uses confidence 0.25 for both models. The displayed AP and recall should not be interpreted as a shared fixed-threshold comparison or as patient-level performance. |
| Cohort and training support | The records match 15,030 project training images, 8,223 target boxes, 477 primary validation images, 473 nested sensitivity images, 536 added crops and 662 added boxes. The primary split was used during development. Notebook 16.64 has 36/59 recorded epochs. Notebook 16.70 has 59/51. |
| Model behavior | Bounds in the discussion now emphasize observed outcomes for one run per arm. Narrow-target mechanisms remain hypotheses. The crop experiment changes training examples and presentation together. |
| Citations | Checked the standardized dental photography paper against DOI 10.3390/dj14010060, CIoU against the AAAI publication and DOI, and the NWD author list and revision against arXiv. The Okashas project publicly lists CC BY 4.0 and the class gap_or_spacing. The original archive metadata identifies version 1. Kaggle web pages could not be verified from the web fetch. Run identity and scores were checked against notebook code and versioned collected outputs. |

## Figure audit

Re-ran CPU inference with both SHA-256-verified 16.64 v2 checkpoints. Verified all 40 diagnostic image and label pairs against the frozen manifest. The original images came from the source validation directory of the ZIP. Both predictors used the non-end-to-end path, confidence 0.25, NMS IoU 0.70 and input size 640. The illustration uses match IoU ≥ 0.50. The same display crop is used in all three panels of each case.

| Case ID prefix | CIoU | CIoU–NWD | Best matching IoU |
|---|---|---|---:|
| 084a7b0b | No accepted prediction | Confidence 0.5916 | 0.8143 |
| 2703cc94 | Confidence 0.2640 | No accepted prediction | 0.7563 |
| 002079b2 | No accepted prediction | No accepted prediction | — |

The three cases illustrate different outcomes. Among the first 40 annotation-positive entries, 30 had one target and were eligible for the illustrated selection rule. In this restricted subset, both matched 16, hybrid alone matched three, control alone matched one, and both missed ten. These counts are not a population estimate. Box coordinates, confidence scores, crop bounds and hashes are in paired_examples_receipt.json. Figures 3 and 4 use the archived 36- and 59-row training CSVs. Figure 2 uses the primary comparison JSON via the same values as Table II.

## Work that would strengthen a submission

First repeat both loss arms using paired seeds and an equal-epoch evaluation chosen in advance. Report uncertainty and performance by box size. Next, evaluate both models with a fixed operating rule on an independently annotated cohort. These experiments address the principal reviewer objections. Confirm author order with the supervisor before external submission.
