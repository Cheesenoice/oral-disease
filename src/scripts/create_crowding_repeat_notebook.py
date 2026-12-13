"""Prepare a second-seed repeat of the frozen crowding baseline."""
from pathlib import Path
import json
import nbformat

root = Path(__file__).resolve().parents[2]
source = root / 'notebooks/alignment/16_23_gigikita_crowding_matched_640_control.ipynb'
notebook = nbformat.read(source, as_version=4)
notebook.cells[0].source = '# 16.25 - Crowding YOLO11s second seed\n\nRepeat the frozen 640 px experiment with seed 42 to assess sensitivity to random initialization and sample ordering. This is a reproducibility experiment on the source-defined crowding label.'
notebook.cells[1].source = '## 1. Research motivation\nThe first 640 px YOLO11s run achieved mAP50 66.63% on validation. A second seed provides an initial estimate of run-to-run variability. The dataset and recipe remain fixed and the source test split is unopened.'
notebook.cells[3].source = notebook.cells[3].source.replace('SEED = 51324', 'SEED = 42')
notebook.cells[6].source = '## 4. Record the previous 640 px result\nCompare the same architecture and protocol with a different random seed.'
notebook.cells[7].source = '''BASELINE_960 = {
    'precision': 0.6418, 'recall': 0.6507, 'mAP50': 0.6663,
    'mAP50_95': 0.3070, 'imgsz': 640, 'epochs': 37,
    'time': None, 'seed': 51324, 'manifest_sha256': EXPECTED_MANIFEST_SHA256,
}
CANDIDATE_640 = {'imgsz': IMG_SIZE, 'epochs': 37, 'time': None,
                 'seed': SEED, 'manifest_sha256': EXPECTED_MANIFEST_SHA256}
print({'reference_seed_51324': BASELINE_960, 'repeat_seed_42': CANDIDATE_640})'''
notebook.cells[8].source = '## 5. Install the pinned detector implementation\nUse the same Ultralytics release as the first seed.'
notebook.cells[10].source = '## 6. Train YOLO11s with seed 42\nUse the same training protocol and split as notebook 16.23.'
notebook.cells[11].source = notebook.cells[11].source.replace('seed51324', 'seed42')
notebook.cells[12].source = '## 7. Re-evaluate the selected checkpoint\nUse the same locked validation set and 640 px evaluation.'
notebook.cells[14].source = '## 8. Verify training settings and save evidence\nSave the checkpoint, metrics and training curves with the manifest checksum.'
notebook.cells[15].source = notebook.cells[15].source.replace('reference_960_metrics', 'reference_seed_51324_metrics').replace('crowding_resolution_640_matched_artifacts', 'crowding_seed42_artifacts').replace("'baseline_960_epoch_cap'", "'reference_epoch_cap'").replace("'baseline_960_time'", "'reference_time'")
notebook.cells[16].source = '## 9. Compare the two seeds\nThe first-seed reference below is rounded to two percentage decimals. The difference indicates run variability; two seeds cannot establish a stable population estimate.'
notebook.cells[17].source = notebook.cells[17].source.replace('960_px_reference', 'seed_51324_reference').replace('matched_640_px_control', 'seed_42_repeat').replace('delta_640_minus_960_percentage_points', 'delta_seed42_minus_seed51324_percentage_points')
name = '16_25_gigikita_crowding_yolo11s_seed42.ipynb'
stage = root / '.venv/work/kaggle/crowding_seed42'
stage.mkdir(parents=True, exist_ok=True)
nbformat.write(notebook, root / 'notebooks/alignment' / name)
nbformat.write(notebook, stage / name)
metadata = dict(id='trihuynhviprovcl/ds-crowding-yolo11s-seed42-20261119',
    title='DS Crowding YOLO11s Seed42 20261119', code_file=name, language='python',
    kernel_type='notebook', is_private=False, enable_gpu=True, enable_internet=True,
    machine_shape='NvidiaTeslaT4',
    dataset_sources=['trihuynhviprovcl/dentalselfie-crowding-gigikita-v1/1'],
    competition_sources=[], kernel_sources=[])
(stage / 'kernel-metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
print(stage)
