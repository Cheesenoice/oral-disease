"""Create matched native-vs-test-time-augmentation Kaggle notebooks."""
from pathlib import Path
import nbformat

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = [
    {
        "stem": "16_50_spacing_tta_comparison",
        "title": "DS Spacing TTA Fixed 20261122",
        "kernel": "trihuynhviprovcl/ds-spacing-tta-fixed-20261122",
        "manifest": "38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b",
        "weights": "339f1ddcd097f5da1b71d6e785f17f420d7ec049884fdbdadc799a9a30c4d298",
        "dataset": "trihuynhviprovcl/dentalselfie-visible-alignment-v2/1",
        "kernel_source": "trihuynhviprovcl/ds-spacing-visible-specialist-26/1",
        "images": 477,
        "boxes": 215,
        "positive": 150,
        "class_name": "gap_or_spacing",
        "size": 640,
        "sample_id": "sample_id",
        "image_column": "image",
        "label_column": "label",
        "hash_image_column": "image_sha256",
        "hash_label_column": "label_sha256",
        "box_column": "gap_or_spacing_boxes",
        "split_counts": "{'train': 15034, 'valid': 477}",
    },
    {
        "stem": "16_51_crowding_tta_comparison",
        "title": "DS Crowding TTA Fixed 20261122",
        "kernel": "trihuynhviprovcl/ds-crowding-tta-fixed-20261122",
        "manifest": "44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488",
        "weights": "dadb715fa337c87093814733c5dd324e75306aeb52428c9536eec24460552753",
        "dataset": "trihuynhviprovcl/dentalselfie-crowding-gigikita-v1/1",
        "kernel_source": "trihuynhviprovcl/ds-crowding-fipdz-add-on-yolo26s-20261121/1",
        "images": 1357,
        "boxes": 1093,
        "positive": 571,
        "class_name": "crowded",
        "size": 640,
        "sample_id": "sample_id",
        "image_column": None,
        "label_column": None,
        "hash_image_column": None,
        "hash_label_column": None,
        "box_column": "target_boxes",
        "split_counts": "{'train': 5516, 'valid': 1357}",
    },
]

for c in CONFIGS:
    md = nbformat.v4.new_markdown_cell
    code = nbformat.v4.new_code_cell
    cells = [
        md(f"""# {c['title']}\n\n## Research question\n\nDoes built-in Ultralytics multi-scale test-time augmentation (TTA) improve localization for the current single-model {c['class_name']} detector on the complete, fixed validation split? This is an inference-method comparison: the checkpoint, image set, labels, confidence threshold, IoU threshold, evaluator and max detections are identical. TTA performs extra transformed forward passes; it does not train a new model.\n\n| Arm | Method |\n|---|---|\n| A | Native single-pass inference (`augment=False`) |\n| B | Ultralytics multi-scale/flip inference (`augment=True`) |\n\nThe primary report includes the full validation set. No examples are removed or selected by score. Source test remains unopened. The validation has been reused during development and is not a patient-independent clinical test. A TTA gain is useful only if the extra inference cost is reported and acceptable."""),
        md("## 1. Install and verify the fixed evaluation environment"),
        code("""%pip -q install ultralytics==8.4.183 pycocotools"""),
        md("## 2. Pin the manifest and checkpoint by SHA-256"),
        code(f"""from pathlib import Path
import hashlib, json, time, zipfile
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import torch, yaml
from PIL import Image
from IPython.display import display
from ultralytics import YOLO
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

EXPECTED_MANIFEST = '{c['manifest']}'
EXPECTED_WEIGHTS = '{c['weights']}'
EXPECTED_IMAGES = {c['images']}
EXPECTED_BOXES = {c['boxes']}
EXPECTED_POSITIVE_IMAGES = {c['positive']}
CLASS_NAME = '{c['class_name']}'
IMGSZ = {c['size']}
assert torch.cuda.is_available(), 'Kaggle GPU runtime is required.'
print({{'gpu': torch.cuda.get_device_name(0), 'torch': torch.__version__,
       'ultralytics': __import__('ultralytics').__version__}})
assert 'T4' in torch.cuda.get_device_name(0)

INPUT_ROOT = Path('/kaggle/input')
manifest_paths = [p for p in INPUT_ROOT.rglob('manifest.csv')
                  if hashlib.sha256(p.read_bytes()).hexdigest() == EXPECTED_MANIFEST]
if manifest_paths:
    assert len(manifest_paths) == 1, manifest_paths
    DATA_ROOT = manifest_paths[0].parent
else:
    candidates = []
    for archive in INPUT_ROOT.rglob('*.zip'):
        try:
            with zipfile.ZipFile(archive) as zf:
                for member in zf.namelist():
                    if member.endswith('manifest.csv') and hashlib.sha256(zf.read(member)).hexdigest() == EXPECTED_MANIFEST:
                        candidates.append(archive)
                        break
        except zipfile.BadZipFile:
            continue
    assert len(candidates) == 1, candidates
    DATA_ROOT = Path('/kaggle/working/alignment_data')
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(candidates[0]) as zf:
        zf.extractall(DATA_ROOT)

manifest_path = DATA_ROOT / 'manifest.csv'
assert hashlib.sha256(manifest_path.read_bytes()).hexdigest() == EXPECTED_MANIFEST
manifest = pd.read_csv(manifest_path)
print({{'manifest_sha256': EXPECTED_MANIFEST, 'manifest_split_counts': manifest.split.value_counts().to_dict(),
       'source_test_opened': False}})
assert manifest.split.value_counts().to_dict() == {c['split_counts']}

weight_matches = [p for p in INPUT_ROOT.rglob('best.pt')
                  if hashlib.sha256(p.read_bytes()).hexdigest() == EXPECTED_WEIGHTS]
assert weight_matches, 'The pinned best.pt checkpoint is missing or has the wrong SHA-256.'
WEIGHTS = sorted(weight_matches, key=str)[0]
MODEL = YOLO(str(WEIGHTS))
print({{'checkpoint': str(WEIGHTS), 'checkpoint_sha256': EXPECTED_WEIGHTS}})"""),
        md("## 3. Verify the complete validation image-label pairs"),
        code("""IMAGE_DIR = DATA_ROOT / 'valid' / 'images'
LABEL_DIR = DATA_ROOT / 'valid' / 'labels'
image_paths = sorted(p for p in IMAGE_DIR.iterdir() if p.is_file())
assert len(image_paths) == EXPECTED_IMAGES
records, annotations = [], []
for image_id, image_path in enumerate(image_paths, start=1):
    label_path = LABEL_DIR / f'{image_path.stem}.txt'
    assert label_path.is_file(), image_path
    with Image.open(image_path) as im:
        width, height = im.size
    target = []
    for line in label_path.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        parts = line.split()
        assert len(parts) == 5 and parts[0] in {'0', '1'}
        values = np.asarray([float(v) for v in parts[1:]], dtype=np.float64)
        assert np.isfinite(values).all() and np.all((values >= 0) & (values <= 1))
        if int(parts[0]) == 0:
            target.append(values)
            xc, yc, bw, bh = values
            x, y, box_w, box_h = (xc-bw/2)*width, (yc-bh/2)*height, bw*width, bh*height
            annotations.append({'id': len(annotations)+1, 'image_id': image_id, 'category_id': 1,
                                'bbox': [x, y, box_w, box_h], 'area': box_w*box_h, 'iscrowd': 0})
    records.append({'id': image_id, 'path': image_path, 'width': width, 'height': height,
                    'target_boxes': len(target)})
assert len(annotations) == EXPECTED_BOXES
assert sum(r['target_boxes'] > 0 for r in records) == EXPECTED_POSITIVE_IMAGES
images = [{'id': r['id'], 'file_name': r['path'].name, 'width': r['width'], 'height': r['height']} for r in records]
gt = COCO(); gt.dataset = {'info': {}, 'images': images, 'annotations': annotations,
                            'categories': [{'id': 1, 'name': CLASS_NAME}]}; gt.createIndex()
print({'validation_images': len(images), 'positive_images': EXPECTED_POSITIVE_IMAGES,
       'target_boxes': len(annotations), 'source_test_opened': False})"""),
        md("## 4. Define one COCO evaluator for both arms\n\nUse the standard COCO IoU thresholds from 0.50 through 0.95 and maxDets 100. This avoids the invalid `-1` AP75 caused by a floating-point exact-match issue in an earlier evaluation. Both arms use precisely the same ground truth and image IDs."),
        code("""ALL_IMAGE_IDS = [r['id'] for r in records]
IOU_THRESHOLDS = np.asarray([0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95])
PREDICT = {'imgsz': IMGSZ, 'conf': 0.001, 'iou': 0.70, 'max_det': 300, 'device': 0, 'verbose': False}
WARMUP = 3

def predict_arm(augment):
    rows, per_image_seconds = [], []
    for idx, record in enumerate(records, start=1):
        started = time.perf_counter()
        result = MODEL.predict(str(record['path']), augment=augment, **PREDICT)[0]
        per_image_seconds.append(time.perf_counter() - started)
        if result.boxes is not None and len(result.boxes):
            for box, score in zip(result.boxes.xyxy.cpu().numpy(), result.boxes.conf.cpu().numpy()):
                x1, y1, x2, y2 = map(float, box)
                rows.append({'image_id': record['id'], 'category_id': 1,
                             'bbox': [x1, y1, max(0., x2-x1), max(0., y2-y1)], 'score': float(score)})
        if idx % 200 == 0:
            print({'augment': augment, 'completed': idx, 'predictions': len(rows)}, flush=True)
    return rows, float(sum(per_image_seconds))

warmup_image = np.zeros((IMGSZ, IMGSZ, 3), dtype=np.uint8)
for augmentation in (False, True):
    for _ in range(WARMUP):
        MODEL.predict(warmup_image, augment=augmentation, **PREDICT)
print({'warmup_runs_per_arm': WARMUP, 'warmup_excluded_from_timing': True,
       'predict_settings': PREDICT, 'tta': 'Ultralytics augment=True'})"""),
        md("## 5. Run native and TTA inference"),
        code("""native_predictions, native_seconds = predict_arm(augment=False)
tta_predictions, tta_seconds = predict_arm(augment=True)
print({'native_predictions': len(native_predictions), 'native_seconds': native_seconds,
       'tta_predictions': len(tta_predictions), 'tta_seconds': tta_seconds,
       'tta_latency_ratio': tta_seconds / max(native_seconds, 1e-9)})"""),
        md("## 6. Score both arms on all validation images"),
        code("""def evaluate(predictions):
    if not predictions:
        return {'mAP50': 0.0, 'mAP50_95': 0.0, 'AP75': 0.0}
    detections = gt.loadRes(predictions)
    evaluator = COCOeval(gt, detections, 'bbox')
    evaluator.params.imgIds = ALL_IMAGE_IDS
    evaluator.params.iouThrs = IOU_THRESHOLDS.copy()
    evaluator.params.maxDets = [1, 10, 100]
    evaluator.evaluate(); evaluator.accumulate(); evaluator.summarize()
    return {'mAP50': float(evaluator.stats[1]), 'mAP50_95': float(evaluator.stats[0]),
            'AP75': float(evaluator.stats[2])}

results = {
    'native_single_pass': {**evaluate(native_predictions), 'seconds': native_seconds,
                           'predictions': len(native_predictions)},
    'tta_multiscale_flip': {**evaluate(tta_predictions), 'seconds': tta_seconds,
                            'predictions': len(tta_predictions)},
}
summary = {
    'experiment': CLASS_NAME + '_tta_comparison', 'class': CLASS_NAME,
    'manifest_sha256': EXPECTED_MANIFEST, 'checkpoint_sha256': EXPECTED_WEIGHTS,
    'validation_images': len(images), 'validation_positive_images': EXPECTED_POSITIVE_IMAGES,
    'validation_boxes': len(annotations), 'source_test_opened': False,
    'patient_independence_verified': False, 'validation_reused_for_development': True,
    'source_negative_labels_clinically_verified': False,
    'imgsz': IMGSZ, 'predict_settings': PREDICT, 'warmup_runs_per_arm_excluded': WARMUP,
    'iou_thresholds': IOU_THRESHOLDS.tolist(), 'results': results,
}
Path('/kaggle/working/summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
Path('/kaggle/working/native_predictions.json').write_text(json.dumps(native_predictions), encoding='utf-8')
Path('/kaggle/working/tta_predictions.json').write_text(json.dumps(tta_predictions), encoding='utf-8')
print(json.dumps(summary, indent=2))"""),
        md("## 7. Visualize the metric and latency tradeoff"),
        code("""table = pd.DataFrame([
    {'arm': name, 'mAP50': values['mAP50'], 'mAP50-95': values['mAP50_95'],
     'AP75': values['AP75'], 'seconds': values['seconds'],
     'seconds_per_image': values['seconds'] / len(images)}
    for name, values in results.items()
]).set_index('arm')
display(table.style.format('{:.4f}'))
ax = table[['mAP50', 'mAP50-95']].plot(kind='bar', ylim=(0, 1), ylabel='COCO AP', grid=True,
                                        figsize=(8, 4), rot=0)
ax2 = ax.twinx(); table['seconds_per_image'].plot(ax=ax2, color='black', marker='o', linestyle='--')
ax2.set_ylabel('seconds per image'); plt.tight_layout(); plt.show()
delta = {metric: results['tta_multiscale_flip'][metric] - results['native_single_pass'][metric]
         for metric in ['mAP50', 'mAP50_95', 'AP75']}
print({'delta_tta_minus_native': delta,
       'latency_ratio': results['tta_multiscale_flip']['seconds'] / max(results['native_single_pass']['seconds'], 1e-9)})"""),
        md("## Interpretation guardrails\n\n- The primary result is the complete locked validation set; no quality-filtered result replaces it.\n- This is an inference-time method comparison, not retraining or external clinical validation.\n- Report both mAP and latency. A metric gain is not automatically worth the extra compute or phone battery.\n- If TTA does not improve the chosen metric consistently, retain native single-pass inference.\n- The source test was not attached; patient independence and clinical completeness remain unverified."),
    ]
    notebook = nbformat.v4.new_notebook(cells=cells)
    notebook.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.11"},
    }
    nbformat.validate(notebook)
    for cell in cells:
        if cell.cell_type == "code" and not cell.source.startswith("%"):
            compile(cell.source, c["stem"], "exec")
    out = ROOT / "notebooks" / "alignment" / f"{c['stem']}.ipynb"
    out.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(notebook, out)
    stage = ROOT / ".venv" / "work" / "kaggle" / c["stem"]
    stage.mkdir(parents=True, exist_ok=True)
    nbformat.write(notebook, stage / out.name)
    meta = {
        "id": c["kernel"], "title": c["title"], "code_file": out.name,
        "language": "python", "kernel_type": "notebook", "is_private": False,
        "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": [c["dataset"]], "competition_sources": [],
        "kernel_sources": [c["kernel_source"]],
    }
    (stage / "kernel-metadata.json").write_text(__import__("json").dumps(meta, indent=2), encoding="utf-8")
    print(out, stage)




