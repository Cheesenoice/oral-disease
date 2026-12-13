# Crowding paper-recipe experiment - results (21 November 2026)

## Experiment

Notebook `16_41_crowding_paper_recipe_yolo11m.ipynb` completed 100/100 epochs on Kaggle T4 x2 in 5.89 hours. It tested a paper-motivated recipe transfer: COCO-pretrained YOLO11m, 960-pixel training, AdamW, RandAugment, random erasing, and source-negative images. This is not an exact paper reproduction.

- Training manifest SHA-256: `44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488`
- Fixed validation: 1,357 images; source test unopened
- Candidate best checkpoint SHA-256: `f8efbed58703dfbee1dbbb34fba204ba41a900998c4f9e31b8f1e8b71d43eb23`
- Reference: frozen YOLO26s seed-42 checkpoint `296059d6710fce00674fc93813506a9c29600a8c51e6be2faf84a1c782454893`
- Validation was reused for model development; patient independence is unverified and source-negative labels are not clinically verified.

## Matched validation results

| Checkpoint | Eval size | Precision | Recall | mAP50 | mAP50-95 |
|---|---:|---:|---:|---:|---:|
| YOLO26s seed 42 | 640 | 71.04% | 65.52% | 68.75% | 31.33% |
| YOLO11m paper-recipe transfer | 640 | 54.70% | 58.37% | 53.94% | 21.29% |
| YOLO26s seed 42 | 960 | 51.37% | 51.51% | 50.19% | 19.00% |
| YOLO11m paper-recipe transfer | 960 | 63.49% | 64.78% | 66.81% | 30.65% |

## Interpretation

At the predeclared 640-pixel comparison, the candidate is substantially worse: mAP50 changes by -14.81 percentage points and mAP50-95 by -10.04 points. At 960-pixel evaluation, it is better than the YOLO26s reference by +16.61 mAP50 points, but still below the 70-80% aspiration and slightly below the strongest existing 640 reference (68.75%). The result is strongly resolution-sensitive: a 960-trained candidate should not be judged or deployed at 640 without another deliberate evaluation.

**Decision:** do not replace the current 640-pixel crowding checkpoint with this candidate. Keep it as a high-resolution comparison checkpoint and preserve the fixed validation. The FIPDZ score around 72% remains overlap-contaminated and cannot be used to claim the target has been met.

## Evidence

Collected Kaggle artifacts: `data/runs/crowding_paper_recipe_yolo11m_raw/`. The checkpoint hash was verified against `summary.json`; `results.csv` contains 100 epochs. Curves, args, summary, confusion matrices and visual batches are included. The fixed-validation metrics are from the Kaggle notebook summary.

## Next experiment direction

The next useful block should address label/box consistency and resolution robustness, not add more epochs to this recipe. Before another training run, quantify and document the box policy on a small training-only audit sample, harmonize only training labels that are unambiguous, and keep the full fixed validation untouched. Then run a predeclared multi-resolution training comparison against the 640 reference on identical full and quality-subset cohorts. The quality subset remains a secondary reused-development clean-condition diagnostic, never a replacement “high-score validation.”
