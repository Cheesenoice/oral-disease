# From a training notebook to a deployed weight

[Handoff](README.md) · [Public models and private backup](PUBLIC_DATASETS.md) · [Raw and prepared data](DATASETS.md) · [Kaggle directory](KAGGLE.md) · [Held-out results and commands](../reports/heldout/README.md)

Use the [Android manifest](../../clinic-system/android-app/models/manifest.json) to identify a file. It records the original archive path, the renamed app source, SHA-256 and size. The [export receipt](../../clinic-system/android-app/models/exports.json) ties those bytes to the deployed FP32 ONNX graphs. The app runs three dental-health detectors or two alignment detectors. Each detector has one target class.

## Which run owns each number?

All scores below are AP50 / AP50–95 in percent. Source tests were opened **after** model selection. Validation was reused during development. Read the [screening sensitivity analysis](../reports/heldout/README.md) before comparing sources. These are PyTorch detector results. They do not measure phone accuracy or clinical outcomes.

| Finding | Selected training run | App source | Input | Validation | Source test |
|---|---|---|---:|---:|---:|
| Visible caries | 04 v4, YOLO26n | caries.pt | 640 | 94.12 / 73.01 (327) | 92.69 / 71.44 (326) |
| Gingival appearance | 15.12 v1, YOLOv8n | gingiva.pt | 640 | 96.00 / 56.22 (160) | 96.16 / 54.74 (160) |
| Calculus, close views | 14.47 v1, YOLO26s | calculus.pt | 640 | 81.11 / 33.80 (127) | 97.93 / 50.55 (18) |
| Calculus, full photographs | Same weight | calculus.pt | 640 | 52.26 / 24.93 (26) | 38.63 / 17.39 (122) |
| Crowding | 16.54 v1, YOLO26s | crowding.pt | 576 | 70.53 / 32.55 (1,357) | 72.50 / 34.29 (790) |
| Spacing | 16.64 v2, YOLO26s with CIoU–NWD. App uses the 16.70 v1 control | spacing.pt | 640 | 60.68 / 24.29 (477) | 56.76 / 22.04 (478) |

Calculus test cohorts contain positives only. After screening possible reuse, only 1 close-up and 5 full photos remained. The corresponding crowding sensitivity check retained 361 photos and yielded 69.53 / 34.01. The gingival test has no target-free images. Neither group heuristics nor source splits certify independent patients. Never pool the rows or select a new model using these tests.

## Replay procedure

1. For **exact** weights run the [restore commands](README.md). For a **new experiment**, start with the Git notebook linked below. The Kaggle page may show later edits. In Versions select the indicated run, inspect Inputs and copy the notebook to your own workspace. Verify input versions against [the saved configuration](kaggle.json).
2. In Kaggle attach only the listed datasets and upstream output versions. Use the input URLs in [the data guide](DATASETS.md). Enable Internet for pinned package installs, model downloads and MIO. Select two T4s when required by the notebook. Some runs deliberately use just device 0. Preserve worker counts, seeds, label maps and hash assertions. A Kaggle push may start a paid or quota-consuming job.
3. Run from a clean session. Stop at a manifest, class, count or hash mismatch. A fresh teacher training run can produce different bytes. For strict replay attach the archived teacher as a single file named `best.pt`. For a new lineage record the new digest and run IDs separately. Do not disable the checks.
4. Download the selected version's Output. Save the metrics, training CSV, best weight and environment together. Compare the digest with the manifest before copying into the app. A new training run can vary with GPU, seed or package version. Keep published receipts immutable.

### 01 · Caries

[04 source](../../notebooks/04_yolo26n_comparison.ipynb) · [04 Kaggle v4](https://www.kaggle.com/code/trihuynhviprovcl/dentalselfie-04-yolo26) · [10.2 audit](../../notebooks/10_2_caries_full_image_audit.ipynb)

Attach D1/D2 data v1 and project code **v10**. Use the caries arm of E1, seed 42. [03](../../notebooks/03_yolov8n_baseline.ipynb) is the YOLOv8n control. Notebook 10.2 evaluates both at matched settings on CPU. Use the [audit receipt](../reports/post09/caries/summary.json) for the validation claim. Later saved versions of 04 may have no outputs. [Archived v4 results](https://www.kaggle.com/datasets/trihuynhviprovcl/dentalselfie-yolo-v4-results/versions/1) provide another route.

`data/runs/E1_full_v4/experiments/E1_caries_seed42/weights/best.pt`

### 02 · Gingival appearance

[15.2n source](../../notebooks/gingivitis/15_2n_binary_gingival_yolov8n.ipynb) · [15.2n Kaggle v4](https://www.kaggle.com/code/trihuynhviprovcl/dentalselfie-gum-binary-v8n-20261117) → [15.12 source](../../notebooks/gingivitis/15_12_gum_weak_balanced.ipynb) · [15.12 Kaggle v1](https://www.kaggle.com/code/trihuynhviprovcl/ds-gum-weak-balanced)

Use D2 binary v1. Notebook 15.2n provides a teacher. 15.12 uses that teacher to generate weak localization targets on MIO training images and repeats healthy training examples four times. It trains the regional detector with Ultralytics 8.3.228 for up to 60 epochs. Keep D2 validation unchanged. The earlier three-grade detector and the 06–11 ROI classification studies answer different questions. The teacher is archived at `data/runs/gum_binary_v8n_v4/runs/gum_binary_v8n/weights/best.pt`.

`data/runs/gum_weak_balanced_v1/runs/gum_weak_balanced/weights/best.pt`

### 03 · Calculus

[14.47 source](../../notebooks/calculus/14_47_calculus_extra_coco_yolo26s.ipynb) · [14.47 Kaggle v1](https://www.kaggle.com/code/trihuynhviprovcl/ds-calculus-extra-coco-26)

Attach Singh868 v1, crop benchmark v1 and additional positives v1. Start from the COCO detector. The mixed training set includes 34 screened extra positives. Use Ultralytics 8.4.183, 640 px, AdamW, seed 42, up to 150 epochs with patience 30. Compare close and full views separately using the same checkpoint. [Cohort decisions](../reports/calculus_grouped/README.md) explain why the close-view result cannot describe arbitrary phone photos.

`data/runs/calculus_extra-coco-26_v1/runs/calculus_dual_yolo26s/weights/best.pt`

### 04 · Crowding

[16.54 source](../../notebooks/alignment/16_54_crowding_multiscale.ipynb) · [16.54 Kaggle v1](https://www.kaggle.com/code/hngphc73/ds-crowding-multiscale-20261122) → [16.55 evaluation](../../notebooks/alignment/16_55_crowding_resolution_eval.ipynb) · [Kaggle](https://www.kaggle.com/code/hngphc73/ds-crowding-resolution-eval-20261122)

Attach GigiKita v1 and screened FIPDZ **v2** for training. Run both arms, one worker per GPU. Select **multi_scale**. Attach GigiKita v1 and 16.54 output v1 to 16.55. Changing evaluation size from 640 to 576 moves AP50 from 69.80 to 70.53 while AP50–95 falls from 32.92 to 32.55. The same weight is used at both sizes.

`data/runs/crowding_multiscale_v1/crowding_multiscale/multi_scale/weights/best.pt`

### 05 · Spacing

[16.62 source](../../notebooks/alignment/16_62_spacing_iop_anatomy_transfer.ipynb) · [Kaggle v2](https://www.kaggle.com/code/hngphc73/ds-spacing-iop-anatomy-transfer) → [16.64 source](../../notebooks/alignment/16_64_spacing_ciou_nwd_ablation.ipynb) · [Kaggle v2](https://www.kaggle.com/code/hngphc73/ds-spacing-ciou-nwd-ablation) → [16.70 source](../../notebooks/alignment/16_70_spacing_context_crop_ablation.ipynb) · [Kaggle v1](https://www.kaggle.com/code/hngphc73/ds-spacing-context-crop-ablation)

1. Train YOLO26s-seg on IOP central tooth masks. Use the [archived segmentation teacher](../../data/runs/spacing_iop_transfer_v2/central_tooth_mask_pretrain/weights/best.pt) from 16.62 v2 to avoid requiring a byte-identical retrain. Load 468 matching tensors before the detector head into YOLO26s. [Transfer results](../reports/alignment/IOP_ANATOMY_TRANSFER_RESULTS_2026-11-23.md).
2. For 16.64 attach visible alignment v2 version 1 and 16.62 output v2. Compare CIoU and the 50/50 CIoU–NWD box term from a common initialization. The scale of 17.7878 px comes from 8,223 training boxes. AP50 rose from 57.09 to 60.68 and recall from 53.02 to 59.53. [Matched ablation](../reports/alignment/SPACING_CIOU_NWD_RESULTS_2026-11-23.md). The paper and held-out script use `spacing_nwd/ciou_nwd_best.pt`.
3. For 16.70 attach the same teacher and visible data plus GHQWDO v1. Keep **project_control**. The crop candidate missed the recall gate despite scoring 62.29 AP50. [Selection record](../reports/alignment/SPACING_CONTEXT_CROP_ABLATION_RESULTS_2026-11-24.md). The application copy has a different file digest from the paper model. All 708 state entries matched in the [recorded comparison](../reports/heldout/README.md).

`data/runs/spacing_context_crop_ablation_20261123/project_control_best.pt`

## Access exceptions

The handoff account could list the datasets but could not read the original 14.47 and 15.12 kernel pages through the API. Their Git notebooks, model files and receipts are the fallback. For a fork, preserve the documented inputs and execution order. The [upstream weight digests](transfer.json) identify the exact teacher files. No original job needs to be overwritten.
