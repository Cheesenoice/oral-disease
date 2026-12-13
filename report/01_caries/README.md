# 1. Visible caries

Can a small detector place boxes around visible caries in a complete intraoral photograph? The experiment compares two architectures on one prepared source and then checks how their errors change as image quality declines.

```mermaid
flowchart TD
    A[Zenodo D1] --> B[Verify D/d annotations]
    B --> C[Lock grouped split]
    C --> D[YOLOv8n]
    C --> E[YOLO26n]
    D --> F[Clean and degraded validation]
    E --> F
    F --> G[Select YOLO26n and inspect misses]
```

1. [Source and labels](01_source_and_labels/README.md)
2. [Preparation and split](02_preparation_and_split/README.md)
3. [Experiments](03_experiments/README.md)
4. [Evaluation and handoff](04_evaluation_and_handoff/README.md)
