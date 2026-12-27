# Research notebooks

[Per-notebook register](../report/06_notebook_register/README.md) · [Kaggle links and inputs](../docs/handoff/KAGGLE.md) · [Selected weights](../docs/handoff/MODELS.md)

| Range | Folder and purpose | Where to start |
|---|---|---|
| 00–02b | Shared data inventory, extraction, grouping and initial publication | [00 atlas](00_dataset_atlas.ipynb), [01](01_data_audit.ipynb), [02](02_prepare_splits.ipynb). Skip 02b for local work. |
| 03–04 | Full-image detection, caries and original gum tasks | [04](04_yolo26n_comparison.ipynb) trains the caries model |
| 05–12 | ROI grading, representation studies, full-image audits and evidence synthesis | [10.2](10_2_caries_full_image_audit.ipynb) validates caries. ROI accuracy cannot be compared to detector AP. |
| 14.x | [Calculus](calculus/) | [14.47](calculus/14_47_calculus_extra_coco_yolo26s.ipynb) evaluates one detector on two views |
| 15.x | [Gingival appearance](gingivitis/) | [15.2n](gingivitis/15_2n_binary_gingival_yolov8n.ipynb) produces the teacher for [15.12](gingivitis/15_12_gum_weak_balanced.ipynb) |
| 16.x | [Alignment](alignment/) | Crowding [16.54](alignment/16_54_crowding_multiscale.ipynb) → [16.55](alignment/16_55_crowding_resolution_eval.ipynb). Spacing [16.62](alignment/16_62_spacing_iop_anatomy_transfer.ipynb) → [16.64](alignment/16_64_spacing_ciou_nwd_ablation.ipynb) → [16.70 control](alignment/16_70_spacing_context_crop_ablation.ipynb) |

Numbers identify studies, not a single run queue. Some cells train models or publish objects. Read the inputs and execution mode first. Keep these paths stable because report builders and launch tools use them. Personal pilot notebooks are excluded.
