from pathlib import Path
import json,nbformat
root=Path.cwd();base=nbformat.read(root/'notebooks/calculus/14_20_calculus_oralhygiene_mixed.ipynb',4)
for variant,number in [('rtdetr','14_28'),('yolov9c','14_29')]:
 n=nbformat.from_dict(base);n.cells=[n.cells[i] for i in [0,1,2,3,4,5,6,9,10,13,14,15]]
 n.cells[0].source=f'''# {number.replace('_','.')} - Calculus detection with {variant}\n\nCompare a distinct pretrained detector architecture on the original 350-image grouped training split and unchanged 239-image grouped validation. RT-DETR uses a transformer decoder with end-to-end detection (https://arxiv.org/abs/2304.08069). YOLOv9 is motivated by GELAN and programmable-gradient-information research (https://arxiv.org/abs/2402.13616), but the Ultralytics pretrained implementation and this fine-tuning setup do not reproduce the original paper's full training scheme. This is an architecture comparison, with different batch sizes due to GPU memory, and results remain exploratory on a repeatedly used positive-only validation set. Source test images are excluded.'''
 n.cells[7].source='## 4. Inspect training labels\nVisualize source boxes and letterbox preprocessing; source annotations are not independently verified diagnoses.'
 train=n.cells[9].source.replace("name='calculus_oralhygiene_mixed'",f"name='calculus_{variant}'").replace('patience=0','patience=15').replace('save_period=10','save_period=5')
 if variant=='rtdetr':
  train=train.replace("model = YOLO('yolo11s.pt')","from ultralytics import RTDETR\nmodel = RTDETR('rtdetr-l.pt')").replace('batch=16','batch=4')
 else: train=train.replace("model = YOLO('yolo11s.pt')","model = YOLO('yolov9c.pt')").replace('batch=16','batch=8')
 n.cells[9].source=train
 val=n.cells[11].source.replace('calculus_oralhygiene_mixed',f'calculus_{variant}').replace('yolo11s-oralhygiene-mixed',variant).replace('batch=16',('batch=4' if variant=='rtdetr' else 'batch=8'))
 if variant=='rtdetr': val=val.replace('metrics = YOLO(str(best)).val','metrics = RTDETR(str(best)).val')
 n.cells[11].source=val
 name=f'{number}_calculus_{variant}.ipynb';stage=root/f'.venv/work/kaggle/calculus_{variant}';stage.mkdir(parents=True,exist_ok=True)
 nbformat.validate(n)
 for c in n.cells:
  if c.cell_type=='code' and not c.source.startswith('%'):compile(c.source,'notebook','exec')
 nbformat.write(n,root/'notebooks/calculus'/name);nbformat.write(n,stage/name)
 meta={'id':f'trihuynhviprovcl/ds-calculus-{variant}-grouped','title':f'DS Calculus {variant.upper()} Grouped','code_file':name,'language':'python','kernel_type':'notebook','is_private':False,'enable_gpu':True,'enable_internet':True,'machine_shape':'NvidiaTeslaT4','dataset_sources':['singh868/multi-class-oral-disease-detection-dataset/1'],'competition_sources':[],'kernel_sources':[]}
 (stage/'kernel-metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8');print(name)
