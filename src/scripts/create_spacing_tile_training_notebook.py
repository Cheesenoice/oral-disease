"""Create a matched full-frame vs SAHI-style tile-training experiment."""
from pathlib import Path
import json
import os
import nbformat

ROOT = Path(__file__).resolve().parents[2]
NAME = "16_52_spacing_sliced_training_comparison.ipynb"
DEFAULT_OWNER = "trihuynhviprovcl"
KERNEL_SLUG = "ds-spacing-tile-training-20261122"
DATASET = "trihuynhviprovcl/dentalselfie-visible-alignment-v2/1"
MANIFEST = "38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b"
TRAIN_OVERLAP = ["d7f3e2f640c5c219cf0486d4", "cdd4842bb15ff4a10286b1d2",
                 "2d317bf73290741503a7b773", "84558726296547622c33c6cf"]
VALID_OVERLAP = ["ebb582d897abd9e1f55f4618", "1a279792c0f591cf6dabe546",
                 "f8c55f96a0c5d7e0fe735d32", "5b52ca77ecd22069f79c356d"]


def kaggle_owner() -> str:
    explicit = os.environ.get("KAGGLE_KERNEL_OWNER") or os.environ.get("KAGGLE_USERNAME")
    if explicit:
        return explicit.strip()
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi

        api = KaggleApi()
        api.authenticate()
        return api.config_values.get("username") or DEFAULT_OWNER
    except Exception:
        return DEFAULT_OWNER


KERNEL = f"{kaggle_owner()}/{KERNEL_SLUG}"

md = nbformat.v4.new_markdown_cell
code = nbformat.v4.new_code_cell
cells = [
    md("""# 16.52 - Full-frame training vs sliced training for spacing

## Research question

Does training on fixed overlapping mouth-image tiles help a detector localize the very small `gap_or_spacing` boxes, when tile inference is used consistently at evaluation? This addresses a limitation of 16.48: inference-only SAHI was applied to models trained on full frames and performed poorly. The 2022 SAHI paper proposes both sliced inference and slicing-aided fine-tuning; this notebook tests the training-time part on the dental source data. The paper's gains came from aerial imagery and are motivation only, not expected dental metrics. [SAHI paper](https://ieeexplore.ieee.org/abstract/document/9897990)

## Matched training arms

| Arm | Training input | Validation input | Initial weights |
|---|---|---|---|
| A - full frame | Original 512 px frames | Full 477-image frames | Same COCO-pretrained YOLO26s |
| B - tiles | 320 px crops, 2x2 fixed grid with overlap | Same full 477-image frames | Same COCO-pretrained YOLO26s |

Both training arms use the same cleaned 15,030 source-train IDs, preserve all 8,223 target boxes, use 15,030 samples per epoch, and train concurrently on separate T4 GPUs with the same seed and recipe. The crop arm assigns each target to one deterministic tile and samples negative tiles without reading validation/test labels. The four previously identified train-side duplicate counterparts are excluded in both arms. Primary evaluation uses all 477 fixed validation images; a predeclared 473-image known-pair sensitivity cohort is secondary. Source test is not attached or opened.

At inference, compare full-frame and four-tile predictions for both models, plus their fixed NMS fusion. Report latency with all mAP metrics. No images or labels are selected by model score."""),
    md("## 1. Install the pinned training/evaluation packages and check T4 x2"),
    code("""%pip -q install ultralytics==8.4.183 pycocotools"""),
    md("## 2. Verify the frozen manifest, complete files, and split locks"),
    code(f"""from pathlib import Path
import hashlib, json, os, random, shutil, subprocess, sys, time, zipfile
import numpy as np, pandas as pd, matplotlib.pyplot as plt, torch, yaml
from PIL import Image, ImageDraw
from IPython.display import display
from ultralytics import YOLO
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

EXPECTED_MANIFEST = '{MANIFEST}'
TRAIN_OVERLAP_IDS = set({TRAIN_OVERLAP!r})
VALID_OVERLAP_IDS = set({VALID_OVERLAP!r})
EXPECTED_COUNTS = {{'train': 15034, 'valid': 477}}
EXPECTED_TRAIN_CLEAN = 15030
EXPECTED_VALID_BOXES = 215
EXPECTED_TRAIN_BOXES = 8223
assert torch.cuda.is_available() and torch.cuda.device_count() >= 2
GPU_NAMES = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
assert all('T4' in name for name in GPU_NAMES[:2]), GPU_NAMES
print({{'gpus': GPU_NAMES, 'torch': torch.__version__, 'ultralytics': __import__('ultralytics').__version__}})

INPUT_ROOT = Path('/kaggle/input')
matches = [p for p in INPUT_ROOT.rglob('manifest.csv')
           if hashlib.sha256(p.read_bytes()).hexdigest() == EXPECTED_MANIFEST]
if matches:
    assert len(matches) == 1, matches
    SOURCE_ROOT = matches[0].parent
else:
    archives = []
    for archive in INPUT_ROOT.rglob('*.zip'):
        try:
            with zipfile.ZipFile(archive) as zf:
                if any(n.endswith('manifest.csv') and hashlib.sha256(zf.read(n)).hexdigest() == EXPECTED_MANIFEST
                       for n in zf.namelist()):
                    archives.append(archive)
        except zipfile.BadZipFile:
            continue
    assert len(archives) == 1, archives
    SOURCE_ROOT = Path('/kaggle/working/source_data')
    SOURCE_ROOT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archives[0]) as zf:
        zf.extractall(SOURCE_ROOT)

manifest_path = SOURCE_ROOT / 'manifest.csv'
assert hashlib.sha256(manifest_path.read_bytes()).hexdigest() == EXPECTED_MANIFEST
manifest = pd.read_csv(manifest_path, dtype={{'sample_id': str}})
assert manifest.split.value_counts().to_dict() == EXPECTED_COUNTS
assert not (SOURCE_ROOT / 'test').exists(), 'Source test must not be present or opened.'
assert TRAIN_OVERLAP_IDS.issubset(set(manifest.loc[manifest.split == 'train', 'sample_id']))
assert VALID_OVERLAP_IDS.issubset(set(manifest.loc[manifest.split == 'valid', 'sample_id']))
print({{'source_root': str(SOURCE_ROOT), 'manifest_sha256': EXPECTED_MANIFEST,
       'split_counts': manifest.split.value_counts().to_dict(), 'source_test_opened': False}})"""),
    md("## 3. Materialize a clean, one-class train and the unchanged full validation\n\nVerify every image and label against the manifest hashes. Remove only the four documented train-side frame copies; keep all 477 primary validation images. Class 1 (`malposition_present`) is omitted from this spacing-only task, never converted into a spacing box."),
    code("""WORK = Path('/kaggle/working/spacing_tile_experiment')
if WORK.exists(): shutil.rmtree(WORK)
STD_ROOT = WORK / 'full_frame'
TILE_ROOT = WORK / 'tiles'
VALID_ROOT = WORK / 'fixed_validation'
(VALID_ROOT / 'images').mkdir(parents=True, exist_ok=True)
(VALID_ROOT / 'labels').mkdir(parents=True, exist_ok=True)
for root in (STD_ROOT, TILE_ROOT):
    (root / 'train/images').mkdir(parents=True, exist_ok=True)
    (root / 'train/labels').mkdir(parents=True, exist_ok=True)
    (root / 'valid/images').mkdir(parents=True, exist_ok=True)
    (root / 'valid/labels').mkdir(parents=True, exist_ok=True)

def verified_class0_label(row, output_path):
    image_src = SOURCE_ROOT / row.image
    label_src = SOURCE_ROOT / row.label
    assert hashlib.sha256(image_src.read_bytes()).hexdigest() == row.image_sha256
    label_bytes = label_src.read_bytes()
    assert hashlib.sha256(label_bytes).hexdigest() == row.label_sha256
    keep = []
    for line in label_bytes.decode('utf-8').splitlines():
        if not line.strip():
            continue
        parts = line.split()
        assert len(parts) == 5 and parts[0] in {'0', '1'}
        values = np.asarray([float(v) for v in parts[1:]], dtype=np.float64)
        assert np.isfinite(values).all() and np.all((values >= 0) & (values <= 1))
        if parts[0] == '0':
            keep.append('0 ' + ' '.join(parts[1:]))
    assert len(keep) == int(row.gap_or_spacing_boxes)
    output_path.write_text(('\\n'.join(keep) + '\\n') if keep else '', encoding='utf-8')
    return keep

clean_train = manifest[(manifest.split == 'train') & (~manifest.sample_id.isin(TRAIN_OVERLAP_IDS))].copy()
valid_rows = manifest[manifest.split == 'valid'].copy().sort_values('sample_id')
IMAGE_BY_ID = dict(zip(clean_train.sample_id, clean_train.image))
train_box_count = 0
for row in clean_train.itertuples(index=False):
    image_src = SOURCE_ROOT / row.image
    target = STD_ROOT / 'train/images' / Path(row.image).name
    target.symlink_to(image_src)
    lines = verified_class0_label(row, STD_ROOT / 'train/labels' / f'{target.stem}.txt')
    train_box_count += len(lines)
    # The crop arm reads the same verified original and labels in the next cell.
for row in valid_rows.itertuples(index=False):
    image_src = SOURCE_ROOT / row.image
    image_out = VALID_ROOT / 'images' / Path(row.image).name
    image_out.symlink_to(image_src)
    verified_class0_label(row, VALID_ROOT / 'labels' / f'{image_out.stem}.txt')
assert len(clean_train) == EXPECTED_TRAIN_CLEAN and train_box_count == EXPECTED_TRAIN_BOXES
assert len(valid_rows) == 477 and sum(int(x) for x in valid_rows.gap_or_spacing_boxes) == EXPECTED_VALID_BOXES
print({'clean_train_images': len(clean_train), 'train_boxes': train_box_count,
       'validation_images': len(valid_rows), 'validation_boxes': EXPECTED_VALID_BOXES,
       'source_test_opened': False})"""),
    md("## 4. Generate the fixed 2x2 crop-training set\n\nEach 512 px source frame has four 320 px crops at origins (0, 0), (192, 0), (0, 192), and (192, 192), giving 40% overlap. Every target box is assigned to exactly one crop that contains its center and has the most context; its coordinates are clipped to the crop boundary and renormalized. Negative crops are selected deterministically from source-negative frames so the crop arm has exactly 15,030 train images per epoch, matching the full-frame arm. If some positive frames contribute boxes to multiple tiles, a corresponding number of negative frames is omitted. The operation reads train only."),
    code("""TILE_SIZE = 320
ORIGINS = [(0, 0), (192, 0), (0, 192), (192, 192)]
random.seed(42)
positive_tiles, negative_candidates = [], []
positive_box_ids = []

def tile_for_box(box):
    x1, y1, x2, y2 = box
    cx, cy = (x1+x2)/2, (y1+y2)/2
    candidates = []
    for tile_index, (x0, y0) in enumerate(ORIGINS):
        if x0 <= cx < x0+TILE_SIZE and y0 <= cy < y0+TILE_SIZE:
            margin = min(cx-x0, x0+TILE_SIZE-cx, cy-y0, y0+TILE_SIZE-cy)
            candidates.append((margin, -tile_index, tile_index))
    assert candidates, box
    return max(candidates)[2]

def source_boxes(label_path, width, height):
    output = []
    for line in label_path.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        _, xc, yc, bw, bh = map(float, line.split())
        output.append(((xc-bw/2)*width, (yc-bh/2)*height,
                       (xc+bw/2)*width, (yc+bh/2)*height))
    return output

for row in clean_train.itertuples(index=False):
    image_path = SOURCE_ROOT / row.image
    label_path = STD_ROOT / 'train/labels' / f'{Path(row.image).stem}.txt'
    with Image.open(image_path) as source:
        image = source.convert('RGB')
    assert image.size == (512, 512), (row.sample_id, image.size)
    boxes = source_boxes(label_path, *image.size)
    if not boxes:
        # One reproducible crop per negative frame; each source negative remains represented.
        tile_index = int(hashlib.sha256(row.sample_id.encode()).hexdigest()[:8], 16) % 4
        negative_candidates.append((row.sample_id, tile_index))
        continue
    assigned = {i: [] for i in range(4)}
    for box_id, box in enumerate(boxes):
        assigned[tile_for_box(box)].append((box_id, box))
    for tile_index, tile_boxes in assigned.items():
        if tile_boxes:
            positive_tiles.append((row.sample_id, tile_index, tile_boxes))
            positive_box_ids.extend((row.sample_id, box_id) for box_id, _ in tile_boxes)

assert len(positive_box_ids) == EXPECTED_TRAIN_BOXES
negative_needed = EXPECTED_TRAIN_CLEAN - len(positive_tiles)
assert 0 <= negative_needed <= len(negative_candidates), {'positive_tiles': len(positive_tiles), 'negative_needed': negative_needed}
negative_selected = sorted(negative_candidates, key=lambda item: hashlib.sha256((item[0] + str(item[1])).encode()).hexdigest())[:negative_needed]
train_crop_items = [(item, True) for item in positive_tiles] + [((sample_id, tile_index, []), False) for sample_id, tile_index in negative_selected]
assert len(train_crop_items) == EXPECTED_TRAIN_CLEAN

crop_manifest = []
for index, (item, positive) in enumerate(train_crop_items):
    sample_id, tile_index, tile_boxes = item
    source_name = IMAGE_BY_ID[sample_id]
    with Image.open(SOURCE_ROOT / source_name) as source:
        image = source.convert('RGB')
    x0, y0 = ORIGINS[tile_index]
    crop = image.crop((x0, y0, x0+TILE_SIZE, y0+TILE_SIZE))
    name = f'{sample_id}_t{tile_index}.jpg'
    image_out = TILE_ROOT / 'train/images' / name
    crop.save(image_out, quality=95)
    label_lines = []
    for box_id, (x1, y1, x2, y2) in tile_boxes:
        local = [max(0., x1-x0), max(0., y1-y0), min(TILE_SIZE, x2-x0), min(TILE_SIZE, y2-y0)]
        bx1, by1, bx2, by2 = local
        assert bx2 > bx1 and by2 > by1
        xc, yc, bw, bh = ((bx1+bx2)/2/TILE_SIZE, (by1+by2)/2/TILE_SIZE,
                           (bx2-bx1)/TILE_SIZE, (by2-by1)/TILE_SIZE)
        label_lines.append(f'0 {xc:.8f} {yc:.8f} {bw:.8f} {bh:.8f}')
    label_out = TILE_ROOT / 'train/labels' / f'{Path(name).stem}.txt'
    label_out.write_text(('\\n'.join(label_lines) + '\\n') if label_lines else '', encoding='utf-8')
    crop_manifest.append({'crop': name, 'source_id': sample_id, 'tile_index': tile_index,
                          'x0': x0, 'y0': y0, 'positive_tile': positive,
                          'target_boxes': len(tile_boxes), 'image_sha256': hashlib.sha256(image_out.read_bytes()).hexdigest(),
                          'label_sha256': hashlib.sha256(label_out.read_bytes()).hexdigest()})

crop_manifest = pd.DataFrame(crop_manifest)
assert len(crop_manifest) == EXPECTED_TRAIN_CLEAN
assert int(crop_manifest.target_boxes.sum()) == EXPECTED_TRAIN_BOXES
crop_manifest.to_csv(TILE_ROOT / 'crop_manifest.csv', index=False)
for root in (STD_ROOT, TILE_ROOT):
    yaml.safe_dump({'path': str(root), 'train': 'train/images', 'val': str(VALID_ROOT / 'images'),
                    'nc': 1, 'names': ['gap_or_spacing']},
                   open(root / 'data.yaml', 'w', encoding='utf-8'), sort_keys=False)
display(crop_manifest.groupby('positive_tile').agg(images=('crop','count'), boxes=('target_boxes','sum')))
print({'tile_size': TILE_SIZE, 'overlap_px': 128, 'crop_train_images': len(crop_manifest),
       'positive_tiles': int(crop_manifest.positive_tile.sum()),
       'negative_tiles': int((~crop_manifest.positive_tile).sum()),
       'target_boxes_preserved': int(crop_manifest.target_boxes.sum()),
       'source_test_opened': False})"""),
    md("## 5. Inspect crop labels before training\n\nThe displayed examples are randomly sampled from the generated train crops using a fixed seed. Red boxes are the transformed source boxes. This checks crop geometry and normalization; it is not a clinical relabeling step."),
    code("""preview_rows = crop_manifest.sample(min(12, len(crop_manifest)), random_state=20261122).reset_index(drop=True)
fig, axes = plt.subplots(3, 4, figsize=(14, 10))
for ax, row in zip(axes.flat, preview_rows.itertuples(index=False)):
    image = Image.open(TILE_ROOT / 'train/images' / row.crop).convert('RGB')
    draw = ImageDraw.Draw(image)
    label = TILE_ROOT / 'train/labels' / f'{Path(row.crop).stem}.txt'
    for line in label.read_text(encoding='utf-8').splitlines():
        _, xc, yc, bw, bh = map(float, line.split())
        draw.rectangle(((xc-bw/2)*TILE_SIZE, (yc-bh/2)*TILE_SIZE,
                        (xc+bw/2)*TILE_SIZE, (yc+bh/2)*TILE_SIZE), outline='red', width=2)
    ax.imshow(image); ax.set_title(f'{row.crop} / boxes={row.target_boxes}', fontsize=7); ax.axis('off')
plt.tight_layout(); plt.show()"""),
    md("## 6. Train both matched arms concurrently on separate T4 GPUs\n\nBoth arms start from the same YOLO26s COCO checkpoint, use the same one-class validation and training recipe, and exclude the same four known train-side counterparts. A bounded five-hour epoch-boundary guard and periodic checkpoints protect the Kaggle session. The source-frame arm is the matched control; crop-based training is the only planned method difference. Save the exact resolved arguments and checkpoint hashes."),
    code("""# Resolve the pretrained checkpoint once before starting two workers.
_ = YOLO('yolo26s.pt')
PRETRAINED = Path('yolo26s.pt')
assert PRETRAINED.is_file()
PRETRAINED_SHA256 = hashlib.sha256(PRETRAINED.read_bytes()).hexdigest()
WORKER = WORK / 'train_worker.py'
WORKER.write_text(r'''import argparse, hashlib, json, time
from pathlib import Path
from ultralytics import YOLO
import torch
p=argparse.ArgumentParser();p.add_argument('--arm',required=True);p.add_argument('--device',required=True);p.add_argument('--data',required=True);p.add_argument('--weights',required=True);a=p.parse_args()
assert torch.cuda.is_available()
started=time.monotonic();model=YOLO(a.weights)
def guard(trainer):
    if time.monotonic()-started >= 5*3600:
        trainer.stop=True;print('Five-hour epoch-boundary guard reached',flush=True)
model.add_callback('on_train_epoch_end',guard)
result=model.train(data=a.data,epochs=60,patience=10,imgsz=640,batch=16,device=int(a.device),workers=2,
    seed=42,deterministic=True,optimizer='AdamW',lr0=0.001,weight_decay=0.0005,mosaic=0.5,close_mosaic=10,
    project='/kaggle/working/runs',name=a.arm,save=True,save_period=5,plots=True,verbose=True)
run=Path('/kaggle/working/runs')/a.arm;best=run/'weights/best.pt'
assert best.is_file(),best
receipt={'arm':a.arm,'gpu':torch.cuda.get_device_name(int(a.device)),'epochs_completed':len(list(__import__('csv').reader((run/'results.csv').open())))-1,
         'best_sha256':hashlib.sha256(best.read_bytes()).hexdigest(),'elapsed_seconds':time.monotonic()-started}
(run/'worker_summary.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt),flush=True)
''', encoding='utf-8')
data_paths = {'full_frame': STD_ROOT / 'data.yaml', 'sliced_train': TILE_ROOT / 'data.yaml'}
processes, log_handles = {}, {}
for arm, device in [('full_frame', 0), ('sliced_train', 1)]:
    log_path = WORK / f'{arm}_train.log'
    log_handle = log_path.open('w', encoding='utf-8')
    command = [sys.executable, str(WORKER), '--arm', arm, '--device', str(device),
               '--data', str(data_paths[arm]), '--weights', str(PRETRAINED)]
    processes[arm] = subprocess.Popen(command, stdout=log_handle, stderr=subprocess.STDOUT)
    log_handles[arm] = log_handle
    print({'started': arm, 'device': device, 'pid': processes[arm].pid, 'log': str(log_path)}, flush=True)

deadline = time.monotonic() + 6.5*3600
last_report = time.monotonic()
while any(p.poll() is None for p in processes.values()):
    if time.monotonic() > deadline:
        for p in processes.values():
            if p.poll() is None: p.terminate()
        raise TimeoutError('Six-and-a-half-hour controller limit reached; inspect logs/checkpoints before resuming.')
    time.sleep(60)
    if time.monotonic() - last_report >= 300:
        states = {}
        for arm, process in processes.items():
            log_handles[arm].flush()
            lines = (WORK / f'{arm}_train.log').read_text(encoding='utf-8', errors='replace').splitlines()
            states[arm] = {'returncode': process.poll(), 'last_log_lines': lines[-4:]}
        print(states, flush=True); last_report = time.monotonic()
for handle in log_handles.values(): handle.close()
exit_codes = {arm: process.returncode for arm, process in processes.items()}
print({'exit_codes': exit_codes})
assert all(code == 0 for code in exit_codes.values()), exit_codes
print('Both training workers completed.')"""),
    md("## 7. Verify best checkpoints and visualize training histories"),
    code("""RUNS = Path('/kaggle/working/runs')
checkpoints, histories, worker_summaries = {}, {}, {}
for arm in ('full_frame', 'sliced_train'):
    run = RUNS / arm
    checkpoint = run / 'weights/best.pt'
    history = pd.read_csv(run / 'results.csv')
    history.columns = history.columns.str.strip()
    worker_summary = json.loads((run / 'worker_summary.json').read_text())
    assert checkpoint.is_file() and len(history) == worker_summary['epochs_completed']
    assert hashlib.sha256(checkpoint.read_bytes()).hexdigest() == worker_summary['best_sha256']
    checkpoints[arm] = checkpoint; histories[arm] = history; worker_summaries[arm] = worker_summary
    print(arm, worker_summary, 'best_weights_bytes', checkpoint.stat().st_size)
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for arm, history in histories.items():
    axes[0].plot(history['epoch'], history['metrics/mAP50(B)'], label=arm)
    axes[1].plot(history['epoch'], history['metrics/mAP50-95(B)'], label=arm)
axes[0].set_title('Training validation mAP50'); axes[1].set_title('Training validation mAP50-95')
for ax in axes: ax.grid(True); ax.legend(); ax.set_xlabel('epoch')
plt.tight_layout(); plt.show()"""),
    md("## 8. Build the fixed COCO ground truth and one common evaluator\n\nThe primary cohort contains all 477 source validation images and 215 spacing boxes. A separate sensitivity cohort removes only the four predeclared validation counterparts. Both are derived before scoring. Use exact decimal IoU thresholds, including 0.75, and standard `maxDets=100` summaries."),
    code("""records, coco_images, coco_annotations = [], [], []
for image_id, row in enumerate(valid_rows.itertuples(index=False), start=1):
    path = VALID_ROOT / 'images' / Path(row.image).name
    label = VALID_ROOT / 'labels' / f'{path.stem}.txt'
    with Image.open(path) as im: width, height = im.size
    records.append({'id': image_id, 'sample_id': row.sample_id, 'path': path,
                    'label': label, 'width': width, 'height': height})
    coco_images.append({'id': image_id, 'file_name': path.name, 'width': width, 'height': height})
    for line in label.read_text(encoding='utf-8').splitlines():
        if not line.strip(): continue
        _, xc, yc, bw, bh = map(float, line.split())
        x, y, w, h = (xc-bw/2)*width, (yc-bh/2)*height, bw*width, bh*height
        coco_annotations.append({'id': len(coco_annotations)+1, 'image_id': image_id, 'category_id': 1,
                                 'bbox': [x,y,w,h], 'area':w*h, 'iscrowd':0})
assert len(records) == 477 and len(coco_annotations) == 215
gt = COCO(); gt.dataset = {'info':{}, 'images':coco_images, 'annotations':coco_annotations,
                           'categories':[{'id':1,'name':'gap_or_spacing'}]}; gt.createIndex()
primary_ids = {r['id'] for r in records}
sensitivity_ids = {r['id'] for r in records if r['sample_id'] not in VALID_OVERLAP_IDS}
assert len(sensitivity_ids) == 473
IOU = np.asarray([0.50,0.55,0.60,0.65,0.70,0.75,0.80,0.85,0.90,0.95])

def evaluate(predictions, image_ids):
    if not predictions: return {'mAP50':0.0,'mAP50_95':0.0,'AP75':0.0}
    evaluator = COCOeval(gt, gt.loadRes(predictions), 'bbox')
    evaluator.params.imgIds = sorted(image_ids); evaluator.params.iouThrs = IOU.copy()
    evaluator.params.maxDets = [1,10,100]
    evaluator.evaluate(); evaluator.accumulate(); evaluator.summarize()
    return {'mAP50':float(evaluator.stats[1]),'mAP50_95':float(evaluator.stats[0]),'AP75':float(evaluator.stats[2])}
print({'primary_images':len(records),'primary_boxes':len(coco_annotations),
       'sensitivity_images':len(sensitivity_ids),'source_test_opened':False})"""),
    md("## 9. Predict full frames and fixed overlapping tiles\n\nUse the same inference size and prediction threshold for every checkpoint. Tile origins and NMS are fixed before scoring. The 320 px tile is resized to 640 px; predicted boxes are mapped back to the original 512 px frame. A pure deterministic class-agnostic NMS at IoU 0.55 merges tile overlaps. Hybrid means one full-frame pass plus the four tiles; its cost is reported."),
    code("""def image_predictions(model, record, tiled=False):
    path=record['path']; image=Image.open(path).convert('RGB')
    entries=[]; elapsed=0.0
    views=[(None,0,0)]
    if tiled: views=[(image.crop((x0,y0,x0+TILE_SIZE,y0+TILE_SIZE)),x0,y0) for x0,y0 in ORIGINS]
    for view,x0,y0 in views:
        source=view if view is not None else str(path)
        if torch.cuda.is_available(): torch.cuda.synchronize()
        start=time.perf_counter()
        pred=model.predict(source,imgsz=640,conf=0.001,iou=0.70,max_det=300,device=0,verbose=False)[0]
        if torch.cuda.is_available(): torch.cuda.synchronize()
        elapsed += time.perf_counter()-start
        if pred.boxes is None: continue
        for box,score in zip(pred.boxes.xyxy.cpu().numpy(),pred.boxes.conf.cpu().numpy()):
            x1,y1,x2,y2=map(float,box); x1+=x0; x2+=x0; y1+=y0; y2+=y0
            x1=max(0.,min(record['width'],x1)); x2=max(0.,min(record['width'],x2))
            y1=max(0.,min(record['height'],y1)); y2=max(0.,min(record['height'],y2))
            if x2>x1 and y2>y1: entries.append([x1,y1,x2,y2,float(score)])
    return entries,elapsed

def nms_rows(rows, threshold=0.55, limit=300):
    rows=sorted(rows,key=lambda x:x[4],reverse=True); kept=[]
    while rows and len(kept)<limit:
        best=rows.pop(0); kept.append(best)
        ax1,ay1,ax2,ay2=best[:4]; area_a=max(0,ax2-ax1)*max(0,ay2-ay1); remain=[]
        for row in rows:
            bx1,by1,bx2,by2=row[:4]; inter=max(0,min(ax2,bx2)-max(ax1,bx1))*max(0,min(ay2,by2)-max(ay1,by1))
            area_b=max(0,bx2-bx1)*max(0,by2-by1); union=area_a+area_b-inter
            if union<=0 or inter/union<=threshold: remain.append(row)
        rows=remain
    return kept

def to_coco(rows, image_id):
    return [{'image_id':image_id,'category_id':1,
             'bbox':[x1,y1,x2-x1,y2-y1],'score':score} for x1,y1,x2,y2,score in rows]

PREDICTIONS={name:[] for name in ['baseline_full','baseline_tiles','tile_model_full',
                                  'tile_model_tiles','tile_model_hybrid']}
TIMES={name:0.0 for name in PREDICTIONS}
baseline=YOLO(str(checkpoints['full_frame']))
tile_model=YOLO(str(checkpoints['sliced_train']))
for j,record in enumerate(records,1):
    b_full,t=image_predictions(baseline,record,False); TIMES['baseline_full']+=t
    b_tile,t=image_predictions(baseline,record,True); TIMES['baseline_tiles']+=t
    c_full,t=image_predictions(tile_model,record,False); TIMES['tile_model_full']+=t
    c_tile,t=image_predictions(tile_model,record,True); TIMES['tile_model_tiles']+=t
    hybrid=nms_rows(c_full+c_tile)
    for key,rows in [('baseline_full',b_full),('baseline_tiles',nms_rows(b_tile)),
                     ('tile_model_full',c_full),('tile_model_tiles',nms_rows(c_tile)),
                     ('tile_model_hybrid',hybrid)]:
        PREDICTIONS[key].extend(to_coco(rows,record['id']))
    if j%50==0: print({'completed':j,'images':len(records)},flush=True)
TIMES['tile_model_hybrid']=TIMES['tile_model_full']+TIMES['tile_model_tiles']
del baseline,tile_model
"""),
    md("## 10. Evaluate the full and sensitivity cohorts, then save evidence"),
    code("""summary_results={}
for arm,predictions in PREDICTIONS.items():
    summary_results[arm]={
        'primary_477':evaluate(predictions,primary_ids),
        'known_pair_sensitivity_473':evaluate(predictions,sensitivity_ids),
        'total_inference_seconds':TIMES[arm],
        'seconds_per_primary_image':TIMES[arm]/len(records),
        'prediction_count':len(predictions),
    }
summary={
    'experiment':'matched_full_frame_vs_sliced_training_spacing',
    'manifest_sha256':EXPECTED_MANIFEST,
    'pretrained_checkpoint_sha256':PRETRAINED_SHA256,
    'train_overlap_ids_removed':sorted(TRAIN_OVERLAP_IDS),
    'train_images_per_arm':EXPECTED_TRAIN_CLEAN,
    'train_target_boxes_per_arm':EXPECTED_TRAIN_BOXES,
    'tile_train_images':len(crop_manifest),
    'tile_train_positive_images':int(crop_manifest.positive_tile.sum()),
    'tile_size':TILE_SIZE,'tile_origins':ORIGINS,
    'validation_primary':{'images':477,'boxes':215},
    'validation_sensitivity':{'images':473,'boxes':213},
    'source_test_opened':False,'patient_independence_verified':False,
    'source_negative_labels_clinically_verified':False,
    'training_workers':worker_summaries,
    'checkpoint_sha256':{arm:worker_summaries[arm]['best_sha256'] for arm in worker_summaries},
    'results':summary_results,
}
OUT=Path('/kaggle/working/spacing_tile_results');OUT.mkdir(exist_ok=True)
(OUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
(OUT/'crop_manifest.csv').write_bytes((TILE_ROOT/'crop_manifest.csv').read_bytes())
for arm,predictions in PREDICTIONS.items():
    (OUT/f'{arm}_predictions.json').write_text(json.dumps(predictions),encoding='utf-8')
for arm,checkpoint in checkpoints.items():
    shutil.copy2(checkpoint,OUT/f'{arm}_best.pt')
    run_dir=RUNS/arm
    for filename in ('results.csv','args.yaml','worker_summary.json'):
        shutil.copy2(run_dir/filename,OUT/f'{arm}_{filename}')
    shutil.copy2(WORK/f'{arm}_train.log',OUT/f'{arm}_train.log')
table=pd.DataFrame([{'arm':arm,'mAP50':values['primary_477']['mAP50'],
                     'mAP50-95':values['primary_477']['mAP50_95'],
                     'AP75':values['primary_477']['AP75'],
                     'seconds/image':values['seconds_per_primary_image']}
                    for arm,values in summary_results.items()]).set_index('arm')
display(table.style.format('{:.4f}'))
print(json.dumps(summary,indent=2))"""),
    md("""## Decision rules and limitations

- Primary result is the full fixed 477-image validation. Report the 473-image known-pair cohort as a sensitivity analysis only.
- A tile-model improvement is promoted only if full validation improves and the latency/extra crop pipeline is acceptable. Keep the native full-frame arm as control.
- The source-negative labels are not clinically adjudicated; patient independence is unavailable; both validations are reused during development.
- The experiment tests a SAHI-style sliced fine-tuning hypothesis on one dental data source. It is not a reproduction of the aerial-image paper.
- No test images are attached. No clinical diagnostic claim is supported."""),
]

notebook = nbformat.v4.new_notebook(cells=cells)
notebook.metadata = {"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},
                     "language_info":{"name":"python","version":"3.11"}}
nbformat.validate(notebook)
for cell in cells:
    if cell.cell_type == 'code' and not cell.source.startswith('%'):
        compile(cell.source, NAME, 'exec')
out = ROOT / 'notebooks' / 'alignment' / NAME
nbformat.write(notebook,out)
stage = ROOT / '.venv' / 'work' / 'kaggle' / 'spacing_sliced_training'
stage.mkdir(parents=True,exist_ok=True)
nbformat.write(notebook,stage/NAME)
metadata={"id":KERNEL,"title":"DS Spacing Tile Training 20261122","code_file":NAME,
          "language":"python","kernel_type":"notebook","is_private":False,
          "enable_gpu":True,"enable_internet":True,"machine_shape":"NvidiaTeslaT4",
          "dataset_sources":[DATASET],"competition_sources":[],"kernel_sources":[]}
(stage/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
print(out,stage)
