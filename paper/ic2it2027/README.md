# IC2IT 2027 submission brief

Verified 30 November 2026. The manuscript for supervisor review is [Spacing_IC2IT.pdf](Spacing_IC2IT.pdf). Its editable source is [Spacing_IC2IT.tex](Spacing_IC2IT.tex). The review PDF has nine A4 pages including figures and references, a 171-word abstract, five figures, four numbered equations, two tables and twenty references.

## Conference requirements

| Item | Published requirement |
|---|---|
| Event | 23rd International Conference on Computing and Information Technology, KMUTNB, Bangkok, 13–14 May 2027 |
| Review manuscript | English, at most ten A4 pages, Springer conference format, 150–250-word abstract, author names and affiliations omitted |
| Originality | The organizers require work that has not previously been published or presented elsewhere. Authors should confirm their own publication and presentation history. |
| Submission | 30 November 2026 via EasyChair. The public call gives the day only. Check the live system for the closing time. |
| Decision and final copy | 20 December 2026 and 6 January 2027 respectively |
| Review and proceedings | At least three reviewers. The announced proceedings series is Springer Lecture Notes in Networks and Systems. |

[Official instructions](https://ic2it.org/home-2027/) · [Dated call](https://ic2it.org/wp-content/uploads/2026/10/IC2IT2027-submission-link.pdf) · [EasyChair](https://easychair.org/conferences/?conf=ic2it2027)

## Fit and editorial decision

Select *Image & Video Processing* as the primary area, with *Data Science & Machine Learning* as a secondary choice if available. The paper studies localization, scale and model selection on photographic data. The 2025 program included an empirical study of fundus image enhancement. This establishes a precedent for applied medical image processing within the conference. The published program and prior volumes do not establish the acceptance probability of this manuscript. [2025 program](https://ic2it.org/wp-content/uploads/2025/04/Program_IC2IT2025_WebSite_23042025.pdf) · [2026 proceedings](https://link.springer.com/book/10.1007/978-3-032-28048-0)

The reusable contribution is a scale-calibrated regression comparison for a detector whose median validation target is roughly 16 pixels wide. Readers can derive the distance scale from their training boxes, hold initialization and assignment fixed, compare the two losses on the same images, inspect matched disagreements, and use a recall allowance when deciding whether to retain a higher-AP model. NWD and CIoU are established methods. The dental application and the comparison supply the evidence here.

| Likely reviewer question | What the paper can support |
|---|---|
| Could longer training explain the improvement? | At the last common epoch (36), the AP50 advantage persists while the recall advantage reverses. The saved-checkpoint result describes a single paired run. |
| Did context cropping help? | The extension improved AP but crossed the allowed recall loss. It changed both source and framing. Testing the external originals and their crops as separate arms would isolate framing. |
| Is the detector clinically validated? | All headline figures come from a reused source validation set. The second view is nested. Neither patient independence nor source negative-label completeness is verified. |
| What additional evidence would matter most? | For the method claim, repeat the fixed-epoch comparison across paired seeds. For transfer to another clinic, evaluate locked checkpoints on an independently annotated cohort with patient grouping. Neither experiment has been performed for this paper. |

## Supervisor revisions

| Feedback | Location and change |
|---|---|
| Write and explain the equations | Section 3.1, Eqs. 1–4. Coordinates, enclosing diagonal, stride conversion, training-derived scale, foreground weighting and mixing coefficient are defined. Figure 3 works through a four-pixel shift. |
| Show the overall model | Figure 2 distinguishes the forward path, anatomy initialization and training loss. Section 2.2 explains what changes across arms. |
| Describe the data | Section 2 and Table 1 distinguish original, overlap-screened, crop-extended and validation inputs. Figure 1 uses empirical annotation widths. |
| Add and analyze images | Figures 1–5 each have an interpretation in the text. Figure 4 compares both AP and recall at the shared epoch. |
| Reduce the dental panel | Figure 5 occupies 72% of the text width. A hybrid-only match, a control-only match and a shared miss have individual interpretations. |
| Shorten Discussion | Two paragraphs identify the supported comparison, likely confounding and most informative follow-up. |
| Add references | The eighteen sources cover clinical label definitions, mask and landmark endpoints, tooth-mask provenance, YOLO26, tiny-object methods and the prior 50:50 loss combination. Anonymous review omits personal Kaggle links. |

## Final IC2IT-style review

**Editorial assessment.** Suitable for supervisor review as a controlled applied computer-vision study. The most credible result is the positive direction of the AP50 difference at the selected checkpoints and at the last common epoch. The effect size and recall advantage still need paired seed repeats and an independent cohort before generalizing. A reviewer seeking a new loss function could reasonably question novelty. The Introduction now credits Chen et al. for the equal-weight hybrid and specifies the dental evaluation question.

**Recovery of earlier literature.** The project records earlier SciSpace leads in the [spacing research update](../../docs/reports/alignment/SPACING_CROWDING_RESEARCH_UPDATE_2026-11-22.md), the [published NWD experiment](../../docs/reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md), the [noisy-label follow-up](../../docs/reports/alignment/SPACING_NOISY_LABEL_FOLLOWUP_NOTE_2026-11-23.md) and the [sliced-inference note](../../docs/reports/alignment/SPACING_SLICED_INFERENCE_RESEARCH_2026-11-20.md). We selected sources with a specific role in this experiment. Dental mask Dice scores and landmark errors do not enter the box-AP results table.

| Recovered or added source | Editorial use |
|---|---|
| [Nebiaj et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC12839579/), [Zhang et al.](https://pubmed.ncbi.nlm.nih.gov/42753855/) | Distinguish neighboring-tooth boxes, pixel-level embrasure masks and source gap boxes. SciSpace also retrieved the [Zhang study](https://scispace.com/papers/deep-learning-based-automated-detection-and-geometric-dkdtawuvjtwb). |
| [Xu et al.](https://doi.org/10.1016/j.isprsjprs.2022.06.002), [Sun et al.](https://openaccess.thecvf.com/content/ICCV2025/html/Sun_Uncertainty-Aware_Gradient_Stabilization_for_Small_Object_Detection_ICCV_2025_paper.html), [Akyon et al.](https://arxiv.org/abs/2202.06934) | Distinguish assignment, gradient stabilization and slicing from the recorded regression-only intervention. The bibliography uses the published authors for Xu and Sun. |
| [Chen et al., Eq. 17](https://doi.org/10.3390/drones10080624) | Primary precedent for an equal-weight loss and calibration from training objects. The clinical cohort, box geometry and matched checkpoint analysis are the contribution here. |
| [YOLO26](https://arxiv.org/abs/2606.03748), [COCO](https://arxiv.org/abs/1405.0312), [IOP-Compass and its two associated source papers](https://ditto.ing.unimore.it/iop-compass/) | Attribute detector and pretraining resources. Only the incisor masks entered the anatomy pretraining stage. |

**Verification.** Recomputed all 24 table values from the archived Kaggle outputs and checked six epoch-36 values in the two CSV histories. Reviewed both experiment notebooks and the pinned implementation against Eqs. 1–4. The final Eq. 4 defines the per-candidate weight and the normalization floor. Independently recalculated the 16 shared matches, three hybrid-only matches, one CIoU-only match and ten shared misses among 30 single-target examples. Confirmed the image hashes and recomputed the IoUs and confidence scores shown in the Fig. 5 narrative. All 18 bibliography entries are cited. All nine final pages were rendered for inspection. Tables use normal body size, the detector figure precedes the loss section, and Fig. 5 occupies 72% of the text width. The archived results were reused without additional training or test access.

## Reproduction

From the repository root, run the following in PowerShell. The first two commands require the original local evidence cache. The prebuilt figures are included, so typesetting alone only needs the last command. The conference class and companion styles are from the supplied LaTexPackage.zip.

~~~powershell
.venv/Scripts/python.exe paper/verify_evidence.py
.venv/Scripts/python.exe paper/ic2it2027/make_figures.py
tectonic paper/ic2it2027/Spacing_IC2IT.tex
~~~

The photographic panel is the verified file from the original paper package. Its input and prediction coordinates are recorded in [paired_examples_receipt.json](../paired_examples_receipt.json). The [paired prediction script](../predict_pairs.py) rebuilds local inference from the archived checkpoints. Figure 3 is an analytic illustration. The remaining plots summarize archived annotations or histories. The PaperOrchestra local refinement workflow guided the revision and the claim audit. Editing and plotting assistance is disclosed in the manuscript.

**Internal evidence links for supervisor use.** [Dataset](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-visible-alignment-v2) · [Notebook 16.64, use version 2](https://www.kaggle.com/code/hngphc73/ds-spacing-ciou-nwd-ablation) · [Notebook 16.70, use version 1](https://www.kaggle.com/code/hngphc73/ds-spacing-context-crop-ablation).

The conference review copy should be anonymized before submission through EasyChair. Restore the anonymous author block for peer review, then use the named copy for supervisor review. Confirm the institution line with the authors.


## Supervisor-returned revision (2 December 2026)

The returned supervisor PDF added the corresponding-author marker for Nguyen Minh Tuan and three requested author references. I reproduced these changes in the editable LaTeX source. The original ten-page export had only reference 21 on page 10. To retain the supervisor's three citations and fit the nine-page conference layout, I removed one of our references, Hatoum et al., and its corresponding sentence. The remaining 20 references are numbered automatically. The final PDF is nine A4 pages, and the last page now contains references 1–20 without overflow.
