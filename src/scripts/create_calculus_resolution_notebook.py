"""Prepare a higher-resolution calculus detector experiment."""
from pathlib import Path
import json
import nbformat

root = Path(__file__).resolve().parents[2]
notebook = nbformat.read(root / 'notebooks/calculus/14_9s_calculus_grouped_yolov8s.ipynb', 4)
notebook.cells[0].source = '''# 14.11 - YOLOv8s grouped calculus at 960 px

The 640 px baseline found 125 of 375 small boxes at confidence 0.25 and IoU 0.5. Its P2 variant found 143 but reduced overall mAP. This experiment tests 960 px input with the baseline architecture and frozen grouped split. Source images were already resized to 640 px, so upsampling does not recover image detail. Resolution changes computational and memory cost. One seed screens the hypothesis.'''
notebook.cells[1].source = '## 1. Install the matched environment\nUse the same detector library as the 640 px baseline.'
notebook.cells[7].source = '## 4. Visualize annotations and resize\nCompare original boxes with aspect-preserving letterboxing at the 960 px training resolution.'
notebook.cells[8].source = notebook.cells[8].source.replace('LetterBox((640,640))', 'LetterBox((960,960))').replace('640 letterbox', '960 letterbox')
notebook.cells[9].source = '''## 5. Train the higher-resolution candidate
Change input size from 640 to 960 while keeping architecture, optimizer, batch, seed, augmentation, split and 60-epoch budget. Checkpoints are saved every 10 epochs. A five-hour epoch-boundary guard handles the Kaggle session limit. GPU memory usage is not yet measured.'''
notebook.cells[10].source = notebook.cells[10].source.replace('imgsz=640', 'imgsz=960').replace("name='calculus_grouped_v8s'", "name='calculus_grouped_v8s_960'").replace('print(results.results_dict)', "print('Training result:', results.results_dict if results is not None else 'see saved outputs')")
notebook.cells[11].source = '## 6. Revalidate and save the selected checkpoint\nCompare against 14.9s on the frozen validation set. Validation images are positive-only.'
notebook.cells[12].source = '''run = Path('/kaggle/working/runs/calculus_grouped_v8s_960')
history = pd.read_csv(run / 'results.csv')
history.columns = history.columns.str.strip()
display(history.tail())
history.plot(x='epoch', y=['metrics/mAP50(B)', 'metrics/mAP50-95(B)'], figsize=(10,4), grid=True)
plt.title('Grouped validation localization'); plt.tight_layout(); plt.show()
best = run / 'weights/best.pt'
assert best.exists()
metrics = YOLO(str(best)).val(data=str(target / 'data.yaml'), imgsz=960, batch=16, device=0, workers=2, plots=True)
summary = dict(model='yolov8s-960', manifest_sha256=hashlib.sha256(payload.encode('utf-8')).hexdigest(),
    completed_epochs=len(history), best_sha256=hashlib.sha256(best.read_bytes()).hexdigest(), metrics=metrics.results_dict)
Path('/kaggle/working/summary.json').write_text(json.dumps(summary, indent=2, default=str))
print(json.dumps(summary, indent=2, default=str))
for filename in ['results.png', 'val_batch0_pred.jpg']:
    path = run / filename
    if path.exists(): display(Image.open(path))'''
name = '14_11_calculus_grouped_yolov8s_960.ipynb'
stage = root / '.venv/work/kaggle/calculus_grouped_v8s_960'
stage.mkdir(parents=True, exist_ok=True)
nbformat.write(notebook, root / 'notebooks/calculus' / name)
nbformat.write(notebook, stage / name)
metadata = dict(id='trihuynhviprovcl/dentalselfie-calculus-v8s-960-20261119',
    title='DentalSelfie Calculus V8s 960 20261119', code_file=name, language='python',
    kernel_type='notebook', is_private=False, enable_gpu=True, enable_internet=True,
    machine_shape='NvidiaTeslaT4', dataset_sources=['singh868/multi-class-oral-disease-detection-dataset/1'],
    competition_sources=[], kernel_sources=[])
(stage / 'kernel-metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
print(stage)
