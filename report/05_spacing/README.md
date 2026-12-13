# 05. Visible spacing and midline diastema

Can a detector learn a narrow gap when it occupies only a few pixels? The first small-cohort P2 result led to a larger benchmark, followed by anatomy transfer, localization loss experiments and source-specific training crops.

```mermaid
flowchart LR
 A[Inspect source labels] --> B[Screen duplicates and freeze split]
 B --> C[Train reference]
 C --> D[Compare a method or extra data]
 D --> E[Evaluate on identical images]
 E --> F[Select checkpoint]
```

1. [Source And Eda](01_source_and_eda/README.md)
2. [Cleaning And Split](02_cleaning_and_split/README.md)
3. [Experiments](03_experiments/README.md)
4. [Evaluation And Handoff](04_evaluation_and_handoff/README.md)
