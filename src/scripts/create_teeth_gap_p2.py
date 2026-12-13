"""Build an extra-high-resolution-head spacing comparison."""
from pathlib import Path
import json
import nbformat

root=Path(__file__).resolve().parents[2]
notebook=nbformat.read(root/'notebooks/alignment/16_27_teeth_gap_yolo11s_baseline.ipynb',4)
notebook.cells[0].source='''# 16.28 - P2 detector for visible spacing

Spacing boxes in this source are small regions between teeth. Compare an official YOLOv8s P2 architecture, which adds a stride-4 detection head, with the YOLO11s baseline on the same grouped source split. Architecture and pretrained weights both differ. The benchmark contains 22 validation images, 35 boxes and 14 visual groups, and does not establish patient-level performance.'''
notebook.cells[7].source='## 4. Train the small-region P2 detector\nInitialize the P2 architecture with compatible YOLOv8s pretrained tensors and train on the fixed grouped data. The transfer log records partial initialization.'
notebook.cells[8].source=(notebook.cells[8].source.replace("model=YOLO('yolo11s.pt')", """import ultralytics
config_source=Path(ultralytics.__file__).parent/'cfg/models/v8/yolov8-p2.yaml'
assert config_source.exists()
config=Path('/kaggle/working/yolov8s-p2.yaml'); shutil.copyfile(config_source,config)
model=YOLO(str(config)).load('yolov8s.pt')
model.info()""").replace("name='teeth_gap_yolo11s'","name='teeth_gap_v8s_p2'"))
notebook.cells[10].source=(notebook.cells[10].source.replace('runs/teeth_gap_yolo11s','runs/teeth_gap_v8s_p2').replace("model='yolo11s'","model='yolov8s-p2'"))
name='16_28_teeth_gap_yolov8s_p2.ipynb'
stage=root/'.venv/work/kaggle/teeth_gap_p2';stage.mkdir(parents=True,exist_ok=True)
nbformat.write(notebook,root/'notebooks/alignment'/name);nbformat.write(notebook,stage/name)
meta=dict(id='trihuynhviprovcl/dentalselfie-teeth-gap-v8s-p2',title='DentalSelfie Teeth Gap V8s P2',code_file=name,
    language='python',kernel_type='notebook',is_private=False,enable_gpu=True,enable_internet=True,machine_shape='NvidiaTeslaT4',
    dataset_sources=['trihuynhviprovcl/dentalselfie-teeth-gap-20261119/1'],competition_sources=[],kernel_sources=[])
(stage/'kernel-metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
print(name)
