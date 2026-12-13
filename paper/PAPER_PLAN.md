# DentalSelfie conference paper | supervisor decision plan

**Proposed English title:** Evaluating Scale-Calibrated Box Regression for Dental Spacing Detection in Intraoral Photographs

**Decision requested from the supervisor:** approve a focused experimental paper on spacing and decide whether the team can obtain an independently annotated evaluation cohort. The five-target DentalSelfie system motivates the question. Its detectors use different cohorts and endpoints, so a single overall accuracy would obscure the result. The high caries AP is a useful thesis result but offers a weaker paper narrative than the matched spacing experiment. A deployment paper would require measured handset performance.

## 1. What the evidence supports

The primary question is whether replacing half the native CIoU regression loss with normalized Wasserstein distance (NWD) improves localization and recall of visible gaps under the same detector, initialization, training data, seed and evaluator. A second question is whether the higher AP of a train-only external context-crop candidate justifies selecting it under the existing recall rule. The contribution is an application-specific controlled evaluation and documented selection decision. CIoU, NWD, and their broader use in detection have prior art.

| Primary validation, 477 images | Precision | Recall | AP50 | AP50–95 | Interpretation |
|---|---:|---:|---:|---:|---|
| Anatomy-initialized YOLO26s, native CIoU | 66.14 | 53.02 | 57.09 | 22.42 | Matched control, 36 epochs |
| Same initialization, 50/50 CIoU–NWD | 66.34 | 59.53 | 60.68 | 24.29 | +6.51 points recall and +3.59 points AP50, 59 epochs |
| External context-crop arm | 70.82 | 57.67 | 62.29 | 24.75 | Recall falls 1.86 points versus the reference, beyond the existing 1.5-point allowance |

All entries are percentages. The scale C = 17.7878 pixels came from 8,223 training boxes. Report its exact derivation from the code at the detector input resolution. On the nested 473-image sensitivity view the control and hybrid achieved 56.81 and 60.33 AP50. Both cohorts reuse development data. The context comparison changes both source exposure and crop presentation, so it cannot identify an isolated crop effect.

**Evidence ledger:** [paired Kaggle v2 and hashes](../docs/reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md), [context comparison and gate](../docs/reports/alignment/SPACING_CONTEXT_CROP_ABLATION_RESULTS_2026-11-24.md), [implementation 16.64](../notebooks/alignment/16_64_spacing_ciou_nwd_ablation.ipynb), [implementation 16.70](../notebooks/alignment/16_70_spacing_context_crop_ablation.ipynb), [thesis metric audit](../final_thesis_report/references/metric_audit.md). Use versioned results even if a newer Kaggle notebook exists.

## 2. Format and space allocation

The supervisor supplied conference-template-a4.docx and IEEE_mau_1.zip. The Word file is an A4 IEEE conference template with author/affiliation blocks. The ZIP contains IEEEtran_1.cls and def_hirota_1.tex, an example mathematical paper using IEEEtran conference mode. Before a future build, resolve the mismatch between the bundled class filename and the documentclass name in a working copy. Keep the originals intact. Follow the sample's sequence from definitions to method to numerical results. Use IEEE numbered citations, table captions above and figure captions below. The provisional six-page budget includes references; the selected venue's instructions govern the final length and anonymity.

| Section | Pages | Writing assignment |
|---|---:|---|
| Title, abstract, keywords, introduction | 1.0 | Define a visible gap, state the localization difficulty, question, principal paired result and cohort limitation. Confirm authorship with supervisor. |
| Related work and definitions | 0.7 | Distinguish RGB gap localization from orthodontic diagnosis, radiographs and image-level classification. Define AP and recall operating point. |
| Data and experimental methods | 1.5 | Source, region labels, split and overlap policy, data licenses, anatomy initialization, train-only scale, loss terms, matched settings, early stopping and selection gate. |
| Results | 1.3 | Primary paired result, secondary context comparison, nested sensitivity, qualitative errors. Link checkpoint and manifest hashes in reproducibility materials. |
| Discussion and conclusion | 0.7 | Narrow-box geometry, competing explanations, development-set reuse, selection bias and intended scope of the prototype. |
| References and availability | 0.8 | Verified primary literature, dataset versions, notebook versions, and artifact access. |

## 3. Figure and table storyboard

| Asset and placement | Inputs and construction | What a reader should learn |
|---|---|---|
| Fig. 1, methods, two columns | Left: one publishable annotated photograph and zoomed gap. Center: identical initialization and native/hybrid branches. Right: fixed evaluator on 477 images. Draw vector diagram from Mermaid; use synthetic tooth outlines if image rights are unclear. | Exactly where the loss changes and where validation is held fixed. |
| Fig. 2, results, one column | Plot paired AP50, AP50–95 and recall in percentage points from 16.64. Direct labels, common scale, no invented error bars. Put nested sensitivity in the caption or supplement. | Magnitude of gain and which endpoint changed most. |
| Fig. 3, results, two columns | Same field of view for control and hybrid, matching ground truth, score threshold and box legend. Choose examples by a recorded rule: recovered match, persistent miss, added false positive. Record image IDs and publication rights. | Where the aggregate gain helps and what failures persist. |
| Table I, methods | Source versions, train/validation units, positives, boxes, removed overlaps, provenance. Verify each count in manifest; mark patient grouping unknown where appropriate. | Readers can reconstruct the denominator. |
| Table II, results | Three primary rows from section 1, selected arm and recall gate. Put stopping epochs in a note and distinguish the two notebook comparisons. | Readers can reproduce selection even though the highest AP belongs to the crop arm. |

If space is tight, retain Table II and the qualitative panel and move the redundant AP plot to supplementary materials. Check diagrams at actual two-column print size and in grayscale.

## 4. Research and submission gates

1. Literature agent: retrieve primary CIoU and NWD papers, then search recent work using “intraoral photograph diastema bounding box”, “dental spacing object detection” and “normalized Wasserstein distance dental detection”. Record modality, annotation unit, split independence and metric before comparing. Verify DOI, authors, publication status, and whether a cited method already used the same loss combination. No cross-paper ranking without matching protocols.
2. Evidence agent: freeze run IDs, checkpoint hashes, geometry, stopping settings, confidence/NMS evaluator and thresholds. Check source-negative label policy and dataset/figure redistribution terms. Record the development history of the recall rule.
3. Highest-value new evidence if approved: repeat matched control/hybrid with at least three paired seeds, identical budgets and a fixed-epoch sensitivity check. Estimate paired AP/recall uncertainty by resampling shared evaluation groups and recomputing metrics from predictions. Document grouping limits. Never present an image-level interval as patient-level uncertainty.
4. Independently lock a legally usable cohort before evaluation, with documented annotation criteria, adjudication and overlap checks. Keep the existing held-out test sealed at this planning stage. If new data are unavailable, frame the work as a source-specific empirical study and prioritize an applied workshop or short-paper track. If crop causality becomes a claim, compare added original images versus crops of the same images with matched exposure.
5. PaperOrchestra workflow: supply a curated evidence packet to Outline and Literature Review, supervisor reviews the outline, Section Writing uses only approved claims, Plotting reads versioned result files, Reflection and the agent_review rubric challenge novelty, comparability and unsupported claims. Its bundled CVPR/ICLR templates are alternatives supplied by the framework; use the supervisor's IEEE template for this project. Do not pass personal photos or access tokens to writing services.
6. Venue fit: ATC has explicitly listed bio-imaging and biomedical signal processing. The cited 2026 edition has already taken place. Use it as a scope precedent and verify a future open CFP, paper type, deadlines, page limit, fees and anonymity before committing. No acceptance probability follows from template or historical scope. [Official ATC CFP](https://atc-conf.org/vbpl/call-for-papers-1)
7. Supervisor handoff: agree on the lead question, available extra evidence, authorship, and a target call. Only then draft the English manuscript, make figures and perform blind review and template QA.

**Review record:** An independent agent examined the local evidence. A separate read-only Codex CLI reviewer at medium reasoning effort assessed the paired-run excerpt. Both identified single-seed evidence and unequal stopping epochs as limits; paired uncertainty and independent validation are the highest priorities. PaperOrchestra was consulted through its README, method organization and autorater structure. This deliverable is the planning record.
