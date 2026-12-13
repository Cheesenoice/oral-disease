"""Prepare a controlled P2-head comparison against the grouped calculus baseline."""
from pathlib import Path
import json
import nbformat

root = Path(__file__).resolve().parents[2]
source = root / 'notebooks/calculus/14_9s_calculus_grouped_yolov8s.ipynb'
notebook = nbformat.read(source, as_version=4)
notebook.cells[0].source = '''# 14.10 - YOLOv8s with a P2 detection head

The grouped validation error audit found 125/375 small boxes and 608/1123 other boxes matched at confidence 0.25 and IoU 0.5. This motivates testing a higher-resolution detection head. The dataset, split and training recipe match notebook 14.9s. The P2 architecture adds parameters, so inspect its initialization and parameter count below. One seed screens the hypothesis.'''
notebook.cells[1].source = '## 1. Install the matched environment\nUse the same Ultralytics release as the grouped baseline.'
notebook.cells[9].source = '''## 5. Initialize and train the P2 model
The P2 feature map has stride 4. Copy the official P2 configuration under a scale-specific name, build the small architecture, and load compatible pretrained YOLOv8s tensors. The transfer report printed by Ultralytics records partial initialization. All training settings match the baseline.'''
cell = notebook.cells[10].source
cell = cell.replace("model = YOLO('yolov8s.pt')", """import ultralytics
config_source = Path(ultralytics.__file__).parent / 'cfg/models/v8/yolov8-p2.yaml'
assert config_source.exists(), config_source
config = Path('/kaggle/working/yolov8s-p2.yaml')
shutil.copyfile(config_source, config)
model = YOLO(str(config)).load('yolov8s.pt')
model.info()""")
cell = cell.replace("name='calculus_grouped_v8s'", "name='calculus_grouped_v8s_p2'")
cell = cell.replace('print(results.results_dict)', "print('Training finished:', results.results_dict if results is not None else 'see saved outputs')")
notebook.cells[10].source = cell
notebook.cells[11].source = '''## 6. Validate the selected checkpoint and save evidence
Revalidate the saved best checkpoint on the frozen validation set, save checkpoint hash and the selected metrics. Positive-only validation does not measure image-level specificity.'''
notebook.cells[12].source = '''run = Path('/kaggle/working/runs/calculus_grouped_v8s_p2')
history = pd.read_csv(run / 'results.csv')
history.columns = history.columns.str.strip()
display(history.tail())
history.plot(x='epoch', y=['metrics/mAP50(B)', 'metrics/mAP50-95(B)'], figsize=(10, 4), grid=True)
plt.title('Grouped validation localization'); plt.tight_layout(); plt.show()
best = run / 'weights/best.pt'
assert best.exists()
metrics = YOLO(str(best)).val(data=str(target / 'data.yaml'), imgsz=640, batch=16, device=0, workers=2, plots=True)
summary = dict(model='yolov8s-p2', manifest_sha256=hashlib.sha256(payload.encode('utf-8')).hexdigest(),
    completed_epochs=len(history), best_sha256=hashlib.sha256(best.read_bytes()).hexdigest(),
    metrics=metrics.results_dict)
Path('/kaggle/working/summary.json').write_text(json.dumps(summary, indent=2, default=str))
print(json.dumps(summary, indent=2, default=str))
for filename in ['results.png', 'val_batch0_pred.jpg']:
    path = run / filename
    if path.exists(): display(Image.open(path))'''
name = '14_10_calculus_grouped_yolov8s_p2.ipynb'
destination = root / 'notebooks/calculus' / name
stage = root / '.venv/work/kaggle/calculus_grouped_v8s_p2'
stage.mkdir(parents=True, exist_ok=True)
nbformat.write(notebook, destination)
nbformat.write(notebook, stage / name)
metadata = dict(id='trihuynhviprovcl/dentalselfie-calculus-p2-20261119',
    title='DentalSelfie Calculus P2 20261119', code_file=name, language='python',
    kernel_type='notebook', is_private=False, enable_gpu=True, enable_internet=True,
    machine_shape='NvidiaTeslaT4', dataset_sources=['singh868/multi-class-oral-disease-detection-dataset/1'],
    competition_sources=[], kernel_sources=[])
(stage / 'kernel-metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
print(destination)
