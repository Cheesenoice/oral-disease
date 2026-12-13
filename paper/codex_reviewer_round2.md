## PaperOrchestra AgentReview

**Overall:** 5/10  
**Originality:** 2/4 · **Quality:** 2/4 · **Clarity:** 3/4 · **Significance:** 2/4

### Review

The manuscript presents a controlled, practically motivated comparison of CIoU against an equal-weight CIoU–NWD regression loss for a small-box detection task. It reports useful implementation and provenance details, includes a context-crop extension, and acknowledges important limits: one seed, reused development validation, unknown patient independence, and differing stopping epochs.

The evidence supports a **within-run metric difference on this dataset and protocol**. It does not yet establish that NWD reliably improves localization, that the benefit is specific to narrow targets, or that the result generalizes. The strongest issue is reproducibility language: the evidence note says project controls 16.64 and 16.70 reproduce the exact summary metrics but have different initialization and checkpoint hashes. Those controls can corroborate the reported values, but do not establish that they are the same run or provide independent confirmation. The manuscript should make that distinction explicit.

### Main overclaims and revisions

1. **Causal and method claims exceed the single-run evidence.**  
   “The hybrid increased” is acceptable as a descriptive result, but “whether … improves” and “consistent with the hypothesis that a distance penalty can aid regression” invite a general method conclusion. The comparison also stops at 36 versus 59 epochs, so it compares training recipes with separately selected checkpoints, not equal-duration loss functions.

   **Suggested revision:**  
   “In this single-seed comparison, the hybrid checkpoint had higher AP and reported recall than the control checkpoint on the project’s development-validation set. Because stopping epochs differed and no seed repeats were run, the result does not establish a stable effect of the loss change.”

2. **The NWD motivation is not tested by the reported analysis.**  
   The paper motivates the method through very small boxes, but provides no box-size-stratified results. Avoid implying that the smallest gaps drove the aggregate gain.

   **Suggested revision:**  
   Replace “The observed result is consistent with the hypothesis that a distance penalty can aid regression of narrow regions” with:  
   “The aggregate result is compatible with that hypothesis, but this study did not measure performance by box size and cannot determine whether the smallest targets contributed disproportionately to the difference.”

3. **Precision and recall need an operating-point definition.**  
   “At its reported operating point” is too vague for interpreting recall, comparing checkpoints, or reproducing the values. The evidence note specifies that precision and recall are smoothed max-F1 operating points. State that directly, including the evaluator’s confidence-selection procedure if available. These values should not be described as fixed-threshold deployment performance; the separate 0.25-threshold audit is a different analysis.

   **Suggested revision:**  
   “Precision and recall are the evaluator’s smoothed maximum-F1 operating-point values; they are not measurements at a prespecified deployment threshold. The matched prediction audit uses a separate fixed confidence threshold of 0.25.”

4. **The crop selection result is criterion-specific.**  
   The crop arm’s recall decline exceeded the allowance by 0.36 percentage points, but this is a decision under a project rule on reused validation data—not evidence that the crop model is generally inferior or unsuitable.

   **Suggested revision:**  
   “Under the prespecified 1.5-point recall allowance, the crop arm did not qualify for selection on this validation set: its reported recall decline was 1.86 points. This decision is specific to the project’s selection rule and evaluated checkpoints.”

5. **The validation comparison is not independent confirmation.**  
   The 473-image view is nested within the 477-image view, and both were reused during development. “Sensitivity view agreed” should be framed as a local sensitivity check, not replication or broader robustness.

   **Suggested revision:**  
   “The nested 473-image sensitivity view showed differences in the same direction. Because it shares nearly all images with the primary view and both views informed development, this is not an independent replication.”

6. **Hash and reproducibility claims need reconciliation.**  
   The manuscript says the notebooks record initialization and checkpoint hashes and describes results as traceable by validating those hashes. Given the evidence note, clarify which artifacts match which hashes. Exact summary metrics across runs do not show that the controls share the same initialization or checkpoint.

   **Suggested revision:**  
   Add a short artifact note:  
   “Project controls 16.64 and 16.70 reproduce the summary metrics reported here, but their initialization and checkpoint hashes differ. We therefore use the versioned outputs cited above as the source for the reported runs; the controls are metric-reproduction evidence, not hash-identical reruns or independent experimental replications.”  
   
   Then identify the exact source output and hashes for each table row. Avoid calling these results “reproduced” without that qualification.

7. **“Locked” needs a precise meaning.**  
   The text says validation membership remained fixed, but also says it was reused during development. “Locked validation view” could be read as an untouched holdout. Prefer “fixed development-validation view” throughout, unless the term is explicitly defined as fixed membership rather than untouched evaluation.

   **Suggested revision:**  
   Change “locked spacing validation view” to “fixed development-validation view.” State that fixed membership does not mean the data were held out from model selection.

8. **Several claims about reproducibility are stronger than the described workflow.**  
   The artifact workflow says to “rebuild the shared initialization” and rerun both arms, but the hash mismatch means this may not reconstruct the cited checkpoints exactly. A rerun under another environment may also change the results.

   **Suggested revision:**  
   Distinguish **artifact inspection** from **experimental rerun**. Specify that the versioned outputs and cited hashes allow inspection of the archived results; a fresh rerun is a new execution whose metrics and hashes should be reported separately.

### Smaller clarity points

- Explain “development-validation” once in plain terms, including how it informed checkpoint selection or model decisions.
- Define whether AP is calculated from the evaluator’s full ranking and explain why max-F1 precision/recall are included as complementary operating-point summaries.
- The “four known repeated train frames” wording is ambiguous. Clarify whether they were duplicates within training or overlaps with validation, and say exactly which split lost images.
- In the paired audit, the “first case” selection rule is reproducible but could look cherry-picked. Retain the stated deterministic rule and emphasize that the three displayed examples are illustrations, not representative cases.
- The conclusion’s “reproducible reference” is stronger than warranted given hash differences. Consider “archived reference result for follow-up experiments.”

### Assessment

The manuscript is clear and unusually candid about several limitations, and the implementation description makes the intervention understandable. Its contribution is currently a preliminary, single-seed ablation on a project-specific dataset, rather than evidence of a general improvement or clinical utility. Tightening the claims and resolving the artifact/hash account would materially improve credibility. Multi-seed paired runs, a prespecified evaluation epoch or matched-duration analysis, and size-stratified results would support stronger conclusions.