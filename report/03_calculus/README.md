# 03. Visible dental calculus

The detector draws a box around a visible deposit. A close-up and an uncropped mouth expose different amounts of tooth detail. This difference shaped the experiment more than the initial choice between nano and small detectors.

```mermaid
flowchart TD
 A[Audit source photos and calculus labels] --> B[Train source baselines]
 B --> C[Discover repeated scenes across partitions]
 C --> D[Lock grouped full-image baseline]
 D --> E[Compare heads, losses, slicing and additional sources]
 E --> F[Train with both full photos and screened close-ups]
 F --> G[Select checkpoint on 127 close-ups]
 G --> H[Measure same checkpoint on 26 full photos]
```

1. [Sources and annotation](01_sources/README.md)
2. [EDA, cleaning and split](02_preparation/README.md)
3. [Training decisions and complete notebook inventory](03_experiments/README.md)
4. [Evaluation, reproducibility and deployment boundary](04_evaluation/README.md)

**Finding.** YOLO26s reached 81.11% mAP50 on the reused close-up validation. The same weights reached 52.26% on the 26-image full-photo view. The app accepts full photos, so a demonstration should show its input alongside the result.
