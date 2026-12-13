"""Build a fixed-split WBF comparison for the current crowding finalists."""

from pathlib import Path
import json

import nbformat


ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK_NAME = "16_49_crowding_current_wbf_comparison.ipynb"
STAGE = ROOT / ".venv/work/kaggle/crowding_current_wbf"

md = nbformat.v4.new_markdown_cell
code = nbformat.v4.new_code_cell
notebook = nbformat.v4.new_notebook()
notebook.cells = [
    md("""# 16.49 - Current crowding finalists: single models vs WBF

Compare the frozen YOLO26s baseline, the YOLO26s model trained with the screened FIPDZ train-only add-on, and their equal-weight Weighted Boxes Fusion (WBF) ensemble. All arms use the same complete 1,357-image GigiKita validation, fixed checkpoint hashes, prediction settings and COCO evaluator. This is a development validation reused during model selection; patient independence is unverified and the source test remains unopened. WBF is an inference-time ensemble, not a new trained model, and its two-model latency is reported."""),
    md("## 1. Install and import the fixed evaluation stack"),
    code("""%pip -q install ultralytics==8.4.183 ensemble-boxes==1.0.9 pycocotools"""),
    code("""from pathlib import Path
import hashlib, json, time, zipfile
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import torch
from PIL import Image
from ultralytics import YOLO
from ensemble_boxes import weighted_boxes_fusion
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

assert torch.cuda.is_available(), 'This comparison is configured for a Kaggle GPU runtime.'
print('GPU:', torch.cuda.get_device_name(0))
print('Ultralytics:', __import__('ultralytics').__version__)"""),
    md("## 2. Verify the locked dataset and materialize only validation inputs\nThe manifest fingerprint is fixed. Read only the prepared `valid` directory and verify its image-label pairing and target-box count; do not attach, extract, or inspect source test data."),
    code("""EXPECTED_MANIFEST_SHA256 = '44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488'
EXPECTED_IMAGES = 1357
EXPECTED_BOXES = 1093
input_root = Path('/kaggle/input')
manifests = [p for p in input_root.rglob('manifest.csv') if hashlib.sha256(p.read_bytes()).hexdigest() == EXPECTED_MANIFEST_SHA256]
if manifests:
    assert len(manifests) == 1, manifests
    data_root = manifests[0].parent
else:
    zip_candidates = list(input_root.rglob('*.zip'))
    matching_archives = []
    for archive in zip_candidates:
        try:
            with zipfile.ZipFile(archive) as zf:
                if any(member.endswith('manifest.csv') and hashlib.sha256(zf.read(member)).hexdigest() == EXPECTED_MANIFEST_SHA256 for member in zf.namelist()):
                    matching_archives.append(archive)
        except zipfile.BadZipFile:
            continue
    assert len(matching_archives) == 1, f'Expected one verified dataset archive, found {matching_archives}'
    data_root = Path('/kaggle/working/crowding_dataset')
    data_root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(matching_archives[0]) as zf:
        zf.extractall(data_root)

summary = json.loads((data_root / 'split_summary.json').read_text())
assert summary['source_test_opened'] is False
assert not (data_root / 'test').exists()
image_dir, label_dir = data_root / 'valid/images', data_root / 'valid/labels'
image_paths = sorted(p for p in image_dir.iterdir() if p.is_file())
assert len(image_paths) == EXPECTED_IMAGES
box_count = 0
for image_path in image_paths:
    label_path = label_dir / f'{image_path.stem}.txt'
    assert label_path.is_file(), image_path.name
    for line in label_path.read_text().splitlines():
        parts = line.split()
        assert len(parts) == 5 and int(parts[0]) == 0, (image_path.name, line)
        values = np.asarray([float(x) for x in parts[1:]])
        assert np.isfinite(values).all() and ((values >= 0) & (values <= 1)).all(), (image_path.name, line)
        box_count += 1
assert box_count == EXPECTED_BOXES, box_count
print({'manifest_sha256': EXPECTED_MANIFEST_SHA256, 'validation_images': len(image_paths), 'target_boxes': box_count, 'source_test_opened': False})"""),
    md("## 3. Load the two pinned YOLO26s checkpoints\nThe checkpoints are resolved by content hash from the attached Kaggle kernel outputs. Repeated identical copies are allowed; a missing or mismatched hash stops the notebook."),
    code("""EXPECTED_WEIGHTS = {
    'yolo26s_base_seed42': '296059d6710fce00674fc93813506a9c29600a8c51e6be2faf84a1c782454893',
    'yolo26s_fipdz_addon_seed42': 'dadb715fa337c87093814733c5dd324e75306aeb52428c9536eec24460552753',
}
weight_paths = {}
models = {}
all_weight_files = list(input_root.rglob('best.pt'))
for model_name, expected_sha in EXPECTED_WEIGHTS.items():
    matches = [path for path in all_weight_files if hashlib.sha256(path.read_bytes()).hexdigest() == expected_sha]
    assert matches, f'Could not find checkpoint matching {model_name}: {expected_sha}'
    weight_paths[model_name] = sorted(matches, key=lambda p: str(p))[0]
    models[model_name] = YOLO(str(weight_paths[model_name]))
    print(model_name, weight_paths[model_name], expected_sha)"""),
    md("## 4. Build COCO ground truth from the same locked validation labels\nEvery validation image is included. Source-negative images remain unverified negatives under the dataset annotation policy; this is reported as a limitation."),
    code("""images, annotations = [], []
image_id_by_name = {}
for image_id, path in enumerate(image_paths, start=1):
    with Image.open(path) as image:
        width, height = image.size
    image_id_by_name[path.name] = image_id
    images.append({'id': image_id, 'file_name': path.name, 'width': width, 'height': height})
    label_path = label_dir / f'{path.stem}.txt'
    for line in label_path.read_text().splitlines():
        _, cx, cy, bw, bh = map(float, line.split())
        x, y, box_w, box_h = (cx-bw/2)*width, (cy-bh/2)*height, bw*width, bh*height
        annotations.append({'id': len(annotations)+1, 'image_id': image_id, 'category_id': 1,
                            'bbox': [x, y, box_w, box_h], 'area': box_w*box_h, 'iscrowd': 0})
assert len(images) == EXPECTED_IMAGES and len(annotations) == EXPECTED_BOXES
coco_gt = COCO()
coco_gt.dataset = {'info': {}, 'images': images, 'annotations': annotations,
                   'categories': [{'id': 1, 'name': 'crowding'}]}
coco_gt.createIndex()
print('COCO ground truth:', len(images), 'images /', len(annotations), 'boxes')"""),
    md("## 5. Run matched inference for each model\nUse 640 px, confidence floor 0.01, NMS IoU 0.70, maximum 300 predictions and the same GPU for both models. Run three dummy-image warmups per model outside the timed validation loop to avoid counting first-call initialization. Record elapsed inference time rather than hiding the deployment cost."),
    code("""PREDICT_SETTINGS = {'imgsz': 640, 'conf': 0.01, 'iou': 0.70, 'max_det': 300, 'device': 0, 'verbose': False}
WARMUP_RUNS = 3
raw = {name: {} for name in models}
inference_seconds = {}
for model_name, model in models.items():
    warmup_image = np.zeros((640, 640, 3), dtype=np.uint8)
    for _ in range(WARMUP_RUNS):
        model.predict(warmup_image, **PREDICT_SETTINGS)
    start = time.monotonic()
    for index, path in enumerate(image_paths, start=1):
        pred = model.predict(str(path), **PREDICT_SETTINGS)[0]
        image = next(item for item in images if item['id'] == image_id_by_name[path.name])
        boxes = pred.boxes.xyxy.cpu().numpy()
        scores = pred.boxes.conf.cpu().numpy()
        width, height = image['width'], image['height']
        normalized = boxes / np.array([width, height, width, height])
        keep = ((normalized[:, 2] > normalized[:, 0]) & (normalized[:, 3] > normalized[:, 1])
                & np.isfinite(normalized).all(axis=1))
        raw[model_name][image_id_by_name[path.name]] = (normalized[keep], scores[keep])
        if index % 200 == 0:
            print(model_name, index, '/', len(image_paths))
    inference_seconds[model_name] = time.monotonic() - start
print('Inference seconds:', inference_seconds)"""),
    md("## 6. Form equal-weight WBF predictions\nWBF uses IoU 0.55 and skips boxes below 0.01, matching the prior project protocol. This setting is reported as a fixed method comparison; do not tune it against these metrics in this run."),
    code("""method_predictions = {name: [] for name in models}
method_predictions['wbf_base_plus_addon'] = []
fusion_start = time.monotonic()
model_names = list(models)
for image in images:
    image_id = image['id']
    width, height = image['width'], image['height']
    member_boxes = [raw[name][image_id][0].tolist() for name in model_names]
    member_scores = [raw[name][image_id][1].tolist() for name in model_names]
    fused_boxes, fused_scores, _ = weighted_boxes_fusion(
        member_boxes, member_scores, [[0] * len(scores) for scores in member_scores],
        weights=[1.0, 1.0], iou_thr=0.55, skip_box_thr=0.01,
    )
    for name in models:
        boxes, scores = raw[name][image_id]
        for box, score in zip(boxes, scores):
            x1, y1, x2, y2 = box
            method_predictions[name].append({'image_id': image_id, 'category_id': 1,
                'bbox': [float(x1*width), float(y1*height), float((x2-x1)*width), float((y2-y1)*height)],
                'score': float(score)})
    for box, score in zip(fused_boxes, fused_scores):
        x1, y1, x2, y2 = box
        method_predictions['wbf_base_plus_addon'].append({'image_id': image_id, 'category_id': 1,
            'bbox': [float(x1*width), float(y1*height), float((x2-x1)*width), float((y2-y1)*height)],
            'score': float(score)})
fusion_seconds = time.monotonic() - fusion_start
print('WBF post-processing seconds:', round(fusion_seconds, 3))"""),
    md("## 7. Evaluate all three arms with one COCO evaluator\nThe comparison is valid only within this run: same image set, labels, checkpoint family, inference settings and evaluator. Report mAP50 and mAP50-95 alongside inference latency."),
    code("""results = {}
for method, predictions in method_predictions.items():
    assert predictions, method
    evaluator = COCOeval(coco_gt, coco_gt.loadRes(predictions), 'bbox')
    evaluator.evaluate(); evaluator.accumulate(); evaluator.summarize()
    members = [method] if method in models else model_names
    results[method] = {
        'map50': float(evaluator.stats[1]),
        'map50_95': float(evaluator.stats[0]),
        'model_inference_seconds': float(sum(inference_seconds[name] for name in members)),
        'fusion_seconds': float(fusion_seconds if method == 'wbf_base_plus_addon' else 0.0),
        'predictions': len(predictions),
        'members': members,
    }

summary = {
    'experiment': 'crowding_current_yolo26s_vs_equal_weight_wbf',
    'validation_manifest_sha256': EXPECTED_MANIFEST_SHA256,
    'validation_images': len(images), 'validation_boxes': len(annotations),
    'source_test_opened': False, 'patient_independence_verified': False,
    'source_negative_labels_clinically_verified': False,
    'validation_reused_for_development': True,
    'predict_settings': PREDICT_SETTINGS,
    'gpu_warmup_runs_per_model_excluded_from_timing': WARMUP_RUNS,
    'wbf': {'weights': [1.0, 1.0], 'iou_thr': 0.55, 'skip_box_thr': 0.01},
    'checkpoint_sha256': EXPECTED_WEIGHTS,
    'results': results,
}
Path('/kaggle/working/summary.json').write_text(json.dumps(summary, indent=2))
for method, predictions in method_predictions.items():
    Path(f'/kaggle/working/{method}_predictions.json').write_text(json.dumps(predictions))
print(json.dumps(summary, indent=2))"""),
    md("## 8. Visualize the matched comparison\nThis chart shows only the common full validation set. The ensemble result, if higher, must be interpreted alongside its larger inference cost and lower deployability."),
    code("""comparison = pd.DataFrame([
    {'method': name, 'mAP50': values['map50'], 'mAP50-95': values['map50_95'],
     'inference_s': values['model_inference_seconds'] + values['fusion_seconds']}
    for name, values in results.items()
]).set_index('method')
display(comparison.style.format({'mAP50':'{:.3f}', 'mAP50-95':'{:.3f}', 'inference_s':'{:.1f}'}))
comparison[['mAP50', 'mAP50-95']].plot(kind='bar', ylim=(0, 1), ylabel='COCO AP', grid=True, rot=15, figsize=(9, 4))
plt.tight_layout(); plt.show()"""),
    md("## Interpretation guardrails\n- Primary result: full fixed validation, not a quality-selected subset.\n- WBF is useful only if a metric gain justifies approximately doubled model inference cost.\n- A validation gain is not an external clinical-performance claim; no patient-independent test was opened.\n- Keep both single-model results even if WBF wins. Do not adjust the validation membership, labels, or WBF threshold after seeing these results."""),
]
notebook.metadata = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.11"},
}
nbformat.validate(notebook)
for cell in notebook.cells:
    if cell.cell_type == "code" and not cell.source.startswith("%"):
        compile(cell.source, NOTEBOOK_NAME, "exec")

STAGE.mkdir(parents=True, exist_ok=True)
nbformat.write(notebook, ROOT / "notebooks/alignment" / NOTEBOOK_NAME)
nbformat.write(notebook, STAGE / NOTEBOOK_NAME)
metadata = {
    "id": "trihuynhviprovcl/ds-crowding-current-yolo26s-wbf-20261122",
    "title": "DS Crowding Current YOLO26s WBF 20261122",
    "code_file": NOTEBOOK_NAME,
    "language": "python",
    "kernel_type": "notebook",
    "is_private": False,
    "enable_gpu": True,
    "enable_internet": True,
    "machine_shape": "NvidiaTeslaT4",
    "dataset_sources": ["trihuynhviprovcl/dentalselfie-crowding-gigikita-v1/1"],
    "competition_sources": [],
    "kernel_sources": [
        "trihuynhviprovcl/ds-crowding-yolo26s-v1/1",
        "trihuynhviprovcl/ds-crowding-fipdz-add-on-yolo26s-20261121/1",
    ],
}
(STAGE / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
print(f"Created {NOTEBOOK_NAME} and Kaggle staging at {STAGE}")
