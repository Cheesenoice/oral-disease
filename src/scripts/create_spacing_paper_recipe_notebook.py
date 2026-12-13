"""Create the fixed-split, paper-motivated YOLO11m spacing experiment."""

from pathlib import Path
import json

import nbformat


ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK = ROOT / "notebooks/alignment/16_43_spacing_paper_recipe_yolo11m.ipynb"
STAGE = ROOT / ".venv/work/kaggle/spacing_paper_recipe"

cells = [
    nbformat.v4.new_markdown_cell("""# 16.43 - Paper-motivated YOLO11m recipe for spacing

This is one controlled, high-resolution recipe comparison for the source label `gap_or_spacing`. It uses only the fixed train and validation partitions, removes four visually confirmed duplicate train frames, and preserves every validation image. It does not use or mount the source test split."""),
    nbformat.v4.new_markdown_cell("""## Research question and interpretation

The clean YOLO26s retrain did not improve the YOLO11s reference. This experiment changes a substantial method block based on Nebiaj et al. (2026): COCO-pretrained YOLO11m, 960-pixel input, a longer training budget, AdamW, RandAugment and restrained color/geometric augmentation. The paper reports 91.0% AP50 for spacing on its own standardized, single-center dataset; its images are not public, its test cohort and annotations differ, and that score is not an expected result here. This is a paper-motivated transfer experiment, not an exact reproduction.

Primary outcome: mAP50 on the complete fixed 477-image source validation. Secondary checks: mAP50-95 and the predeclared 473-image sensitivity cohort that excludes the four known validation counterparts. The validation has been reused during development, is not patient-verified, and is not an independent test. The 70-80% mAP50 target remains aspirational. Treat this recipe as useful only if it improves on the matched YOLO11s baseline without a material mAP50-95 loss."""),
    nbformat.v4.new_markdown_cell("## 1. Verify the runtime, fixed seed and GPU allocation"),
    nbformat.v4.new_code_cell("""import hashlib, json, random, shutil, time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import yaml
from PIL import Image, ImageDraw
import matplotlib.pyplot as plt
from IPython.display import display

SEED = 42
random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)
torch.cuda.manual_seed_all(SEED)
GPU_NAMES = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
print({'torch': torch.__version__, 'cuda': torch.version.cuda, 'gpus': GPU_NAMES})
assert torch.cuda.is_available() and GPU_NAMES, 'A Kaggle GPU is required.'
assert all('T4' in name for name in GPU_NAMES), GPU_NAMES
"""),
    nbformat.v4.new_markdown_cell("""## 2. Verify manifest, source split and duplicate exclusions

Resolve the exact published manifest by hash. The four adjudicated training duplicates are removed from both the dataframe and the staged image list. Validation membership remains fixed; the source test directory must not be present."""),
    nbformat.v4.new_code_cell("""EXPECTED_MANIFEST = '38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b'
TRAIN_OVERLAP_IDS = {
    'd7f3e2f640c5c219cf0486d4', 'cdd4842bb15ff4a10286b1d2',
    '2d317bf73290741503a7b773', '84558726296547622c33c6cf',
}
VALID_OVERLAP_IDS = {
    'ebb582d897abd9e1f55f4618', '1a279792c0f591cf6dabe546',
    'f8c55f96a0c5d7e0fe735d32', '5b52ca77ecd22069f79c356d',
}
BASELINE_SHA256 = 'd238b1fa2496648c08e4aae42dce655df7087d55d1c4795fd3f51aaa130720a1'
manifest_paths = [p for p in Path('/kaggle/input').rglob('manifest.csv')
                  if hashlib.sha256(p.read_bytes()).hexdigest() == EXPECTED_MANIFEST]
assert len(manifest_paths) == 1, manifest_paths
SOURCE_ROOT = manifest_paths[0].parent
manifest = pd.read_csv(manifest_paths[0], dtype={'sample_id': str, 'group_id_sha256_20': str})
assert len(manifest) == 15511 and manifest.sample_id.is_unique
assert manifest.groupby('split').size().to_dict() == {'train': 15034, 'valid': 477}
assert not (SOURCE_ROOT / 'test').exists()
assert VALID_OVERLAP_IDS.issubset(set(manifest.loc[manifest.split == 'valid', 'sample_id']))
train_groups = set(manifest.loc[manifest.split == 'train', 'group_id_sha256_20'])
valid_groups = set(manifest.loc[manifest.split == 'valid', 'group_id_sha256_20'])
assert not train_groups.intersection(valid_groups)
excluded = manifest[(manifest.split == 'train') & manifest.sample_id.isin(TRAIN_OVERLAP_IDS)]
assert len(excluded) == 4 and int(excluded.gap_or_spacing_boxes.sum()) == 2
manifest = manifest[~((manifest.split == 'train') & manifest.sample_id.isin(TRAIN_OVERLAP_IDS))].copy()
assert manifest.groupby('split').size().to_dict() == {'train': 15030, 'valid': 477}
print({'manifest_sha256': EXPECTED_MANIFEST, 'clean_train_images': 15030,
       'clean_train_gap_boxes': int(manifest.loc[manifest.split == 'train', 'gap_or_spacing_boxes'].sum()),
       'fixed_validation_images': 477,
       'fixed_validation_gap_boxes': int(manifest.loc[manifest.split == 'valid', 'gap_or_spacing_boxes'].sum()),
       'excluded_train_ids': sorted(TRAIN_OVERLAP_IDS), 'source_test_opened': False,
       'patient_independence_verified': False})
display(manifest.groupby('split')[['gap_or_spacing_boxes', 'malposition_boxes']].sum())
"""),
    nbformat.v4.new_markdown_cell("""## 3. Build a one-class training view from verified rows

Each staged image is linked only if it remains in the filtered manifest; this prevents an excluded photo from becoming an unlabeled negative. Every source image and label is checked against the manifest SHA-256. Class 0 (`gap_or_spacing`) is retained and class 1 (`malposition_present`) is intentionally omitted from this one-class detector. Empty files mean only that the source provided no target box."""),
    nbformat.v4.new_code_cell("""DATA_ROOT = Path('/kaggle/working/spacing_paper_data')
if DATA_ROOT.exists():
    shutil.rmtree(DATA_ROOT)
counts = {}
for split in ['train', 'valid']:
    rows = manifest[manifest.split == split]
    images = DATA_ROOT / split / 'images'
    labels = DATA_ROOT / split / 'labels'
    images.mkdir(parents=True, exist_ok=True)
    labels.mkdir(parents=True, exist_ok=True)
    positives = boxes = 0
    for index, row in enumerate(rows.itertuples(), start=1):
        image_src, label_src = SOURCE_ROOT / row.image, SOURCE_ROOT / row.label
        assert hashlib.sha256(image_src.read_bytes()).hexdigest() == row.image_sha256
        raw_label = label_src.read_bytes()
        assert hashlib.sha256(raw_label).hexdigest() == row.label_sha256
        (images / image_src.name).symlink_to(image_src)
        target_lines = []
        for line in raw_label.decode('utf-8').splitlines():
            values = line.split()
            assert len(values) == 5
            if values[0] == '0':
                target_lines.append(' '.join(values))
            else:
                assert values[0] == '1'
        assert len(target_lines) == int(row.gap_or_spacing_boxes)
        (labels / f'{image_src.stem}.txt').write_text(
            ('\\n'.join(target_lines) + '\\n') if target_lines else '', encoding='utf-8')
        positives += bool(target_lines)
        boxes += len(target_lines)
        if index % 2500 == 0:
            print(split, index, '/', len(rows), flush=True)
    assert len(list(images.iterdir())) == len(rows) == len(list(labels.glob('*.txt')))
    counts[split] = {'images': len(rows), 'positive_images': int(positives), 'boxes': boxes}
assert counts == {
    'train': {'images': 15030, 'positive_images': 4782, 'boxes': 8223},
    'valid': {'images': 477, 'positive_images': 150, 'boxes': 215},
}
excluded_names = {Path(p).name for p in excluded.image}
assert excluded_names.isdisjoint({p.name for p in (DATA_ROOT / 'train/images').iterdir()})
DATA_YAML = Path('/kaggle/working/spacing_paper.yaml')
DATA_YAML.write_text(yaml.safe_dump({
    'path': str(DATA_ROOT), 'train': 'train/images', 'val': 'valid/images',
    'nc': 1, 'names': ['gap_or_spacing'],
}, sort_keys=False), encoding='utf-8')
print({'counts': counts, 'excluded_images_absent': len(excluded_names),
       'data_yaml': DATA_YAML.read_text()})
"""),
    nbformat.v4.new_markdown_cell("""## 4. Inspect target box placement before training

Draw several target boxes over the source images. This is an implementation check of the existing source annotation geometry, not a relabeling step."""),
    nbformat.v4.new_code_cell("""preview_rows = manifest[(manifest.split == 'train') & (manifest.gap_or_spacing_boxes > 0)].head(4)
fig, axes = plt.subplots(1, len(preview_rows), figsize=(16, 4))
for ax, row in zip(axes, preview_rows.itertuples()):
    image = Image.open(SOURCE_ROOT / row.image).convert('RGB')
    draw = ImageDraw.Draw(image)
    label = DATA_ROOT / 'train/labels' / f'{Path(row.image).stem}.txt'
    for line in label.read_text(encoding='utf-8').splitlines():
        _, x, y, w, h = map(float, line.split())
        draw.rectangle(((x-w/2)*image.width, (y-h/2)*image.height,
                        (x+w/2)*image.width, (y+h/2)*image.height), outline='lime', width=3)
    ax.imshow(image); ax.set_title(row.sample_id[:8]); ax.axis('off')
plt.tight_layout(); plt.show()
"""),
    nbformat.v4.new_markdown_cell("""## 5. Pin the training implementation

Use the same Ultralytics version as the existing aligned detector experiments. The paper's method is adapted to this one-class source task; its private data and code are not reproduced."""),
    nbformat.v4.new_code_cell("""%pip -q install ultralytics==8.4.183
import ultralytics
from ultralytics import YOLO
from ultralytics.cfg import DEFAULT_CFG
assert ultralytics.__version__ == '8.4.183'
assert DEFAULT_CFG.get('auto_augment') == 'randaugment'
print({'ultralytics': ultralytics.__version__, 'randaugment_supported': True})
"""),
    nbformat.v4.new_markdown_cell("""## 6. Train the paper-motivated YOLO11m recipe

The large changes are model family/scale, 960-pixel input and training recipe. Keep fixed seed and filtered training rows. A nine-hour callback guard leaves room in Kaggle's 12-hour session for matched evaluation and artifact collection. Periodic checkpoints are saved every ten epochs."""),
    nbformat.v4.new_code_cell("""RUN_ROOT = Path('/kaggle/working/runs/spacing_paper_recipe_yolo11m')
RUN_ROOT.mkdir(parents=True, exist_ok=True)
model = YOLO('yolo11m.pt')
train_start = time.monotonic()
MAX_TRAIN_HOURS = 9.0
def stop_after_guard(trainer):
    if time.monotonic() - train_start >= MAX_TRAIN_HOURS * 3600:
        trainer.stop = True
        print('Nine-hour guard reached; retain checkpoints and report completed epochs.')
model.add_callback('on_train_epoch_end', stop_after_guard)
train_result = model.train(
    data=str(DATA_YAML), imgsz=960, epochs=100, patience=100, batch=16,
    workers=4, device=list(range(torch.cuda.device_count())), seed=SEED,
    deterministic=True, optimizer='AdamW', lr0=0.000526, warmup_epochs=3,
    momentum=0.9, weight_decay=0.0005, cos_lr=True, amp=True,
    auto_augment='randaugment', erasing=0.4,
    fliplr=0.5, flipud=0.0, degrees=5.0, translate=0.05, scale=0.10,
    hsv_h=0.005, hsv_s=0.25, hsv_v=0.15, mosaic=0.5, close_mosaic=10,
    save=True, save_period=10, plots=True,
    project=str(RUN_ROOT), name='train', exist_ok=True,
)
train_hours = (time.monotonic() - train_start) / 3600
RUN_DIR = RUN_ROOT / 'train'
BEST = RUN_DIR / 'weights' / 'best.pt'
assert BEST.exists(), BEST
history = pd.read_csv(RUN_DIR / 'results.csv')
history.columns = history.columns.str.strip()
print({'training_hours': round(train_hours, 3), 'completed_epochs': len(history),
       'best_checkpoint_bytes': BEST.stat().st_size,
       'guard_reached': train_hours >= MAX_TRAIN_HOURS})
display(history.tail())
"""),
    nbformat.v4.new_markdown_cell("""## 7. Read learning curves without selecting an easier validation set

Display the training history to show convergence and overfitting signals. Model selection remains Ultralytics' best checkpoint on the unchanged source validation."""),
    nbformat.v4.new_code_cell("""history.plot(x='epoch', y=['metrics/mAP50(B)', 'metrics/mAP50-95(B)'], grid=True, figsize=(9, 4))
plt.title('YOLO11m spacing: fixed source validation during training')
plt.tight_layout(); plt.show()
"""),
    nbformat.v4.new_markdown_cell("""## 8. Matched evaluation on full and known-overlap sensitivity cohorts

Evaluate the YOLO11s baseline and YOLO11m candidate on the exact same GPU/evaluator at 640 and 960 pixels. The primary cohort is all 477 source-validation images. The secondary 473-image cohort excludes only the four known duplicate counterparts; it is still a repeatedly reused development cohort, not a clean independent test."""),
    nbformat.v4.new_code_cell("""from ultralytics import YOLO

VALID = manifest[manifest.split == 'valid'].copy()
SENSITIVITY_IDS = VALID[~VALID.sample_id.isin(VALID_OVERLAP_IDS)]
assert len(VALID) == 477 and len(SENSITIVITY_IDS) == 473
EVAL_ROOT = Path('/kaggle/working/spacing_eval')
EVAL_CONFIGS = {'full_477': DATA_YAML}
SENS_ROOT = EVAL_ROOT / 'known_pair_excluded_473'
for cohort_name, cohort_rows in [('full_477', VALID), ('known_pair_excluded_473', SENSITIVITY_IDS)]:
    one_class_root = DATA_ROOT if cohort_name == 'full_477' else SENS_ROOT / 'candidate_one_class'
    if cohort_name != 'full_477':
        image_dir, label_dir = one_class_root / 'valid/images', one_class_root / 'valid/labels'
        image_dir.mkdir(parents=True, exist_ok=True); label_dir.mkdir(parents=True, exist_ok=True)
        for row in cohort_rows.itertuples():
            image_src = SOURCE_ROOT / row.image
            (image_dir / image_src.name).symlink_to(image_src)
            one_class_label = DATA_ROOT / 'valid/labels' / f'{Path(row.image).stem}.txt'
            shutil.copyfile(one_class_label, label_dir / one_class_label.name)
        assert len(list(image_dir.iterdir())) == len(cohort_rows) == len(list(label_dir.glob('*.txt')))
        one_class_yaml = one_class_root / 'data.yaml'
        one_class_yaml.write_text(yaml.safe_dump({
            'path': str(one_class_root), 'train': 'valid/images', 'val': 'valid/images',
            'nc': 1, 'names': ['gap_or_spacing'],
        }, sort_keys=False), encoding='utf-8')
        EVAL_CONFIGS[cohort_name] = one_class_yaml

baseline_configs = {}
for cohort_name, cohort_rows in [('full_477', VALID), ('known_pair_excluded_473', SENSITIVITY_IDS)]:
    baseline_root = EVAL_ROOT / cohort_name / 'baseline_two_class'
    image_dir, label_dir = baseline_root / 'valid/images', baseline_root / 'valid/labels'
    image_dir.mkdir(parents=True, exist_ok=True); label_dir.mkdir(parents=True, exist_ok=True)
    for row in cohort_rows.itertuples():
        image_src, label_src = SOURCE_ROOT / row.image, SOURCE_ROOT / row.label
        assert hashlib.sha256(image_src.read_bytes()).hexdigest() == row.image_sha256
        assert hashlib.sha256(label_src.read_bytes()).hexdigest() == row.label_sha256
        (image_dir / image_src.name).symlink_to(image_src)
        shutil.copyfile(label_src, label_dir / label_src.name)
    assert len(list(image_dir.iterdir())) == len(cohort_rows) == len(list(label_dir.glob('*.txt')))
    baseline_yaml = baseline_root / 'data.yaml'
    baseline_yaml.write_text(yaml.safe_dump({
        'path': str(baseline_root), 'train': 'valid/images', 'val': 'valid/images',
        'nc': 2, 'names': {0: 'gap_or_spacing', 1: 'malposition_present'},
    }, sort_keys=False), encoding='utf-8')
    baseline_configs[cohort_name] = baseline_yaml

baseline_paths = [p for p in Path('/kaggle/input').rglob('*.pt')
                  if hashlib.sha256(p.read_bytes()).hexdigest() == BASELINE_SHA256]
assert len(baseline_paths) == 1, baseline_paths
BASELINE = baseline_paths[0]
comparison = []
for model_name, checkpoint, is_baseline in [
    ('yolo11s_reference', BASELINE, True), ('yolo11m_paper_recipe', BEST, False)
]:
    for cohort_name, config_path in EVAL_CONFIGS.items():
        for eval_size in [640, 960]:
            kwargs = {'data': str(config_path), 'imgsz': eval_size, 'batch': 8,
                      'device': 0, 'workers': 4, 'plots': False, 'verbose': False,
                      'project': str(EVAL_ROOT / 'runs'),
                      'name': f'{model_name}_{cohort_name}_{eval_size}'}
            if is_baseline:
                kwargs.update({'data': str(baseline_configs[cohort_name]), 'classes': [0]})
            else:
                kwargs.update({'data': str(EVAL_CONFIGS[cohort_name])})
            metrics = YOLO(str(checkpoint)).val(**kwargs)
            row = {'model': model_name, 'cohort': cohort_name, 'images':
                   477 if cohort_name == 'full_477' else 473,
                   'checkpoint_sha256': hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
                   'eval_imgsz': eval_size,
                   **{key: float(value) for key, value in metrics.results_dict.items()}}
            comparison.append(row)
            print(row, flush=True)
display(pd.DataFrame(comparison))
"""),
    nbformat.v4.new_markdown_cell("""## 9. Save compact, verifiable artifacts

Keep checkpoint, training curves and a machine-readable comparison together. Preserve the fixed manifest hash, exact checkpoint hashes, actual epoch count and validation caveats so the results can be independently matched to this run."""),
    nbformat.v4.new_code_cell("""ARTIFACTS = Path('/kaggle/working/spacing_paper_recipe_artifacts')
ARTIFACTS.mkdir(parents=True, exist_ok=True)
for filename in ['results.csv', 'results.png', 'args.yaml', 'BoxPR_curve.png',
                 'BoxF1_curve.png', 'BoxP_curve.png', 'BoxR_curve.png',
                 'confusion_matrix.png', 'confusion_matrix_normalized.png']:
    path = RUN_DIR / filename
    if path.exists(): shutil.copy2(path, ARTIFACTS / filename)
shutil.copy2(BEST, ARTIFACTS / 'best.pt')
summary = {
    'experiment': 'paper_motivated_recipe_transfer_not_exact_reproduction',
    'reference_paper': 'Nebiaj et al., Dentistry Journal 2026, 14(1), 60',
    'source_manifest_sha256': EXPECTED_MANIFEST,
    'source_test_opened': False, 'train_overlap_ids_removed': sorted(TRAIN_OVERLAP_IDS),
    'train_overlap_images_removed': 4, 'train_images': 15030,
    'validation_images_primary': 477, 'validation_images_sensitivity': 473,
    'validation_reused_for_model_selection': True,
    'patient_independence_verified': False,
    'negative_labels_clinically_verified': False,
    'model': 'COCO_pretrained_YOLO11m', 'seed': SEED, 'requested_epochs': 100,
    'completed_epochs': len(history), 'training_hours': round(train_hours, 4),
    'train_guard_hours': MAX_TRAIN_HOURS,
    'baseline_checkpoint_sha256': hashlib.sha256(BASELINE.read_bytes()).hexdigest(),
    'candidate_checkpoint_sha256': hashlib.sha256(BEST.read_bytes()).hexdigest(),
    'metrics': comparison, 'paper_dataset_publicly_available': False,
}
(ARTIFACTS / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
print({'artifact_files': sorted(p.name for p in ARTIFACTS.iterdir()),
       'summary': ARTIFACTS / 'summary.json'})
"""),
]

notebook = nbformat.v4.new_notebook(cells=cells)
notebook.metadata = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.11"},
}
NOTEBOOK.parent.mkdir(parents=True, exist_ok=True)
nbformat.write(notebook, NOTEBOOK)
STAGE.mkdir(parents=True, exist_ok=True)
nbformat.write(notebook, STAGE / NOTEBOOK.name)

metadata = {
    "id": "trihuynhviprovcl/ds-spacing-paper-recipe-yolo11m",
    "title": "DS Spacing Paper Recipe YOLO11m",
    "code_file": NOTEBOOK.name,
    "language": "python",
    "kernel_type": "notebook",
    "is_private": False,
    "enable_gpu": True,
    "enable_internet": True,
    "machine_shape": "NvidiaTeslaT4",
    "dataset_sources": [
        "trihuynhviprovcl/dentalselfie-visible-alignment-v2/1",
        "trihuynhviprovcl/ds-visible-alignment-yolo11s-weights/2",
    ],
    "competition_sources": [],
    "kernel_sources": [],
}
(STAGE / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
print(NOTEBOOK)
print(STAGE)
