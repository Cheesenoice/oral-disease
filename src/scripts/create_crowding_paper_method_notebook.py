"""Build a paper-motivated, fixed-split crowding training comparison."""
from pathlib import Path
import json

import nbformat


ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK = ROOT / "notebooks/alignment/16_41_crowding_paper_recipe_yolo11m.ipynb"
STAGE = ROOT / ".venv/work/kaggle/crowding_paper_recipe"

cells = [
    nbformat.v4.new_markdown_cell("""# 16.41 - Paper-motivated YOLO11m recipe for crowding

Run one larger, higher-resolution, longer-training recipe for the source-defined GigiKita `crowded` box task. The fixed train/validation manifest is unchanged and the source test is not mounted. The 2026 paper reports high AP50 on its own standardized, private clinical cohort; this notebook tests whether selected parts of its method transfer to our different dataset. It is not a reproduction of that study."""),
    nbformat.v4.new_markdown_cell("""## 1. Research question and predeclared decision rule

The reference is the completed YOLO26s seed-42 checkpoint, mAP50 68.75% and mAP50-95 31.33% on the full fixed GigiKita validation after matched evaluation. The candidate uses COCO-pretrained YOLO11m, 960 px, a 100-epoch cap, AdamW, RandAugment and the source training images including source-negative examples. Prior T4 x2 runs imply roughly 9 hours for this block; the notebook keeps a 9-hour train-cell guard inside Kaggle's 12-hour session limit.

This is a **recipe-block comparison**: model family/scale, resolution, training budget and augmentation change together. It can show whether the combined paper-motivated recipe helps, but cannot attribute a gain to one component. Keep full-validation mAP50 as the headline. Treat 72% mAP50 with mAP50-95 at least 31.33% as a useful next-stage improvement; 80% remains an aspiration, not a promised result. A single seed is screening evidence."""),
    nbformat.v4.new_markdown_cell("## 2. Verify runtime, seed, GPU pair and time guard"),
    nbformat.v4.new_code_cell("""import hashlib, json, random, shutil, time
from pathlib import Path
import numpy as np
import torch

SEED = 42
EXPECTED_MANIFEST = '44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488'
BASELINE_SHA256 = '296059d6710fce00674fc93813506a9c29600a8c51e6be2faf84a1c782454893'
random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)
torch.cuda.manual_seed_all(SEED)
GPU_NAMES = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
print({'torch': torch.__version__, 'cuda': torch.version.cuda, 'gpus': GPU_NAMES})
assert torch.cuda.is_available() and len(GPU_NAMES) >= 2
assert all('T4' in name for name in GPU_NAMES), GPU_NAMES
"""),
    nbformat.v4.new_markdown_cell("""## 3. Verify the immutable train/validation-only source

Find the manifest recursively, validate its fixed hash and image-label pairs, verify source-negative images are retained, and confirm no test directory is present. The negative labels mean no source `crowded` box, not a clinically confirmed healthy case."""),
    nbformat.v4.new_code_cell("""import pandas as pd
import yaml

manifest_paths = [p for p in Path('/kaggle/input').rglob('manifest.csv')
                  if hashlib.sha256(p.read_bytes()).hexdigest() == EXPECTED_MANIFEST]
assert len(manifest_paths) == 1, manifest_paths
DATA_ROOT = manifest_paths[0].parent
manifest = pd.read_csv(manifest_paths[0])
summary = json.loads((DATA_ROOT / 'split_summary.json').read_text())
assert summary['source_test_opened'] is False and not (DATA_ROOT / 'test').exists()
assert manifest.groupby('split').size().to_dict() == {'train': 5516, 'valid': 1357}
assert manifest.groupby('split')['target_present'].sum().to_dict() == {'train': 2224, 'valid': 571}
for split, expected in [('train', 5516), ('valid', 1357)]:
    images = list((DATA_ROOT / split / 'images').glob('*'))
    labels = list((DATA_ROOT / split / 'labels').glob('*.txt'))
    assert len(images) == len(labels) == expected, (split, len(images), len(labels))
print({'manifest_sha256': EXPECTED_MANIFEST, 'train_images': 5516,
       'train_positive_images': 2224, 'valid_images': 1357,
       'valid_positive_images': 571, 'train_boxes': summary['train_boxes'],
       'valid_boxes': summary['valid_boxes'], 'source_test_opened': False,
       'patient_independence_verified': False})
display(manifest.groupby('split').agg(images=('sample_id','count'),
        positive_images=('target_present','sum'), boxes=('target_boxes','sum')))
"""),
    nbformat.v4.new_markdown_cell("""## 4. Prepare the source-defined detection configuration

Keep every image in the fixed training and validation splits, including source-negative images. No case is removed based on model predictions or the validation score."""),
    nbformat.v4.new_code_cell("""DATA_YAML = Path('/kaggle/working/gigikita_crowding.yaml')
DATA_YAML.write_text(yaml.safe_dump({
    'path': str(DATA_ROOT), 'train': 'train/images', 'val': 'valid/images',
    'nc': 1, 'names': ['crowded']
}), encoding='utf-8')
print(DATA_YAML.read_text())
"""),
    nbformat.v4.new_markdown_cell("""## 5. Install the pinned detector implementation

Use the same Ultralytics version as the recent matched evaluation. The paper's original data, weights and source code are not being claimed as reproduced."""),
    nbformat.v4.new_code_cell("""%pip -q install ultralytics==8.4.183
from ultralytics import YOLO
from ultralytics.cfg import DEFAULT_CFG
assert DEFAULT_CFG.get('auto_augment') == 'randaugment'
print({'ultralytics': __import__('ultralytics').__version__,
       'auto_augment_supported': DEFAULT_CFG.get('auto_augment'),
       'erasing_default': DEFAULT_CFG.get('erasing')})
"""),
    nbformat.v4.new_markdown_cell("""## 6. Train the paper-motivated candidate

This adopts the reported YOLO11m, COCO initialization, 960-pixel input, AdamW and longer schedule. RandAugment and random erasing are enabled through Ultralytics. Some exact paper hyperparameters and its private capture protocol are unavailable, so this is a **method-inspired transfer experiment**, not an exact replication. The training cell has a nine-hour wall-clock guard and periodic checkpoints for recovery."""),
    nbformat.v4.new_code_cell("""RUN_ROOT = Path('/kaggle/working/runs/crowding_paper_recipe_yolo11m_960')
RUN_ROOT.mkdir(parents=True, exist_ok=True)
model = YOLO('yolo11m.pt')
train_start = time.monotonic()
MAX_TRAIN_HOURS = 9.0
def stop_after_guard(trainer):
    if time.monotonic() - train_start >= MAX_TRAIN_HOURS * 3600:
        trainer.stop = True
        print('Nine-hour wall-clock guard reached; report actual completed epochs.')
model.add_callback('on_train_epoch_end', stop_after_guard)
train_result = model.train(
    data=str(DATA_YAML), imgsz=960, epochs=100, patience=100, batch=16,
    workers=4, device=[0, 1], seed=SEED, deterministic=True,
    optimizer='AdamW', lr0=0.000526, warmup_epochs=3, momentum=0.9,
    weight_decay=0.0005, cos_lr=True, amp=True,
    auto_augment='randaugment', erasing=0.4,
    fliplr=0.5, flipud=0.0, degrees=5.0, translate=0.05, scale=0.10,
    hsv_h=0.005, hsv_s=0.25, hsv_v=0.15, mosaic=0.5, close_mosaic=10,
    save=True, save_period=10, plots=True,
    project=str(RUN_ROOT), name='train', exist_ok=True
)
train_hours = (time.monotonic() - train_start) / 3600
RUN_DIR = RUN_ROOT / 'train'
BEST = RUN_DIR / 'weights' / 'best.pt'
assert BEST.exists(), BEST
history = pd.read_csv(RUN_DIR / 'results.csv')
print({'training_hours': round(train_hours, 3), 'completed_epochs': len(history),
       'best_checkpoint_bytes': BEST.stat().st_size,
       'guard_reached': train_hours >= MAX_TRAIN_HOURS})
display(history.tail())
"""),
    nbformat.v4.new_markdown_cell("""## 7. Evaluate both models with a matched evaluator

Evaluate YOLO11m and the frozen YOLO26s checkpoint on all 1,357 validation images at both 640 and 960 pixels. The primary model comparison is at 640 pixels to match notebook 16.38; the 960 results show the inference-resolution effect for each model. The source test remains unopened."""),
    nbformat.v4.new_code_cell("""baseline_candidates = [p for p in Path('/kaggle/input').rglob('best.pt')
                       if hashlib.sha256(p.read_bytes()).hexdigest() == BASELINE_SHA256]
assert len(baseline_candidates) == 1, baseline_candidates
BASELINE = baseline_candidates[0]
results = []
for model_name, checkpoint in [('yolo26s_seed42', BASELINE), ('yolo11m_paper_recipe', BEST)]:
    for eval_size in [640, 960]:
        metrics = YOLO(str(checkpoint)).val(
            data=str(DATA_YAML), split='val', imgsz=eval_size, batch=8,
            device=0, workers=4, plots=(eval_size == 640), verbose=False,
            project=str(RUN_ROOT), name=f'{model_name}_val_{eval_size}'
        )
        row = {'model': model_name, 'checkpoint_sha256': hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
               'eval_imgsz': eval_size, **metrics.results_dict}
        results.append(row)
        print(row, flush=True)
display(pd.DataFrame(results))
"""),
    nbformat.v4.new_markdown_cell("""## 8. Verify training arguments and save reproducible evidence

Save a compact summary, best checkpoint, training curves, validation visualizations and resolved arguments. State the split and model limitations in the output itself."""),
    nbformat.v4.new_code_cell("""args = yaml.safe_load((RUN_DIR / 'args.yaml').read_text(encoding='utf-8'))
for key, expected in {'model': 'yolo11m.pt', 'imgsz': 960, 'epochs': 100,
                      'batch': 16, 'seed': SEED, 'optimizer': 'AdamW',
                      'auto_augment': 'randaugment', 'erasing': 0.4}.items():
    actual = args.get(key)
    assert actual == expected, (key, actual, expected)
ARTIFACTS = Path('/kaggle/working/crowding_paper_recipe_artifacts')
ARTIFACTS.mkdir(parents=True, exist_ok=True)
for name in ['results.csv', 'results.png', 'args.yaml', 'BoxPR_curve.png',
             'BoxF1_curve.png', 'BoxP_curve.png', 'BoxR_curve.png',
             'confusion_matrix.png', 'confusion_matrix_normalized.png']:
    p = RUN_DIR / name
    if p.exists(): shutil.copy2(p, ARTIFACTS / name)
shutil.copy2(BEST, ARTIFACTS / 'best.pt')
for eval_size in [640, 960]:
    val_dir = RUN_ROOT / f'yolo11m_paper_recipe_val_{eval_size}'
    for name in ['val_batch0_labels.jpg', 'val_batch0_pred.jpg',
                 'val_batch1_labels.jpg', 'val_batch1_pred.jpg']:
        p = val_dir / name
        if p.exists(): shutil.copy2(p, ARTIFACTS / f'{eval_size}_{name}')
summary = {
    'experiment': 'paper_motivated_recipe_transfer_not_exact_reproduction',
    'reference_paper': 'Nebiaj et al., Dentistry Journal 2026, 14(1), 60',
    'source': 'GigiKita Roboflow v1; source-declared CC BY 4.0',
    'manifest_sha256': EXPECTED_MANIFEST, 'source_test_opened': False,
    'train_images': 5516, 'validation_images': 1357,
    'validation_reused_for_model_selection': True,
    'patient_independence_verified': False,
    'negative_labels_clinically_verified': False,
    'model': 'YOLO11m COCO pretrained', 'seed': SEED,
    'requested_epochs': 100, 'patience': 100, 'max_train_hours': MAX_TRAIN_HOURS,
    'completed_epochs': len(history),
    'training_hours': round(train_hours, 4), 'metrics': results,
    'baseline_checkpoint_sha256': BASELINE_SHA256,
    'candidate_checkpoint_sha256': hashlib.sha256(BEST.read_bytes()).hexdigest(),
    'paper_dataset_publicly_available': False,
}
(ARTIFACTS / 'summary.json').write_text(json.dumps(summary, indent=2, default=str), encoding='utf-8')
print({'artifacts': [(p.name, p.stat().st_size) for p in sorted(ARTIFACTS.iterdir())],
       'summary': summary})
"""),
    nbformat.v4.new_markdown_cell("""## 9. Interpret the result and limits

Report the 640-pixel full-validation comparison first. A gain at 960 only is an inference-resolution effect and is not equivalent to a stronger trained model. This source split has been reused during development, patient identity is unavailable, and the source-negative label is not a clinical negative. The private paper's AP50 values cannot be directly compared with this one-class result because its data, views, annotation protocol and split differ. Do not open the source test to tune this model."""),
]

nb = nbformat.v4.new_notebook(cells=cells, metadata={
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.11"},
})
nbformat.validate(nb)
for cell in nb.cells:
    if cell.cell_type == "code" and not cell.source.lstrip().startswith("%"):
        compile(cell.source, str(NOTEBOOK), "exec")
nbformat.write(nb, NOTEBOOK)

STAGE.mkdir(parents=True, exist_ok=True)
nbformat.write(nb, STAGE / NOTEBOOK.name)
metadata = {
    "id": "trihuynhviprovcl/ds-crowding-paper-recipe-yolo11m",
    "title": "DS Crowding Paper Recipe YOLO11m",
    "code_file": NOTEBOOK.name,
    "language": "python",
    "kernel_type": "notebook",
    "is_private": False,
    "enable_gpu": True,
    "enable_internet": True,
    "machine_shape": "NvidiaTeslaT4",
    "dataset_sources": ["trihuynhviprovcl/dentalselfie-crowding-gigikita-v1/1"],
    "competition_sources": [],
    "kernel_sources": ["trihuynhviprovcl/ds-crowding-yolo26s-v1/1"],
}
(STAGE / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
print(f"Wrote {NOTEBOOK}")
print(f"Staged Kaggle submission at {STAGE}")
