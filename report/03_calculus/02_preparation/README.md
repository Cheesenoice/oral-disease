# 2. Rebuild the split after the first baseline

The early YOLOv8s run reached 78.03% mAP50. Inspection showed repeated scenes on both sides of the split. Notebook 14.8 kept validation fixed and removed connected training members. It grouped identical file hashes, matching pre-export filenames and near-identical image hashes (dHash distance ≤4), including transitive connections.

| D3 membership | Photos | Boxes | Connected groups |
|---|---:|---:|---:|
| Retained train | 350 | 3,022 | 201 |
| Retained validation | 239 | 1,498 | 145 |
| Excluded train | 496 | 2,876 | 108 |

![Candidate repeated scenes](../../../docs/reports/calculus_grouped/candidate_pairs.png)

*Figure 3.1. Candidate pairs reviewed during the grouped split. Similarity groups approximate scene identity. Patient identities are unverified.*

The close-up pipeline screened flip and other visual correspondences. The retained benchmark has 156 training crops from 20 groups and 127 validation crops from 12 groups, each with one annotated box. The final dual-view experiment used 97 full training images and 26 full validation images. The two validation views may overlap. Additional-source screening removed entire matching stem groups when SIFT/RANSAC found at least eight inliers against close-up validation. Both missed matches and over-exclusions are possible.

[Grouped membership and recipe](../../../docs/reports/calculus_grouped/README.md) · [Screened close-up counts](../../../docs/reports/calculus_oralhygiene_benchmark/screened_summary.json) · [Additional-source selection](../../../docs/reports/calculus_grouped/additional_dual_validation_selection.json)
