"""Prepare sliced-data and YOLO26 model experiments for calculus."""
from pathlib import Path
import json
import nbformat

root = Path(__file__).resolve().parents[2]
source = root / 'notebooks/calculus/14_13_calculus_yolo11s_mosaic_half.ipynb'
base = nbformat.read(source, 4)

sliced = nbformat.from_dict(base)
sliced.cells[0].source = '''# 14.15 - Sliced training for small calculus regions

Following the slicing-aided fine-tuning idea in Akyon et al. (2022), add four overlapping image crops per original training image while retaining full images. Validation remains the exact original full-image split. Cropping changes the number of optimizer steps per epoch; record this when interpreting the comparison. Source images are already 640 px, so crops enlarge existing information but do not restore lost detail. Source boxes are inherited, including their annotation limitations.'''
md = nbformat.v4.new_markdown_cell('''## 4. Build training crops after the split
Generate four 60%-width overlapping crops per training image. Intersect each annotated box with the crop and re-normalize the visible portion. Cropped boxes at the boundary are intentionally clipped and counted. All positive-area intersections are retained so visible annotation fragments do not silently become negatives. Crops inherit their original source split. Print retained counts and show sample images.''')
code = nbformat.v4.new_code_cell('''from PIL import ImageDraw
import csv
tile_root = Path('/tmp/calculus_sliced_v1')
shutil.copytree(target, tile_root, dirs_exist_ok=True)
original_images = sorted((target / 'images/train').iterdir())
tile_records = []
for original in original_images:
    label_file = target / 'labels/train' / (original.stem + '.txt')
    boxes = [list(map(float, row.split()))[1:5] for row in label_file.read_text().splitlines() if row.strip()]
    with Image.open(original) as opened:
        image = opened.convert('RGB')
    width, height = image.size
    crop_width, crop_height = round(width * .6), round(height * .6)
    for y in [0, height - crop_height]:
        for x in [0, width - crop_width]:
            clipped = []
            clipped_count = 0
            for cx, cy, bw, bh in boxes:
                left, top = (cx - bw/2) * width, (cy - bh/2) * height
                right, bottom = (cx + bw/2) * width, (cy + bh/2) * height
                x1, y1 = max(left, x), max(top, y)
                x2, y2 = min(right, x + crop_width), min(bottom, y + crop_height)
                if x2 <= x1 or y2 <= y1:
                    continue
                clipped_count += int(x1 > left or y1 > top or x2 < right or y2 < bottom)
                clipped.append(((x1+x2-2*x)/(2*crop_width), (y1+y2-2*y)/(2*crop_height),
                                (x2-x1)/crop_width, (y2-y1)/crop_height))
            tile_name = f'{original.stem}__tile_{x}_{y}'
            image.crop((x, y, x + crop_width, y + crop_height)).save(tile_root / 'images/train' / (tile_name + '.jpg'), quality=95)
            rows = [f'0 {cx:.8f} {cy:.8f} {bw:.8f} {bh:.8f}' for cx, cy, bw, bh in clipped]
            (tile_root / 'labels/train' / (tile_name + '.txt')).write_text('\\n'.join(rows) + ('\\n' if rows else ''))
            tile_records.append(dict(source=original.name, tile=tile_name, boxes=len(rows), clipped=clipped_count))
tile_frame = pd.DataFrame(tile_records)
tile_frame.to_csv('/kaggle/working/tile_manifest.csv', index=False)
print({'original_train': len(original_images), 'train_tiles': len(tile_frame),
       'tile_boxes': int(tile_frame.boxes.sum()), 'boundary_clipped_boxes': int(tile_frame.clipped.sum()),
       'empty_tiles': int((tile_frame.boxes == 0).sum())})
assert len(tile_frame) == 4 * len(original_images)
assert len(list((tile_root / 'images/val').iterdir())) == 239
target = tile_root
(target / 'data.yaml').write_text(f'path: {target}\\ntrain: images/train\\nval: images/val\\nnames:\\n  0: calculus\\n')
display(tile_frame.head())''')
sliced.cells[7:7] = [md, code]
sliced.cells[11].source = '''## 5. Train on original images plus crops
Use YOLO11s with the reference optimizer, augmentations and epoch cap. Additional training crops increase updates per epoch. Save checkpoint evidence.'''
sliced.cells[12].source = sliced.cells[12].source.replace("name='calculus_yolo11s_mosaic_half'", "name='calculus_yolo11s_sliced'")
sliced.cells[14].source = sliced.cells[14].source.replace('runs/calculus_yolo11s_mosaic_half', 'runs/calculus_yolo11s_sliced').replace("model='yolo11s-mosaic-half'", "model='yolo11s-sliced'")

modern = nbformat.from_dict(base)
modern.cells[0].source = '''# 14.16 - YOLO26s calculus detector comparison

Train the newer COCO-pretrained YOLO26s architecture on the same grouped source images. Architecture, pretrained checkpoint and Ultralytics version differ from YOLO11s. Other training settings are aligned. Test remains unopened.'''
modern.cells[1].source = '## 1. Install the detector environment\nYOLO26 requires a newer Ultralytics release; record the changed library as a comparison limitation.'
modern.cells[2].source = '%pip install -q ultralytics==8.4.183'
modern.cells[9].source = '## 5. Train YOLO26s\nKeep the grouped data, 640 px input, batch, optimizer, augmentation, seed and epoch cap aligned with YOLO11s.'
modern.cells[10].source = (modern.cells[10].source.replace("YOLO('yolo11s.pt')", "YOLO('yolo26s.pt')").replace("name='calculus_yolo11s_mosaic_half'", "name='calculus_yolo26s'"))
modern.cells[12].source = modern.cells[12].source.replace('runs/calculus_yolo11s_mosaic_half', 'runs/calculus_yolo26s').replace("model='yolo11s-mosaic-half'", "model='yolo26s'")

for notebook, tag in [(sliced, 'sliced'), (modern, 'yolo26s')]:
    name = f'14_{15 if tag == "sliced" else 16}_calculus_{tag}.ipynb'
    stage = root / f'.venv/work/kaggle/calculus_method_{tag}'
    stage.mkdir(parents=True, exist_ok=True)
    nbformat.write(notebook, root / 'notebooks/calculus' / name)
    nbformat.write(notebook, stage / name)
    metadata = dict(id=f'trihuynhviprovcl/ds-calculus-method-{tag}-20261119',
        title=f'DS Calculus Method {tag.title()} 20261119', code_file=name,
        language='python', kernel_type='notebook', is_private=False, enable_gpu=True,
        enable_internet=True, machine_shape='NvidiaTeslaT4',
        dataset_sources=['singh868/multi-class-oral-disease-detection-dataset/1'],
        competition_sources=[], kernel_sources=[])
    (stage / 'kernel-metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(name)
