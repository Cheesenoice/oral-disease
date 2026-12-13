# 2. Gingival appearance and region detection

Two questions emerged from the same annotations. Could a model grade appearance in a known crop, and could a phone-sized detector localize visibly inflamed regions in the whole image? Each question requires its own observation unit and metric.

```mermaid
flowchart TD
    A[Mendeley D2 photos and boxes] --> B[Remove jaw boxes and group source grades]
    B --> C[Three-class ROI grading]
    C --> D[Scratch models to pretrained and adapted features]
    D --> E[Macro-F1 and minority recall]
    B --> F[Merge mild and marked boxes]
    F --> G[Binary YOLO detectors]
    G --> H[Review grade-zero false marks]
```

1. [Source and labels](01_source_and_labels/README.md)
2. [Preparation and split](02_preparation_and_split/README.md)
3. [Experiments](03_experiments/README.md)
4. [Evaluation and handoff](04_evaluation_and_handoff/README.md)
