"""Create a source-specific spacing detector baseline notebook."""
from pathlib import Path
import hashlib
import json
import nbformat

root=Path(__file__).resolve().parents[2]
manifest=(root/'docs/reports/alignment/teeth_gap_v1/manifest.csv').read_bytes()
digest=hashlib.sha256(manifest).hexdigest()

def md(text): return nbformat.v4.new_markdown_cell(text)
def code(text): return nbformat.v4.new_code_cell(text)
cells=[
    md('''# 16.27 - Source-specific spacing detector baseline

Train a single-class detector for source-defined visible gaps in the teeth_gap v1 dataset. The grouped validation set has 22 positive images and 35 boxes. The small, positive-only cohort, unknown patient identity, facial crops and source labels limit conclusions. Do not compare its metric directly with the project 477-image two-class validation. The source test remains unopened.'''),
    md('## 1. Set up the detector\nUse the same reproducible library and request one GPU.'),
    code('%pip install -q ultralytics==8.3.228'),
    md('## 2. Verify frozen data and provenance\nMount the published grouped dataset, verify its manifest checksum, image counts and absence of a test directory.'),
    code(f'''from pathlib import Path
import hashlib, json, zipfile, shutil, time
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
import torch
from ultralytics import YOLO
assert torch.cuda.is_available()
print('GPUs:', [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())])
expected = '{digest}'
matches = [p for p in Path('/kaggle/input').rglob('manifest.csv') if hashlib.sha256(p.read_bytes()).hexdigest() == expected]
if matches:
    assert len(matches) == 1
    data_root = matches[0].parent
else:
    archives = list(Path('/kaggle/input').rglob('teeth_gap_grouped.zip'))
    assert len(archives) == 1, archives
    data_root = Path('/tmp/teeth_gap_v1')
    data_root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archives[0]) as archive: archive.extractall(data_root)
assert hashlib.sha256((data_root/'manifest.csv').read_bytes()).hexdigest() == expected
summary = json.loads((data_root/'summary.json').read_text())
assert summary['source_test_opened'] is False and not (data_root/'test').exists()
for split, count in [('train',119),('valid',22)]:
    assert len(list((data_root/split/'images').iterdir())) == count
    assert len(list((data_root/split/'labels').glob('*.txt'))) == count
display(pd.DataFrame(summary['counts']).T)
print('Manifest SHA256:',expected)'''),
    md('## 3. Verify each annotation and inspect examples\nConfirm image/label pairing and display boxes. Bounding boxes localize the source definition of a visible gap.'),
    code('''from PIL import ImageDraw
frame = pd.read_csv(data_root/'manifest.csv')
for row in frame.itertuples():
    image = data_root/row.split/'images'/row.output_image
    label = data_root/row.split/'labels'/(Path(row.output_image).stem+'.txt')
    assert hashlib.sha256(image.read_bytes()).hexdigest() == row.image_sha256
    assert hashlib.sha256(label.read_bytes()).hexdigest() == row.label_sha256
fig, axes = plt.subplots(1,4,figsize=(14,4))
for ax,row in zip(axes, frame[frame.split=='train'].head(4).itertuples()):
    image=Image.open(data_root/row.split/'images'/row.output_image).convert('RGB')
    draw=ImageDraw.Draw(image)
    for line in (data_root/row.split/'labels'/(Path(row.output_image).stem+'.txt')).read_text().splitlines():
        _,x,y,w,h=map(float,line.split())
        draw.rectangle(((x-w/2)*image.width,(y-h/2)*image.height,(x+w/2)*image.width,(y+h/2)*image.height),outline='red',width=2)
    ax.imshow(image); ax.axis('off')
plt.tight_layout(); plt.show()'''),
    md('## 4. Train YOLO11s\nUse COCO-initialized weights and standard detection fine-tuning. Save periodic checkpoints and enforce a five-hour epoch-boundary guard.'),
    code('''data_yaml = Path('/tmp/teeth_gap_data.yaml')
data_yaml.write_text(f"path: {data_root}\\ntrain: train/images\\nval: valid/images\\nnames:\\n  0: spacing\\n")
model=YOLO('yolo11s.pt')
started=time.monotonic()
def time_guard(trainer):
    if time.monotonic()-started > 5*3600:
        trainer.stop=True
        print('Five-hour guard reached')
model.add_callback('on_train_epoch_end',time_guard)
result=model.train(data=str(data_yaml),epochs=100,patience=15,imgsz=640,batch=16,device=0,workers=2,
    seed=42,deterministic=True,optimizer='AdamW',lr0=.001,weight_decay=.0005,
    project='/kaggle/working/runs',name='teeth_gap_yolo11s',save=True,save_period=10,plots=True)
print('Training finished')'''),
    md('## 5. Re-evaluate the selected checkpoint\nSave validation metrics and hashes. This is a positive-only source-specific pilot.'),
    code('''run=Path('/kaggle/working/runs/teeth_gap_yolo11s')
history=pd.read_csv(run/'results.csv'); history.columns=history.columns.str.strip()
display(history.tail())
history.plot(x='epoch',y=['metrics/mAP50(B)','metrics/mAP50-95(B)'],grid=True); plt.show()
best=run/'weights/best.pt'
assert best.exists()
metrics=YOLO(str(best)).val(data=str(data_yaml),imgsz=640,batch=16,device=0,workers=2,plots=True)
result=dict(model='yolo11s', manifest_sha256=expected, completed_epochs=len(history),
    best_sha256=hashlib.sha256(best.read_bytes()).hexdigest(), metrics=metrics.results_dict,
    positive_only=True, validation_images=22, validation_boxes=35, validation_groups=14)
Path('/kaggle/working/summary.json').write_text(json.dumps(result,indent=2,default=str))
print(json.dumps(result,indent=2,default=str))'''),
    md('## 6. Measure recall by visual group\nOne-to-one match predictions at confidence 0.25 and IoU 0.5. Report grouped recall because some images show related views. This is a source-level diagnostic.'),
    code('''import numpy as np
detector=YOLO(str(best))
records=[]
for row in frame[frame.split=='valid'].itertuples():
    path=data_root/'valid/images'/row.output_image
    label=data_root/'valid/labels'/(Path(row.output_image).stem+'.txt')
    with Image.open(path) as image: width,height=image.size
    truths=[]
    for line in label.read_text().splitlines():
        _,x,y,w,h=map(float,line.split())
        truths.append(np.array([(x-w/2)*width,(y-h/2)*height,(x+w/2)*width,(y+h/2)*height]))
    output=detector.predict(source=str(path),imgsz=640,device=0,conf=.25,verbose=False)[0]
    matched=set()
    for box in output.boxes.xyxy.cpu().numpy():
        options=[]
        for i,truth in enumerate(truths):
            if i in matched: continue
            intersection=np.maximum(0,np.minimum(box[2:],truth[2:])-np.maximum(box[:2],truth[:2])).prod()
            union=np.maximum(0,box[2:]-box[:2]).prod()+np.maximum(0,truth[2:]-truth[:2]).prod()-intersection
            options.append((intersection/union if union else 0,i))
        if options and max(options)[0]>=.5: matched.add(max(options)[1])
    records.append(dict(group=row.group,boxes=len(truths),matched=len(matched)))
grouped=pd.DataFrame(records).groupby('group').agg(images=('boxes','size'),boxes=('boxes','sum'),matched=('matched','sum'))
grouped['recall']=grouped.matched/grouped.boxes
display(grouped.sort_values('recall')); grouped.to_csv('/kaggle/working/group_recall.csv')
print('Groups:',len(grouped),'mean group recall:',float(grouped.recall.mean()))''')]
notebook=nbformat.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}})
name='16_27_teeth_gap_yolo11s_baseline.ipynb'
stage=root/'.venv/work/kaggle/teeth_gap_baseline';stage.mkdir(parents=True,exist_ok=True)
nbformat.write(notebook,root/'notebooks/alignment'/name); nbformat.write(notebook,stage/name)
meta=dict(id='trihuynhviprovcl/dentalselfie-teeth-gap-yolo11s',title='DentalSelfie Teeth Gap YOLO11s',
    code_file=name,language='python',kernel_type='notebook',is_private=False,enable_gpu=True,enable_internet=True,
    machine_shape='NvidiaTeslaT4',dataset_sources=['trihuynhviprovcl/dentalselfie-teeth-gap-20261119/1'],
    competition_sources=[],kernel_sources=[])
(stage/'kernel-metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
print(name,digest)
