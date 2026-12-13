"""Create a matched YOLO11s calculus model comparison."""
from pathlib import Path
import json
import nbformat

root = Path(__file__).resolve().parents[2]
notebook = nbformat.read(root / 'notebooks/calculus/14_9s_calculus_grouped_yolov8s.ipynb', 4)
notebook.cells[0].source = '''# 14.12 - YOLO11s grouped calculus comparison

Compare COCO-pretrained YOLO11s with the YOLOv8s baseline on the frozen source-group split. Keep training and validation settings identical. Model architecture and pretrained weights change together. One seed provides an exploratory comparison.'''
notebook.cells[1].source = '## 1. Install the matched environment\nUse the same Ultralytics version as the YOLOv8s baseline.'
notebook.cells[9].source = '''## 5. Train the YOLO11s comparison
Keep input size, batch, optimizer, seed, augmentations and the fixed 60-epoch budget aligned with notebook 14.9s. The five-hour guard operates at epoch boundaries and checkpoints are saved every ten epochs.'''
notebook.cells[10].source = (notebook.cells[10].source
    .replace("YOLO('yolov8s.pt')", "YOLO('yolo11s.pt')")
    .replace("name='calculus_grouped_v8s'", "name='calculus_grouped_yolo11s'")
    .replace('print(results.results_dict)', "print('Training result:', results.results_dict if results is not None else 'see saved outputs')"))
notebook.cells[11].source = '## 6. Revalidate the best checkpoint\nEvaluate the saved weights on the identical locked validation set and record their checksum.'
notebook.cells[12].source = '''run = Path('/kaggle/working/runs/calculus_grouped_yolo11s')
history = pd.read_csv(run / 'results.csv')
history.columns = history.columns.str.strip()
display(history.tail())
history.plot(x='epoch', y=['metrics/mAP50(B)', 'metrics/mAP50-95(B)'], figsize=(10,4), grid=True)
plt.title('Grouped validation localization'); plt.tight_layout(); plt.show()
best = run / 'weights/best.pt'
assert best.exists()
metrics = YOLO(str(best)).val(data=str(target / 'data.yaml'), imgsz=640, batch=16, device=0, workers=2, plots=True)
summary = dict(model='yolo11s', manifest_sha256=hashlib.sha256(payload.encode('utf-8')).hexdigest(),
    completed_epochs=len(history), best_sha256=hashlib.sha256(best.read_bytes()).hexdigest(), metrics=metrics.results_dict)
Path('/kaggle/working/summary.json').write_text(json.dumps(summary, indent=2, default=str))
print(json.dumps(summary, indent=2, default=str))
for filename in ['results.png', 'val_batch0_pred.jpg']:
    path = run / filename
    if path.exists(): display(Image.open(path))'''
name = '14_12_calculus_grouped_yolo11s.ipynb'
stage = root / '.venv/work/kaggle/calculus_grouped_yolo11s'
stage.mkdir(parents=True, exist_ok=True)
nbformat.write(notebook, root / 'notebooks/calculus' / name)
nbformat.write(notebook, stage / name)
metadata = dict(id='trihuynhviprovcl/dentalselfie-calculus-yolo11s-20261119',
    title='DentalSelfie Calculus YOLO11s 20261119', code_file=name, language='python',
    kernel_type='notebook', is_private=False, enable_gpu=True, enable_internet=True,
    machine_shape='NvidiaTeslaT4', dataset_sources=['singh868/multi-class-oral-disease-detection-dataset/1'],
    competition_sources=[], kernel_sources=[])
(stage / 'kernel-metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
print(stage)
