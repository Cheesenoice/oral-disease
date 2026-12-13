# 04. Visible crowding

Can a detector localize visible crowding across ordinary dental photographs? The initial occlusal pilot established feasibility on a narrow view. A larger, fixed GigiKita cohort then allowed the team to measure whether adding screened training images improved generalization within that source.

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
