## Six section beats

1. **Motivation:** Small, tightly spaced dental findings may be difficult to localize; test whether adding a Normalized Wasserstein Distance (NWD) term to CIoU improves detection.

2. **Controlled ablation:** Compare native CIoU with a 50/50 CIoU–NWD regression loss. Hold initialization, data, seed, detector, assignment, other losses, schedule, and evaluator constant.

3. **NWD scale and data controls:** Set \(C=17.7878\) pixels from 8,223 frozen training boxes only. No validation labels, IOP gap boxes, or source test data informed the scale or training.

4. **Results:** On the primary 477-row view, CIoU–NWD improves AP50 by 3.59 percentage points, AP50–95 by 1.87 points, and recall by 6.51 points; precision rises 0.20 points.

5. **Sensitivity view and integrity:** The 473-row sensitivity view shows similar gains: +3.52 AP50, +1.83 AP50–95, and +6.03 recall points. The control reproduces the prior anatomy-transfer result; version-pinned metrics and checkpoint hashes were verified against the manifest.

6. **Interpretation and next step:** The result supports a seed repeat, not a claim of stable generalization. Both views were used during development, patient independence is unverified, and latency was not measured. Describe this as a project-specific loss ablation, not an NWD-RKA reproduction.

## Reviewer objections

- **“These are reused validation views, not independent evidence; the 473-row view is not a second cohort, and patient independence is unknown.”** Agree. Label both as development views, avoid clinical generalization claims, and report a seed repeat before making stability claims.

- **“The NWD arm trained longer (59 vs. 36 epochs), and the study does not isolate whether the gain is due to the loss or training duration.”** Clarify the stopping and comparison protocol, and include a matched-duration or otherwise justified follow-up ablation before attributing the gains solely to the loss.