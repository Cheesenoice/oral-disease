from pathlib import Path

import nbformat as nbf


root = Path(__file__).resolve().parents[2]
notebook = nbf.v4.new_notebook()
md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

notebook.cells = [
    md("""# 16.44 - Final crowding checkpoint and dual validation audit

This notebook independently re-evaluates the completed YOLO26s crowding checkpoint on:

1. The full, locked 1,357-image development validation (primary).
2. The previously frozen 765-image image-quality cohort (secondary diagnostic).

The quality cohort was selected before scoring from image-only thresholds. It is reused development data, not a test set. This notebook does not choose examples based on model predictions."""),
    md("""## 1. Verify run provenance and immutable manifests

Check the Kaggle summary, source archive, locked manifest, frozen quality-selection manifest, and checkpoint hash before evaluating."""),
    code("""from pathlib import Path
import hashlib
import json
import zipfile
import shutil
import pandas as pd
import matplotlib.pyplot as plt
import ultralytics
from ultralytics import YOLO

ROOT = Path.cwd()
while not (ROOT / 'README.md').exists():
    ROOT = ROOT.parent

ARTIFACTS = ROOT / '.venv/work/kaggle/retrieval/crowding_fipdz_addon_20261121/crowding_fipdz_addon_artifacts'
WEIGHTS = ARTIFACTS / 'best.pt'
KAGGLE_SUMMARY = ARTIFACTS / 'summary.json'
BASE = ROOT / 'data/processed/alignment_crowding_gigikita_v1'
BASE_MANIFEST = BASE / 'manifest.csv'
SOURCE_ZIP = ROOT / 'data/raw/alignment_external/gigikita_discloration_v1/original.zip'
QUALITY_CSV = ROOT / 'docs/reports/alignment/crowding_quality_dev_selection.csv'
QUALITY_META = ROOT / 'docs/reports/alignment/crowding_quality_dev_selection.json'
OUT = ROOT / 'docs/reports/alignment/crowding_fipdz_addon_dual_validation_2026-11-21.json'
WORK = ROOT / '.venv/work/kaggle/crowding_final_dual_validation'

def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()

kaggle = json.loads(KAGGLE_SUMMARY.read_text(encoding='utf-8'))
quality_meta = json.loads(QUALITY_META.read_text(encoding='utf-8'))
base_rows = pd.read_csv(BASE_MANIFEST)
quality_rows = pd.read_csv(QUALITY_CSV)

assert sha256(BASE_MANIFEST) == kaggle['base_manifest_sha256'] == quality_meta['source_manifest_sha256']
assert sha256(QUALITY_CSV) == quality_meta['selection_sha256']
assert sha256(SOURCE_ZIP) == '3cfa9499e0fe563b487a4db6a357668da75068ea3726e1f384fc6dedf74049d3'
assert sha256(WEIGHTS) == kaggle['candidate_checkpoint_sha256']
assert kaggle['source_test_used'] is False
assert kaggle['primary_validation_images'] == 1357
assert len(base_rows.query("split == 'valid'")) == 1357
assert len(quality_rows.query('quality_subset == True')) == 765

print('Ultralytics:', ultralytics.__version__)
print('Base manifest SHA-256:', sha256(BASE_MANIFEST))
print('Quality selection SHA-256:', sha256(QUALITY_CSV))
print('Checkpoint SHA-256:', sha256(WEIGHTS))
print('Training images:', kaggle['base_train_images'], '+', kaggle['addon_train_images'], 'add-on')
print('Add-on boxes:', kaggle['addon_boxes'], '| epochs:', kaggle['completed_epochs'])
print('Source test used:', kaggle['source_test_used'])"""),
    md("""## 2. Materialize only the two predeclared validation cohorts

The source archive is read only for exact paths present in the locked validation manifest. The original test split is not extracted or evaluated. Source class `crowded` is mapped to one detector class; other source classes are not treated as crowded boxes."""),
    code("""valid = base_rows.query("split == 'valid'").copy()
assert set(valid['source_split'].unique()) <= {'train', 'valid'}
quality_ids = set(quality_rows.query('quality_subset == True')['sample_id'])
quality = valid[valid['sample_id'].isin(quality_ids)].copy()
assert len(valid) == 1357 and len(quality) == 765

for cohort in ['full_primary', 'quality_secondary']:
    for kind in ['images', 'labels']:
        (WORK / cohort / kind).mkdir(parents=True, exist_ok=True)

with zipfile.ZipFile(SOURCE_ZIP) as source:
    for row in valid.itertuples(index=False):
        image_member = row.source_image
        label_member = image_member.replace('/images/', '/labels/').rsplit('.', 1)[0] + '.txt'
        image_bytes = source.read(image_member)
        assert hashlib.sha256(image_bytes).hexdigest() == row.source_image_sha256
        source_label = source.read(label_member).decode('utf-8').strip()
        target_lines = []
        for line in source_label.splitlines() if source_label else []:
            parts = line.split()
            if int(parts[0]) == 2:  # Source class index for `crowded`.
                target_lines.append('0 ' + ' '.join(parts[1:]))
        assert len(target_lines) == int(row.target_boxes), row.sample_id

        full_image = WORK / 'full_primary/images' / f'{row.sample_id}.jpg'
        full_label = WORK / 'full_primary/labels' / f'{row.sample_id}.txt'
        if not full_image.exists():
            full_image.write_bytes(image_bytes)
        if not full_label.exists():
            full_label.write_text('\\n'.join(target_lines), encoding='utf-8')

        if row.sample_id in quality_ids:
            quality_image = WORK / 'quality_secondary/images' / f'{row.sample_id}.jpg'
            quality_label = WORK / 'quality_secondary/labels' / f'{row.sample_id}.txt'
            if not quality_image.exists():
                quality_image.write_bytes(image_bytes)
            if not quality_label.exists():
                quality_label.write_text('\\n'.join(target_lines), encoding='utf-8')

for cohort, expected in [('full_primary', 1357), ('quality_secondary', 765)]:
    image_count = len(list((WORK / cohort / 'images').glob('*.jpg')))
    label_count = len(list((WORK / cohort / 'labels').glob('*.txt')))
    assert image_count == label_count == expected, (cohort, image_count, label_count)
    yaml = WORK / cohort / 'data.yaml'
    yaml.write_text(
        f"path: '{WORK.as_posix()}'\\n"
        f"train: {cohort}/images\\n"
        f"val: {cohort}/images\\n"
        "nc: 1\\n"
        "names: ['crowded']\\n",
        encoding='utf-8',
    )

print('Full primary:', 1357, 'images; test unopened')
print('Frozen quality secondary:', 765, 'images; 305 positive and 460 source-negative')"""),
    md("""## 3. Re-evaluate the verified best checkpoint

Use the same 640-pixel image size as the Kaggle primary evaluation. Local CPU inference may differ slightly from T4 due to runtime/device details; compare the results rather than forcing a match."""),
    code("""model = YOLO(str(WEIGHTS))
local_results = {}
for cohort in ['full_primary', 'quality_secondary']:
    metrics = model.val(
        data=str(WORK / cohort / 'data.yaml'),
        imgsz=640,
        batch=8,
        device='cpu',
        workers=0,
        plots=False,
        verbose=False,
        project=str(WORK / 'runs'),
        name=cohort,
        exist_ok=True,
    )
    local_results[cohort] = {
        'images': 1357 if cohort == 'full_primary' else 765,
        'precision': float(metrics.box.mp),
        'recall': float(metrics.box.mr),
        'mAP50': float(metrics.box.map50),
        'mAP50_95': float(metrics.box.map),
    }

comparison = pd.DataFrame([
    {'cohort': 'Kaggle full-primary summary', **kaggle['metrics']},
    {'cohort': 'Local full-primary re-evaluation', **local_results['full_primary']},
    {'cohort': 'Local frozen quality subset (secondary)', **local_results['quality_secondary']},
]).set_index('cohort')
display(comparison.style.format('{:.4f}'))

result = {
    'experiment': 'crowding_fipdz_addon_final_dual_validation',
    'checkpoint_sha256': sha256(WEIGHTS),
    'base_manifest_sha256': sha256(BASE_MANIFEST),
    'quality_selection_sha256': sha256(QUALITY_CSV),
    'source_test_used': False,
    'patient_independence_verified': False,
    'negative_labels_clinically_verified': False,
    'kaggle_full_primary': kaggle['metrics'],
    'local_full_primary': local_results['full_primary'],
    'local_quality_secondary': local_results['quality_secondary'],
}
OUT.write_text(json.dumps(result, indent=2), encoding='utf-8')
print('Saved:', OUT)"""),
    md("""## 4. Interpret the two cohorts honestly

The full locked validation remains the primary result. The quality subset is a predeclared, image-only, reused-development diagnostic; it is not a test set and must not replace the full score. Report source-negative and patient-independence limitations alongside both metrics."""),
    code("""fig, ax = plt.subplots(figsize=(8, 4))
labels = ['Full fixed validation', 'Frozen quality subset']
map50 = [local_results['full_primary']['mAP50'], local_results['quality_secondary']['mAP50']]
map5095 = [local_results['full_primary']['mAP50_95'], local_results['quality_secondary']['mAP50_95']]
x = range(len(labels))
ax.bar([i - 0.18 for i in x], map50, width=0.36, label='mAP50')
ax.bar([i + 0.18 for i in x], map5095, width=0.36, label='mAP50-95')
ax.set_xticks(list(x), labels)
ax.set_ylim(0, 1)
ax.set_ylabel('Metric')
ax.set_title('Crowding detector: primary and quality-defined validation')
ax.grid(axis='y', alpha=0.25)
ax.legend()
plt.tight_layout()
plt.show()

print('Primary Kaggle mAP50 delta vs reference:', kaggle['metric_delta']['mAP50'])
print('Interpretation: modest improvement on a reused development validation; not independent clinical performance.')"""),
]

notebook.metadata = {
    'kernelspec': {
        'display_name': 'DentalSelfie Local',
        'language': 'python',
        'name': 'dentalselfie-local',
    },
    'language_info': {'name': 'python', 'version': '3.13'},
}
nbf.validate(notebook)
path = root / 'notebooks/alignment/16_44_crowding_dual_validation_final.ipynb'
nbf.write(notebook, path)
print(path)
