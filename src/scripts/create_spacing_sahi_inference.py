"""Create the fixed-cohort spacing sliced-inference comparison notebook."""

from pathlib import Path
import json

import nbformat


ROOT = Path.cwd()
NOTEBOOK = ROOT / "notebooks/alignment/16_48_spacing_sahi_inference.ipynb"
STAGE = ROOT / ".venv/work/kaggle/spacing_sahi_inference"


def md(source: str):
    return nbformat.v4.new_markdown_cell(source)


def code(source: str):
    return nbformat.v4.new_code_cell(source)


cells = [
    md("""# 16.48 - Full-frame versus SAHI sliced inference for spacing

## Research question

Does fixed 320 px slicing improve `gap_or_spacing` localization when the target boxes are very small in 512 px selfies? This is an inference-method ablation using the already trained YOLO11m checkpoint from 16.43. It does not train or select a new checkpoint.

## Predeclared arms

| Arm | Inference path | Fixed setting |
|---|---|---|
| A | Standard full-frame prediction | 960 px |
| B | SAHI sliced prediction | 320 px slices, 20% overlap, 960 px model input, tile predictions only |
| C | Hybrid SAHI | Same slices plus the standard full-frame prediction, GreedyNMM merge at 0.5 |

All three arms use the same checkpoint, confidence threshold, 477-image primary validation, and evaluator. The 473-image cohort excluding four known overlap counterparts is secondary only. Source test is not attached. No image is removed based on its score or appearance.

This is motivated by Akyon et al. (ICIP 2022), whose slicing method increased small-object AP on aerial datasets; it is not a dental result or an expected-gain guarantee. Since the source images are only 512 px, slicing magnifies existing pixels through resizing and cannot recover missing detail. The experiment reports localization quality and inference cost together."""),
    md("## 1. Pin the environment and confirm the accelerator\n\nInstall the versions exercised in the local compatibility smoke. Confirm the allocated T4 before loading the checkpoint; this notebook performs inference only."""),
    code("""import sys, subprocess
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'ultralytics==8.4.183', 'sahi==0.11.36', 'pycocotools'], check=True)

import os, json, time, hashlib, shutil
from pathlib import Path
import numpy as np, pandas as pd, torch, yaml
from PIL import Image, ImageDraw
from IPython.display import display
import ultralytics, sahi
from ultralytics import YOLO
from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction

print({'ultralytics': ultralytics.__version__, 'sahi': sahi.__version__,
       'torch': torch.__version__, 'gpus': [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]})
assert ultralytics.__version__ == '8.4.183'
assert sahi.__version__ == '0.11.36'
assert torch.cuda.is_available() and torch.cuda.device_count() >= 1
assert 'T4' in torch.cuda.get_device_name(0)"""),
    md("## 2. Resolve and lock the exact data and checkpoint\n\nThe validation dataset is found by its frozen manifest hash. The model is attached as a Kaggle kernel input from the completed 16.43 run and checked against its recorded checkpoint SHA-256. This prevents accidentally evaluating another run or dataset version."""),
    code("""EXPECTED_MANIFEST = '38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b'
EXPECTED_CHECKPOINT = 'd8123a0265e0c6c49120198c2057eecfcf0457b0531bbde62e0acb78ad444e0d'
VALID_OVERLAP_IDS = {'ebb582d897abd9e1f55f4618', '1a279792c0f591cf6dabe546',
                     'f8c55f96a0c5d7e0fe735d32', '5b52ca77ecd22069f79c356d'}

manifest_paths = [p for p in Path('/kaggle/input').rglob('manifest.csv')
                  if hashlib.sha256(p.read_bytes()).hexdigest() == EXPECTED_MANIFEST]
assert len(manifest_paths) == 1, manifest_paths
SOURCE_ROOT = manifest_paths[0].parent
manifest = pd.read_csv(manifest_paths[0], dtype={'sample_id': str, 'group_id_sha256_20': str})
assert manifest.groupby('split').size().to_dict() == {'train': 15034, 'valid': 477}
assert not (SOURCE_ROOT / 'test').exists()
assert manifest.sample_id.is_unique
assert VALID_OVERLAP_IDS.issubset(set(manifest.loc[manifest.split == 'valid', 'sample_id']))

checkpoint_matches = [p for p in Path('/kaggle/input').rglob('best.pt')
                      if hashlib.sha256(p.read_bytes()).hexdigest() == EXPECTED_CHECKPOINT]
# Kaggle exposes both the kernel's promoted artifact and its original run tree.
# They are byte-identical; prefer the stable artifact path and verify its hash.
canonical_matches = [p for p in checkpoint_matches
                     if p.parent.name == 'spacing_paper_recipe_artifacts']
assert len(canonical_matches) == 1, {'all_hash_matches': checkpoint_matches,
                                     'canonical_artifact_matches': canonical_matches}
CHECKPOINT = canonical_matches[0]
print({'manifest': str(manifest_paths[0]), 'manifest_sha256': EXPECTED_MANIFEST,
       'checkpoint': str(CHECKPOINT), 'checkpoint_sha256': EXPECTED_CHECKPOINT,
       'primary_validation_images': 477, 'source_test_opened': False})"""),
    md("## 3. Materialize a one-class validation view\n\nThe source export has a second malposition class. It is omitted from this spacing-only evaluation, never relabeled as spacing. Every source validation image remains in the primary cohort, including images with no source `gap_or_spacing` box. The sensitivity cohort is derived only from the four predeclared duplicate counterparts."""),
    code("""VAL_ROOT = Path('/kaggle/working/spacing_sahi_validation')
if VAL_ROOT.exists(): shutil.rmtree(VAL_ROOT)
(VAL_ROOT / 'images').mkdir(parents=True)
(VAL_ROOT / 'labels').mkdir(parents=True)
valid = manifest[manifest.split == 'valid'].copy().sort_values('sample_id').reset_index(drop=True)
records = []
for i, row in enumerate(valid.itertuples(index=False), start=1):
    image_src = SOURCE_ROOT / row.image
    label_src = SOURCE_ROOT / row.label
    assert hashlib.sha256(image_src.read_bytes()).hexdigest() == row.image_sha256
    raw_label = label_src.read_bytes()
    assert hashlib.sha256(raw_label).hexdigest() == row.label_sha256
    image_out = VAL_ROOT / 'images' / image_src.name
    label_out = VAL_ROOT / 'labels' / f'{image_src.stem}.txt'
    with Image.open(image_src) as source_image:
        image_width, image_height = source_image.size
    assert image_width > 0 and image_height > 0
    image_out.symlink_to(image_src)
    target = []
    for line in raw_label.decode('utf-8').splitlines():
        if not line.strip(): continue
        values = line.split()
        assert len(values) == 5 and values[0] in {'0', '1'}
        if values[0] == '0': target.append(' '.join(values))
    assert len(target) == int(row.gap_or_spacing_boxes)
    label_out.write_text(('\\n'.join(target) + '\\n') if target else '', encoding='utf-8')
    records.append({'image_id': i, 'sample_id': row.sample_id, 'image_path': str(image_out),
                    'width': image_width, 'height': image_height,
                    'target_boxes': int(row.gap_or_spacing_boxes)})

# Ultralytics validates YAML schema even for model.val(); point the required train
# key to this same validation folder, but do not invoke model.train().
DATA_YAML = VAL_ROOT / 'data.yaml'
DATA_YAML.write_text(yaml.safe_dump({'path': str(VAL_ROOT), 'train': 'images', 'val': 'images', 'nc': 1,
                                     'names': ['gap_or_spacing']}, sort_keys=False), encoding='utf-8')
assert len(records) == 477 and sum(r['target_boxes'] for r in records) == 215
print({'primary_images': len(records), 'positive_images': sum(r['target_boxes'] > 0 for r in records),
       'target_boxes': sum(r['target_boxes'] for r in records),
       'secondary_images': len(valid[~valid.sample_id.isin(VALID_OVERLAP_IDS)]),
       'validation_hashes_verified': True, 'source_test_opened': False})"""),
    md("## 4. Build a common COCO evaluator\n\nSAHI returns coordinates in the original image frame. Convert both standard and sliced outputs to the same COCO bbox format and evaluate them with the same `pycocotools` implementation. Use standard COCO maxDets=100 for AP summaries; prediction generation is capped at 300. Report AP@[.50:.95], AP50 and AP75 for all 477 images; then recompute the predeclared 473-image sensitivity result. This common evaluator is the basis of the arm-to-arm comparison."""),
    code("""from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

image_ids = [r['image_id'] for r in records]
images = [{'id': r['image_id'], 'file_name': Path(r['image_path']).name,
           'width': r['width'], 'height': r['height']} for r in records]
annotations = []
for r in records:
    label_path = VAL_ROOT / 'labels' / f'{Path(r["image_path"]).stem}.txt'
    for line in label_path.read_text(encoding='utf-8').splitlines():
        if not line.strip(): continue
        cls, xc, yc, bw, bh = map(float, line.split())
        assert cls == 0
        x, y, w, h = (xc-bw/2)*r['width'], (yc-bh/2)*r['height'], bw*r['width'], bh*r['height']
        annotations.append({'id': len(annotations)+1, 'image_id': r['image_id'], 'category_id': 1,
                            'bbox': [x, y, w, h], 'area': w*h, 'iscrowd': 0})
COCO_GT = COCO()
COCO_GT.dataset = {'images': images, 'annotations': annotations,
                   'categories': [{'id': 1, 'name': 'gap_or_spacing'}]}
COCO_GT.createIndex()
sample_to_image_id = {r['sample_id']: r['image_id'] for r in records}
print({'COCO_images': len(images), 'COCO_ground_truth_boxes': len(annotations),
       'evaluator': 'pycocotools COCOeval bbox'})

def evaluate_coco(predictions, image_id_subset):
    if not predictions:
        return {'AP50_95': 0.0, 'AP50': 0.0, 'AP75': 0.0}
    dt = COCO_GT.loadRes(predictions)
    evaluator = COCOeval(COCO_GT, dt, 'bbox')
    evaluator.params.imgIds = sorted(image_id_subset)
    evaluator.params.iouThrs = np.arange(0.50, 0.96, 0.05)
    # COCOeval.summarize() expects maxDets=100 for AP@[.50:.95]. Predictions
    # are capped at max_det=300, while standard COCO AP considers the top 100.
    evaluator.params.maxDets = [1, 10, 100]
    evaluator.evaluate(); evaluator.accumulate(); evaluator.summarize()
    return {'AP50_95': float(evaluator.stats[0]), 'AP50': float(evaluator.stats[1]),
            'AP75': float(evaluator.stats[2])}

primary_ids = set(image_ids)
secondary_ids = {sample_to_image_id[sid] for sid in sample_to_image_id if sid not in VALID_OVERLAP_IDS}
assert len(primary_ids) == 477 and len(secondary_ids) == 473"""),
    md("## 5. Run the standard full-frame arm\n\nRun the pinned checkpoint at 960 px with a low score threshold so the evaluator can construct the precision-recall curve. Store original-image coordinates and per-image elapsed time. This is the matched control for the two SAHI arms."""),
    code("""model = YOLO(str(CHECKPOINT))
standard_predictions = []
standard_seconds = []
for j, r in enumerate(records, start=1):
    start = time.perf_counter()
    result = model.predict(r['image_path'], imgsz=960, conf=0.001, iou=0.7, max_det=300,
                           device=0, verbose=False)[0]
    elapsed = time.perf_counter() - start
    standard_seconds.append(elapsed)
    if result.boxes is not None and len(result.boxes):
        xyxy = result.boxes.xyxy.detach().cpu().numpy()
        scores = result.boxes.conf.detach().cpu().numpy()
        for box, score in zip(xyxy, scores):
            x1, y1, x2, y2 = map(float, box)
            standard_predictions.append({'image_id': r['image_id'], 'category_id': 1,
                                         'bbox': [x1, y1, max(0.0, x2-x1), max(0.0, y2-y1)],
                                         'score': float(score)})
    if j % 50 == 0:
        print({'completed': j, 'images': len(records), 'predictions': len(standard_predictions)}, flush=True)
standard_time = float(sum(standard_seconds))
print({'standard_predictions': len(standard_predictions), 'mean_seconds_per_image': float(np.mean(standard_seconds)),
       'standard_AP': evaluate_coco(standard_predictions, primary_ids)})"""),
    md("## 6. Run the fixed sliced and hybrid arms\n\nSAHI slices each 512 px image into overlapping 320 px tiles, resizes tiles to the model input, and maps predictions back to the original image. The tile-only arm measures the loss or gain from removing full-frame context. The hybrid arm adds full-frame predictions and merges them with tile predictions using the smoke-tested GreedyNMM rule. The tile geometry and merge threshold are fixed before looking at validation metrics."""),
    code("""sahi_model = AutoDetectionModel.from_pretrained(
    model_type='ultralytics', model_path=str(CHECKPOINT), confidence_threshold=0.001,
    device='cuda:0', image_size=960)

tile_predictions, hybrid_predictions = [], []
tile_seconds, hybrid_seconds = [], []
for j, r in enumerate(records, start=1):
    start = time.perf_counter()
    tile_result = get_sliced_prediction(
        r['image_path'], sahi_model, slice_height=320, slice_width=320,
        overlap_height_ratio=0.20, overlap_width_ratio=0.20,
        perform_standard_pred=False, postprocess_type='GREEDYNMM',
        postprocess_match_threshold=0.50, verbose=0)
    tile_seconds.append(time.perf_counter()-start)
    for obj in tile_result.object_prediction_list:
        x1, y1, x2, y2 = map(float, obj.bbox.to_xyxy())
        tile_predictions.append({'image_id': r['image_id'], 'category_id': 1,
                                 'bbox': [x1, y1, max(0.0, x2-x1), max(0.0, y2-y1)],
                                 'score': float(obj.score.value)})

    start = time.perf_counter()
    hybrid_result = get_sliced_prediction(
        r['image_path'], sahi_model, slice_height=320, slice_width=320,
        overlap_height_ratio=0.20, overlap_width_ratio=0.20,
        perform_standard_pred=True, postprocess_type='GREEDYNMM',
        postprocess_match_threshold=0.50, verbose=0)
    hybrid_seconds.append(time.perf_counter()-start)
    for obj in hybrid_result.object_prediction_list:
        x1, y1, x2, y2 = map(float, obj.bbox.to_xyxy())
        hybrid_predictions.append({'image_id': r['image_id'], 'category_id': 1,
                                   'bbox': [x1, y1, max(0.0, x2-x1), max(0.0, y2-y1)],
                                   'score': float(obj.score.value)})
    if j % 50 == 0:
        partial = {'processed_images': j, 'tile_predictions': tile_predictions,
                   'hybrid_predictions': hybrid_predictions}
        Path('/kaggle/working/spacing_sahi_partial.json').write_text(json.dumps(partial), encoding='utf-8')
        print({'completed': j, 'images': len(records), 'tile_predictions': len(tile_predictions),
               'hybrid_predictions': len(hybrid_predictions)}, flush=True)

print({'tile_mean_seconds_per_image': float(np.mean(tile_seconds)),
       'hybrid_mean_seconds_per_image': float(np.mean(hybrid_seconds)),
       'tile_AP': evaluate_coco(tile_predictions, primary_ids),
       'hybrid_AP': evaluate_coco(hybrid_predictions, primary_ids)})"""),
    md("## 7. Compare full and sensitivity cohorts\n\nKeep all 477 source validation images as the primary outcome. The fixed 473-image sensitivity cohort excludes only the four already known counterpart images. Report both cohorts; do not promote the sensitivity value as the headline or infer patient independence."""),
    code("""arms = {'standard_full_frame': standard_predictions,
        'sahi_tile_only': tile_predictions,
        'sahi_hybrid_full_plus_tiles': hybrid_predictions}
rows = []
for arm, predictions in arms.items():
    for cohort, ids in [('primary_477', primary_ids), ('known_pair_sensitivity_473', secondary_ids)]:
        rows.append({'arm': arm, 'cohort': cohort, 'images': len(ids),
                     **evaluate_coco(predictions, ids)})
comparison = pd.DataFrame(rows)
display(comparison)
primary = comparison[comparison.cohort == 'primary_477'].set_index('arm')
baseline_ap50 = primary.loc['standard_full_frame', 'AP50']
print('Primary deltas in percentage points:', {
    arm: {'AP50': 100*(primary.loc[arm, 'AP50']-baseline_ap50),
          'AP50_95': 100*(primary.loc[arm, 'AP50_95']-primary.loc['standard_full_frame', 'AP50_95'])}
    for arm in ['sahi_tile_only', 'sahi_hybrid_full_plus_tiles']})"""),
    md("## 8. Cross-check evaluator and inspect fixed examples\n\nRe-run Ultralytics validation on the same checkpoint and one-class view at 960 px. Ultralytics requires a train key in the YAML for validation only; both keys point to the prepared validation folder, and no training runs. This checks whether the custom common COCO evaluator yields a comparable standard-arm AP50. If the numbers differ materially, retain the internally matched COCO comparison and explain the evaluator discrepancy instead of mixing metric values. Save prediction overlays for a deterministic sample of validation images for qualitative error review; do not change cohort membership."""),
    code("""ultra_val = model.val(data=str(DATA_YAML), imgsz=960, batch=16, device=0, workers=4,
                        plots=False, verbose=False)
ultra_ap50 = float(ultra_val.results_dict['metrics/mAP50(B)'])
common_ap50 = float(primary.loc['standard_full_frame', 'AP50'])
print({'ultralytics_standard_AP50': ultra_ap50, 'common_cocoeval_standard_AP50': common_ap50,
       'absolute_difference_points': 100*abs(ultra_ap50-common_ap50),
       'crosscheck_note': 'Use the same COCO evaluator for arm comparisons; disclose any evaluator difference.'})

preview_dir = Path('/kaggle/working/spacing_sahi_artifacts/validation_previews')
preview_dir.mkdir(parents=True, exist_ok=True)
prediction_by_id = {arm: {} for arm in arms}
for arm, preds in arms.items():
    for p in preds: prediction_by_id[arm].setdefault(p['image_id'], []).append(p)
preview_rows = records[:12]
for r in preview_rows:
    image = Image.open(r['image_path']).convert('RGB')
    draw = ImageDraw.Draw(image)
    for p in prediction_by_id['sahi_hybrid_full_plus_tiles'].get(r['image_id'], []):
        x,y,w,h = p['bbox']; draw.rectangle((x,y,x+w,y+h), outline='red', width=2)
    image.save(preview_dir / f"{r['sample_id']}_hybrid.png")
print({'saved_validation_previews': len(preview_rows), 'source_test_opened': False})"""),
    md("## 9. Save reproducible metrics, costs, and decision\n\nRecord exact hashes, fixed source counts, runtime, predictions and all cohort metrics. Promote an inference method only if the primary 477-image result improves and the stricter AP75/AP@[.50:.95 behavior is not materially worse. This rule is an engineering decision rule, not a clinical threshold. If no method improves, retain the standard model and report the negative result."""),
    code("""ARTIFACTS = Path('/kaggle/working/spacing_sahi_artifacts')
ARTIFACTS.mkdir(parents=True, exist_ok=True)
summary = {
    'experiment': 'spacing_full_frame_vs_sahi_sliced_inference',
    'manifest_sha256': EXPECTED_MANIFEST,
    'checkpoint_sha256': EXPECTED_CHECKPOINT,
    'checkpoint_source': 'completed Kaggle kernel 16.43 YOLO11m paper-recipe transfer',
    'source_test_opened': False, 'patient_independence_verified': False,
    'clinical_annotation_adjudication': False,
    'primary_validation_images': 477, 'primary_target_boxes': 215,
    'secondary_images': 473, 'secondary_target_boxes': 213,
    'secondary_is_headline': False,
    'sahi': {'slice_px': 320, 'overlap_ratio': 0.20, 'model_imgsz': 960,
             'tile_only': True, 'hybrid_includes_full_frame': True,
             'merge': 'GREEDYNMM', 'merge_threshold': 0.50},
    'confidence_threshold': 0.001, 'ultralytics_iou': 0.70, 'max_det': 300,
    'coco_evaluator_max_dets': [1, 10, 100],
    'inference_seconds_per_image_mean': {'standard': float(np.mean(standard_seconds)),
        'tile_only': float(np.mean(tile_seconds)), 'hybrid': float(np.mean(hybrid_seconds))},
    'metrics': rows, 'ultralytics_standard_ap50_crosscheck': ultra_ap50,
    'decision': 'promote only if primary common-evaluator AP50 improves without material AP50:95/AP75 loss',
    'caveats': ['Validation was reused during development', 'No patient IDs are available',
                'Source labels are broad and not clinically adjudicated',
                'This is inference-method evaluation, not a newly trained model']}
(ARTIFACTS / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
for arm, values in arms.items():
    (ARTIFACTS / f'{arm}_predictions.json').write_text(json.dumps(values), encoding='utf-8')
comparison.to_csv(ARTIFACTS / 'metrics.csv', index=False)
print({'artifacts': sorted(str(p.relative_to(ARTIFACTS)) for p in ARTIFACTS.rglob('*') if p.is_file()),
       'summary': str(ARTIFACTS / 'summary.json')})"""),
]

notebook = nbformat.v4.new_notebook(cells=cells)
notebook.metadata.kernelspec = {
    "display_name": "Python 3", "language": "python", "name": "python3"
}
notebook.metadata.language_info = {"name": "python", "version": "3.11"}
nbformat.validate(notebook)
for i, cell in enumerate(notebook.cells):
    if cell.cell_type == "code":
        compile(cell.source, f"cell_{i}", "exec")
NOTEBOOK.parent.mkdir(parents=True, exist_ok=True)
NOTEBOOK.write_text(nbformat.writes(notebook), encoding="utf-8")
STAGE.mkdir(parents=True, exist_ok=True)
STAGED_NOTEBOOK = STAGE / NOTEBOOK.name
STAGED_NOTEBOOK.write_text(nbformat.writes(notebook), encoding="utf-8")
metadata = {
    "id": "trihuynhviprovcl/ds-spacing-sahi-inference-20261122",
    "title": "DS Spacing SAHI Inference 20261122",
    "code_file": NOTEBOOK.name,
    "language": "python",
    "kernel_type": "notebook",
    "is_private": False,
    "enable_gpu": True,
    "enable_internet": True,
    "machine_shape": "NvidiaTeslaT4",
    "dataset_sources": ["trihuynhviprovcl/dentalselfie-visible-alignment-v2/1"],
    "competition_sources": [],
    "kernel_sources": ["trihuynhviprovcl/ds-spacing-paper-recipe-yolo11m"],
}
(STAGE / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
print(f"Created {NOTEBOOK}")
print(f"Staged {STAGED_NOTEBOOK}")
print(f"Cells: {len(notebook.cells)}; code cells statically compiled and nbformat validated.")
