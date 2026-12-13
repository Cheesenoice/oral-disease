"""Create controlled additional-data and staged-transfer calculus experiments."""
from pathlib import Path
import json
import nbformat

root = Path(__file__).resolve().parents[2]
source = root / 'notebooks/calculus/14_13_calculus_yolo11s_mosaic_half.ipynb'
manifest_hash = 'b590dc294bd0a6ca0e62b3d8fb07bc3bc43ad730542906014c99cbc6a1ef6fcd'
for tag in ['mixed', 'transfer']:
    notebook = nbformat.read(source, 4)
    notebook.cells[0].source = f'''# 14.20 {tag} - Screened calculus source experiment

Use 66 positive close-up crops from 19 source-name groups after SIFT and flip screening against the fixed validation set. This screen cannot prove independence, and source annotations may be incomplete or inconsistent. The source train and source validation images are used for training; no source test image or label is used. Source test bytes were read during a prior ZIP integrity check. Validation remains the original 239 full images. The {tag} arm is exploratory and uses one seed.'''
    new_md = nbformat.v4.new_markdown_cell('''## 4. Verify and stage the external positive crops
Locate the published archive or extracted mount, verify the frozen manifest and every image/label checksum, and display the source-image count. Only previously screened groups are used.''')
    new_code = nbformat.v4.new_code_cell(f'''import zipfile
addon_hash = '{manifest_hash}'
candidates = [p for p in Path('/kaggle/input').rglob('manifest.json') if hashlib.sha256(p.read_bytes()).hexdigest() == addon_hash]
if candidates:
    assert len(candidates) == 1
    addon_source = candidates[0].parent
else:
    archives = list(Path('/kaggle/input').rglob('screened_calculus.zip'))
    assert len(archives) == 1, archives
    addon_source = Path('/tmp/calculus_oralhygiene_source')
    addon_source.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archives[0]) as z: z.extractall(addon_source)
payload_addon = (addon_source / 'manifest.json').read_bytes()
assert hashlib.sha256(payload_addon).hexdigest() == addon_hash
addon_manifest = json.loads(payload_addon)
assert addon_manifest['train_images'] == 66 and addon_manifest['source_names'] == 19
addon_target = Path('/tmp/calculus_oralhygiene_staged')
for section in ['images/train', 'labels/train']: (addon_target / section).mkdir(parents=True, exist_ok=True)
for record in addon_manifest['records']:
    image = addon_source / 'images/train' / record['image_name']
    label = addon_source / 'labels/train' / record['label_name']
    assert hashlib.sha256(image.read_bytes()).hexdigest() == record['image_sha256']
    assert hashlib.sha256(label.read_bytes()).hexdigest() == record['label_sha256']
    shutil.copyfile(image, addon_target / 'images/train' / image.name)
    shutil.copyfile(label, addon_target / 'labels/train' / label.name)
print('Verified 66 external positive crops from 19 source-name groups')
display(pd.DataFrame(addon_manifest['records']).groupby('source_split').size())''')
    notebook.cells[7:7] = [new_md, new_code]
    if tag == 'mixed':
        notebook.cells[11].source = '''## 5. Combine source images for training
Add the 66 checked crops to the original 350 training images and keep the 239 validation images fixed. The additional samples change the number of optimizer steps per epoch.'''
        notebook.cells.insert(12, nbformat.v4.new_code_cell('''for section in ['images/train','labels/train']:
    for file in (addon_target / section).iterdir():
        destination = target / section / file.name
        assert not destination.exists(), destination
        shutil.copyfile(file, destination)
print('Mixed training images:', len(list((target / 'images/train').iterdir())))
assert len(list((target / 'images/train').iterdir())) == 416'''))
        train_index, result_index = 13, 15
    else:
        notebook.cells[11].source = '''## 5. Adapt to external crops then fine-tune on the original training images
The first stage runs 20 epochs on the 66 external crops. The second stage initializes from its best checkpoint and trains on the original 350 images for 60 epochs. Both stages use the same fixed validation for development. The larger training budget is an intentional method change.'''
        notebook.cells.insert(12, nbformat.v4.new_code_cell('''external_yaml = Path('/tmp/calculus_external_stage.yaml')
external_yaml.write_text(f"train: {addon_target / 'images/train'}\\nval: {target / 'images/val'}\\nnames:\\n  0: calculus\\n")
external_model = YOLO('yolo11s.pt')
external_model.train(data=str(external_yaml), epochs=20, patience=0, imgsz=640, batch=16,
    device=0, workers=2, seed=42, deterministic=True, optimizer='AdamW', lr0=.001,
    weight_decay=.0005, mosaic=.5, close_mosaic=10, mixup=0, degrees=0,
    translate=.1, scale=.5, fliplr=.5, flipud=0, hsv_h=.015, hsv_s=.7, hsv_v=.4,
    project='/kaggle/working/runs', name='calculus_external_pretrain', save=True, plots=True)
external_best = Path('/kaggle/working/runs/calculus_external_pretrain/weights/best.pt')
assert external_best.exists()
print('External adaptation checkpoint:', external_best)'''))
        train_index, result_index = 13, 15
        notebook.cells[train_index].source = notebook.cells[train_index].source.replace("YOLO('yolo11s.pt')", 'YOLO(str(external_best))')
    notebook.cells[train_index].source = notebook.cells[train_index].source.replace("name='calculus_yolo11s_mosaic_half'", f"name='calculus_oralhygiene_{tag}'")
    notebook.cells[result_index].source = (notebook.cells[result_index].source
        .replace('runs/calculus_yolo11s_mosaic_half', f'runs/calculus_oralhygiene_{tag}')
        .replace("model='yolo11s-mosaic-half'", f"model='yolo11s-oralhygiene-{tag}'"))
    name = f'14_20_calculus_oralhygiene_{tag}.ipynb'
    stage = root / f'.venv/work/kaggle/calculus_oralhygiene_{tag}'
    stage.mkdir(parents=True, exist_ok=True)
    nbformat.write(notebook, root / 'notebooks/calculus' / name)
    nbformat.write(notebook, stage / name)
    metadata = dict(id=f'trihuynhviprovcl/ds-calculus-oral-hygiene-{tag}',
        title=f'DS Calculus Oral Hygiene {tag.title()}', code_file=name,
        language='python', kernel_type='notebook', is_private=False, enable_gpu=True,
        enable_internet=True, machine_shape='NvidiaTeslaT4',
        dataset_sources=['singh868/multi-class-oral-disease-detection-dataset/1',
                         'trihuynhviprovcl/dentalselfie-calculus-oralhygiene-screened/1'],
        competition_sources=[], kernel_sources=[])
    (stage / 'kernel-metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(name)
