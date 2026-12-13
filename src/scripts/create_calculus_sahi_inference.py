"""Build a notebook comparing full-image and sliced calculus inference."""
from pathlib import Path
import json
import nbformat

root = Path(__file__).resolve().parents[2]
base = nbformat.read(root / 'notebooks/calculus/14_9s_calculus_grouped_yolov8s.ipynb', 4)
cells = base.cells[:7]
cells[0].source = '''# 14.17 - SAHI sliced inference on fixed calculus validation

Compare full-image inference with slicing-aided inference using the same YOLO11s checkpoint, validation annotations, confidence floor and COCO evaluator. SAHI combines overlapping crops and full-image predictions. Source photos were already 640 px. This measures a change in inference procedure, including additional runtime; it does not retrain the model. Reference: Akyon et al., 2022, https://arxiv.org/abs/2202.06934.'''
cells[1].source = '## 1. Install matching evaluation dependencies\nUse the pinned detector release and the SAHI and COCO evaluation libraries.'
cells[2].source = '%pip install -q ultralytics==8.3.228 sahi==0.11.36 pycocotools'
cells += [
    nbformat.v4.new_markdown_cell('''## 4. Verify the selected model
Use the 53.12% mAP50 checkpoint from the completed mosaic-0.5 run. Check its SHA-256 before inference. Both procedures use identical weights.'''),
    nbformat.v4.new_code_cell('''from sahi import AutoDetectionModel
from sahi.predict import get_prediction, get_sliced_prediction
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval
expected_weight = 'cb6bfc182835e011250a5aed8052b0b2abdd5fb2996037e2c5410ff43dcc62c5'
matches = [p for p in Path('/kaggle/input').rglob('best.pt') if hashlib.sha256(p.read_bytes()).hexdigest() == expected_weight]
assert len(matches) == 1, matches
detection_model = AutoDetectionModel.from_pretrained(model_type='ultralytics', model_path=str(matches[0]),
    confidence_threshold=.001, device='cuda:0', image_size=640)
print('Verified checkpoint:', matches[0], expected_weight)'''),
    nbformat.v4.new_markdown_cell('''## 5. Convert ground-truth boxes to COCO format
Read the same 239 frozen validation images. Each YOLO normalized box becomes an absolute COCO box. No test images are accessed.'''),
    nbformat.v4.new_code_cell('''images, annotations = [], []
for image_id, path in enumerate(sorted((target / 'images/val').iterdir()), 1):
    with Image.open(path) as im: width, height = im.size
    images.append(dict(id=image_id, file_name=str(path), width=width, height=height))
    label = target / 'labels/val' / (path.stem + '.txt')
    for line in label.read_text().splitlines():
        _, cx, cy, bw, bh = map(float, line.split())
        x, y, w, h = (cx-bw/2)*width, (cy-bh/2)*height, bw*width, bh*height
        annotations.append(dict(id=len(annotations)+1, image_id=image_id, category_id=1,
            bbox=[x,y,w,h], area=w*h, iscrowd=0))
assert len(images) == 239 and len(annotations) == 1498
coco_gt = COCO()
coco_gt.dataset = dict(info={}, images=images, annotations=annotations, categories=[dict(id=1,name='calculus')])
coco_gt.createIndex()
print('Validation images / boxes:', len(images), len(annotations))'''),
    nbformat.v4.new_markdown_cell('''## 6. Evaluate full images and overlapping slices
Use 384 px overlapping tiles at 20% overlap and include the full-image pass. Sliced inference uses NMS to merge duplicate predictions. The COCO evaluator and confidence floor are identical. Time is measured on Kaggle, not on the phone.'''),
    nbformat.v4.new_code_cell('''results, elapsed = {}, {}
for mode in ['full', 'sliced']:
    predictions = []
    start = time.monotonic()
    for index, item in enumerate(images, 1):
        if mode == 'full':
            output = get_prediction(item['file_name'], detection_model, verbose=0)
        else:
            output = get_sliced_prediction(item['file_name'], detection_model,
                slice_height=384, slice_width=384, overlap_height_ratio=.2, overlap_width_ratio=.2,
                perform_standard_pred=True, postprocess_type='NMS', postprocess_match_metric='IOU',
                postprocess_match_threshold=.5, verbose=0)
        for obj in output.object_prediction_list:
            predictions.append(dict(image_id=item['id'], category_id=1,
                bbox=obj.bbox.to_xywh(), score=float(obj.score.value)))
        if index % 50 == 0: print(mode, index, '/', len(images))
    elapsed[mode] = time.monotonic() - start
    assert predictions, mode
    coco_pred = coco_gt.loadRes(predictions)
    evaluator = COCOeval(coco_gt, coco_pred, 'bbox')
    evaluator.evaluate(); evaluator.accumulate(); evaluator.summarize()
    results[mode] = dict(map50_95=float(evaluator.stats[0]), map50=float(evaluator.stats[1]),
                         seconds=elapsed[mode], predictions=len(predictions))
    Path(f'/kaggle/working/{mode}_predictions.json').write_text(json.dumps(predictions))
print(json.dumps(results, indent=2))
Path('/kaggle/working/sahi_comparison.json').write_text(json.dumps(results, indent=2))''')]
notebook = nbformat.v4.new_notebook(cells=cells, metadata=base.metadata)
name = root / 'notebooks/calculus/14_17_calculus_sahi_inference.ipynb'
nbformat.write(notebook, name)
stage = root / '.venv/work/kaggle/calculus_sahi_inference'
stage.mkdir(parents=True, exist_ok=True)
nbformat.write(notebook, stage / name.name)
metadata = dict(id='trihuynhviprovcl/ds-calculus-sahi-inference-20261119',
    title='DS Calculus SAHI Inference 20261119', code_file=name.name, language='python',
    kernel_type='notebook', is_private=False, enable_gpu=True, enable_internet=True,
    machine_shape='NvidiaTeslaT4', dataset_sources=['singh868/multi-class-oral-disease-detection-dataset/1'],
    kernel_sources=['trihuynhviprovcl/dentalselfie-calculus-mosaic-half-20261119/1'],
    competition_sources=[])
(stage / 'kernel-metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
print(name)
