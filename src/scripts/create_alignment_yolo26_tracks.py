from pathlib import Path
import json,nbformat
root=Path.cwd();md=nbformat.v4.new_markdown_cell
# Crowd: architecture comparison on frozen source-defined evaluation.
n=nbformat.read(root/'notebooks/alignment/16_25_gigikita_crowding_yolo11s_seed42.ipynb',4)
n.cells[0].source='# 16.33 - Crowding YOLO26s architecture comparison\n\nTrain a pretrained YOLO26s on the frozen GigiKita source-defined crowding dataset and compare with the earlier YOLO11s results. The validation was used repeatedly; grouping is approximate and patient independence is unknown. No source test images are opened.'
n.cells[1].source='## 1. Research question\nCan a different pretrained detector architecture improve source-defined crowding localization? Compare the same locked source split; this is a development comparison, not clinical accuracy.'
n.cells[6].source='## 4. Record the prior source baseline\nThe earlier 640-pixel YOLO11s achieved 66.63% mAP50 with seed 51324; the seed-42 repeat achieved 67.26%. Their environment differs from this YOLO26s run.'
n.cells[8].source='## 5. Install the detector\nYOLO26 requires a newer Ultralytics release than the previous YOLO11 baseline.'
n.cells[9].source=n.cells[9].source.replace('8.3.203','8.4.183')
n.cells[10].source='## 6. Train YOLO26s\nUse the frozen training data, one T4 worker, a 37-epoch cap, early stopping, and periodic checkpoint saving.'
n.cells[11].source=n.cells[11].source.replace("YOLO('yolo11s.pt')","YOLO('yolo26s.pt')").replace('device=[0, 1]','device=0').replace('save=True, plots=True','save=True, save_period=5, plots=True').replace('crowding_yolo11s_640_matched_seed42','crowding_yolo26s_640_seed42')
n.cells[15].source=n.cells[15].source.replace("'device': '0,1'","'device': '0'").replace('crowding_seed42_artifacts','crowding_yolo26s_artifacts').replace("'task': 'source-defined crowded object detection'","'task': 'source-defined crowded object detection', 'model': 'yolo26s', 'validation_reused': True, 'patient_independence_verified': False")
n.cells[16].source='## 9. Compare architectures\nThe reference uses a different software version and seed, so the observed difference is exploratory.'
n.cells[17].source=n.cells[17].source.replace('seed_42_repeat','yolo26s_seed42').replace('delta_seed42_minus_seed51324_percentage_points','delta_yolo26s_minus_yolo11s_percentage_points')
# Spacing: equivalent architecture comparison on fixed tiny source cohort.
s=nbformat.read(root/'notebooks/alignment/16_28_teeth_gap_yolov8s_p2.ipynb',4)
s.cells[0].source='# 16.34 - Spacing YOLO26s architecture comparison\n\nTrain a pretrained YOLO26s on the existing 119-image training set and fixed 22-image validation. This is a small source-defined positive-only development cohort; annotation semantics are heterogeneous, and patient independence is unknown. The source test remains unopened.'
s.cells[2].source=s.cells[2].source.replace('8.3.228','8.4.183')
s.cells[7].source='## 4. Train the pretrained YOLO26s detector\nCompare a newer single-stage detector with the earlier YOLOv8s-P2 model using the same frozen source split.'
a=s.cells[8].source.index('import ultralytics');b=s.cells[8].source.index('model.info()',a)
s.cells[8].source=s.cells[8].source[:a]+"model=YOLO('yolo26s.pt')\n"+s.cells[8].source[b:]
s.cells[8].source=s.cells[8].source.replace('teeth_gap_v8s_p2','teeth_gap_yolo26s')
s.cells[10].source=s.cells[10].source.replace('teeth_gap_v8s_p2','teeth_gap_yolo26s').replace("model='yolov8s-p2'","model='yolo26s'")
for n,name,folder,kid,title,dataset in [(n,'16_33_crowding_yolo26s.ipynb','crowding_yolo26s','ds-crowding-yolo26s-v1','DS Crowding YOLO26s V1','trihuynhviprovcl/dentalselfie-crowding-gigikita-v1/1'),(s,'16_34_spacing_yolo26s.ipynb','spacing_yolo26s','ds-spacing-yolo26s-v1','DS Spacing YOLO26s V1','trihuynhviprovcl/dentalselfie-teeth-gap-20261119/1')]:
 stage=root/'.venv/work/kaggle'/folder;stage.mkdir(parents=True,exist_ok=True);nbformat.validate(n)
 for cell in n.cells:
  if cell.cell_type=='code' and not cell.source.lstrip().startswith('%'):compile(cell.source,'notebook','exec')
 nbformat.write(n,root/'notebooks/alignment'/name);nbformat.write(n,stage/name)
 meta=dict(id='trihuynhviprovcl/'+kid,title=title,code_file=name,language='python',kernel_type='notebook',is_private=True,enable_gpu=True,enable_internet=True,machine_shape='NvidiaTeslaT4',dataset_sources=[dataset],competition_sources=[],kernel_sources=[])
 (stage/'kernel-metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf8');print(name)
