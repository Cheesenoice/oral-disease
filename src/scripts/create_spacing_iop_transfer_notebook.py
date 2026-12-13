"""Create the paired IOP tooth-mask transfer experiment notebook."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "notebooks/alignment/16_62_spacing_iop_anatomy_transfer.ipynb"

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}

def code(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": text.splitlines(keepends=True)}

cells = [
md("""# 16.62 - IOP Tooth-Mask Anatomy Pretraining vs Matched Spacing Baseline

## Research question

Does supervised tooth-boundary pretraining on the FDI 11/21 contours in IOP-Compass improve visible midline-gap detection after fine-tuning, compared with the same COCO-pretrained YOLO26s detector trained on the exact same spacing data?

This is a **paired method experiment**, not a claim that the new method is better. IOP supplies anatomy masks, not diastema labels. The source partitions were exposed during earlier exploratory work, so IOP validation/test metrics are prohibited. The only spacing evaluation is the frozen project validation, a reused development cohort.

| Arm | Initialization | Training | GPU |
|---|---|---|---|
| Control | COCO YOLO26s detection | Locked spacing train | T4 0 |
| Method | COCO YOLO26s-seg, tooth-mask adapted; compatible representation transferred to YOLO26s | Same locked spacing train | T4 1 |

Both arms use seed 42, 640 pixels, batch 16, AdamW, the same spacing labels and augmentation schedule. The method arm has a fixed 25-epoch auxiliary mask-pretraining stage before the matched spacing fine-tune. No test split is opened.
"""),
code("""%pip -q install ultralytics==8.4.183
"""),
md("""## 1. Verify runtime and imports

The paired comparison needs both Kaggle T4 devices. Each worker is pinned to one GPU and writes a separate log/checkpoint directory. A five-hour epoch-boundary guard leaves time to save outputs within Kaggle's session limit.
"""),
code("""from pathlib import Path
import hashlib, json, math, os, random, re, shutil, subprocess, sys, time
import numpy as np, pandas as pd, matplotlib.pyplot as plt, torch, yaml
from PIL import Image, ImageDraw
from IPython.display import display
from ultralytics import YOLO

INPUT=Path('/kaggle/input'); OUT=Path('/kaggle/working/spacing_iop_transfer'); OUT.mkdir(parents=True,exist_ok=True)
assert torch.cuda.is_available() and torch.cuda.device_count() >= 2, 'This paired notebook requires both T4 GPUs.'
GPU_NAMES=[torch.cuda.get_device_name(i) for i in range(2)]
assert all('T4' in x for x in GPU_NAMES),GPU_NAMES
assert __import__('ultralytics').__version__=='8.4.183'
print({'gpus':GPU_NAMES,'torch':torch.__version__,'ultralytics':__import__('ultralytics').__version__})
"""),
md("""## 2. Load the frozen spacing source and preserve the evaluation lock

Find the manifest by its SHA-256 rather than by a guessed folder name. Remove the four known train-side duplicate-frame sample IDs. Keep all 477 primary validation rows; exclude the four known overlap entries only from the predeclared 473-image sensitivity cohort.
"""),
code("""EXPECTED_MANIFEST='38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b'
TRAIN_OVERLAP_IDS={'d7f3e2f640c5c219cf0486d4','cdd4842bb15ff4a10286b1d2','2d317bf73290741503a7b773','84558726296547622c33c6cf'}
VALID_OVERLAP_IDS={'ebb582d897abd9e1f55f4618','1a279792c0f591cf6dabe546','f8c55f96a0c5d7e0fe735d32','5b52ca77ecd22069f79c356d'}
def sha256_file(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

manifests=[p for p in INPUT.rglob('manifest.csv') if sha256_file(p)==EXPECTED_MANIFEST]
assert len(manifests)==1,manifests
SOURCE=manifests[0].parent; frame=pd.read_csv(manifests[0],dtype={'sample_id':str,'group_id_sha256_20':str})
assert len(frame)==15511 and frame.sample_id.is_unique
assert frame.split.value_counts().to_dict()=={'train':15034,'valid':477}
assert not (SOURCE/'test').exists(), 'Do not attach or open the source test split.'
assert TRAIN_OVERLAP_IDS.issubset(set(frame.loc[frame.split.eq('train'),'sample_id']))
assert VALID_OVERLAP_IDS.issubset(set(frame.loc[frame.split.eq('valid'),'sample_id']))
train_rows=frame[frame.split.eq('train') & ~frame.sample_id.isin(TRAIN_OVERLAP_IDS)].copy()
valid_rows=frame[frame.split.eq('valid')].copy()
sensitivity_rows=valid_rows[~valid_rows.sample_id.isin(VALID_OVERLAP_IDS)].copy()
assert len(train_rows)==15030 and len(valid_rows)==477 and len(sensitivity_rows)==473
print({'manifest_sha256':EXPECTED_MANIFEST,'train_images':len(train_rows),'primary_valid':len(valid_rows),'sensitivity_valid':len(sensitivity_rows),'source_test_opened':False})
"""),
md("""## 3. Build class-filtered spacing data

The frozen source has `gap_or_spacing` as YOLO class 0 and malposition as class 1. Keep only class 0, verify each label file against its manifest hash, and preserve the same filtered train and validation examples for both arms.
"""),
code("""SPACING=Path('/kaggle/working/spacing_locked'); spacing_counts={}
for split,rows in [('train',train_rows),('valid',valid_rows),('valid_sensitivity',sensitivity_rows)]:
    image_dir=SPACING/split/'images'; label_dir=SPACING/split/'labels'
    image_dir.mkdir(parents=True,exist_ok=True); label_dir.mkdir(parents=True,exist_ok=True)
    total_boxes=positive=0
    for i,row in enumerate(rows.itertuples(index=False),1):
        source_image=SOURCE/row.image; source_label=SOURCE/row.label
        assert source_image.is_file() and source_label.is_file()
        raw=source_label.read_bytes(); assert hashlib.sha256(raw).hexdigest()==row.label_sha256
        kept=[]
        for line in raw.decode('utf-8').splitlines():
            fields=line.split(); assert len(fields)==5
            if fields[0]=='0': kept.append(line)
            else: assert fields[0]=='1',fields
        assert len(kept)==int(row.gap_or_spacing_boxes)
        dest_image=image_dir/source_image.name; dest_label=label_dir/(source_image.stem+'.txt')
        if not dest_image.exists(): dest_image.symlink_to(source_image)
        dest_label.write_text(('\\n'.join(kept)+'\\n') if kept else '',encoding='utf-8')
        total_boxes+=len(kept); positive+=bool(kept)
        if i%3000==0: print(split,i,'/',len(rows),flush=True)
    spacing_counts[split]={'images':len(rows),'positive_images':positive,'gap_boxes':total_boxes}
    print(split,spacing_counts[split])
assert sum(1 for _ in (SPACING/'train/images').iterdir())==15030
assert sum(1 for _ in (SPACING/'valid/images').iterdir())==477
assert spacing_counts['train']['gap_boxes']==8223
assert spacing_counts['valid']['gap_boxes']==215
assert spacing_counts['valid_sensitivity']['gap_boxes']==213
SPACING_YAML=SPACING/'data.yaml'
SPACING_YAML.write_text(yaml.safe_dump({'path':str(SPACING),'train':'train/images','val':'valid/images','names':{0:'gap_or_spacing'}},sort_keys=False))
SENSITIVITY_YAML=SPACING/'sensitivity.yaml'
SENSITIVITY_YAML.write_text(yaml.safe_dump({'path':str(SPACING),'train':'train/images','val':'valid_sensitivity/images','names':{0:'gap_or_spacing'}},sort_keys=False))
print(SPACING_YAML.read_text())
"""),
md("""## 4. Convert IOP-Compass FDI 11/21 tooth contours to segmentation labels

IOP has standardized center-view photos with tooth-instance contours but no diastema annotations. Source partitions are intentionally ignored; valid masks are assigned to a new deterministic patient-grouped 90/10 train/internal-dev split only for the segmentation pretraining loop. The internal-dev score is not a benchmark and will not be used as a project result.

Each selected central tooth must have exactly one valid polygon with coordinates inside the image. Quarantine malformed or multi-contour cases rather than guessing how to join contours. A deterministic overlay review and manifest hash make the conversion auditable before either GPU worker starts.
"""),
code("""iop_images=sorted(INPUT.rglob('IOP_Center_*.png'))
assert len(iop_images)==1000,len(iop_images)
MASK=Path('/kaggle/working/iop_central_masks')
for split in ['train','valid']:
    (MASK/split/'images').mkdir(parents=True,exist_ok=True); (MASK/split/'labels').mkdir(parents=True,exist_ok=True)
records=[]; quarantine=[]
for image_path in iop_images:
    patient_dir=image_path.parent; ann_path=image_path.with_suffix('.json')
    if not ann_path.is_file(): quarantine.append({'image':image_path.name,'reason':'missing_json'}); continue
    payload=json.loads(ann_path.read_text(encoding='utf-8'))
    by_fdi={str(t.get('FDI_NUM')):t for t in payload.get('teeth',[]) if str(t.get('FDI_NUM')) in {'11','21'}}
    if set(by_fdi)!={'11','21'}: quarantine.append({'image':image_path.name,'reason':'missing_11_or_21'}); continue
    with Image.open(image_path) as im: width,height=im.size; im.verify()
    polygons=[]; reason=None
    for fdi in ['11','21']:
        tooth=by_fdi[fdi]; contours=tooth.get('contours') or ([tooth.get('contour')] if tooth.get('contour') else [])
        contours=[c for c in contours if isinstance(c,list) and len(c)>=3]
        if len(contours)!=1: reason=f'FDI_{fdi}_contour_count_{len(contours)}'; break
        pts=np.asarray(contours[0],dtype=np.float64)
        if pts.ndim!=2 or pts.shape[1]!=2 or not np.isfinite(pts).all(): reason=f'FDI_{fdi}_malformed'; break
        if (pts[:,0]<0).any() or (pts[:,0]>=width).any() or (pts[:,1]<0).any() or (pts[:,1]>=height).any(): reason=f'FDI_{fdi}_out_of_bounds'; break
        if len(np.unique(pts,axis=0))<3: reason=f'FDI_{fdi}_degenerate'; break
        norm=pts/np.array([width,height],dtype=np.float64)
        polygons.append((0 if fdi=='11' else 1,norm))
    if reason: quarantine.append({'image':image_path.name,'reason':reason}); continue
    folder_match=re.search(r'Patient_(\\d+)$',patient_dir.name); assert folder_match,patient_dir
    group=int(folder_match.group(1)); label_lines=[]
    for class_id,pts in polygons:
        flat=' '.join(f'{v:.8f}' for v in pts.reshape(-1))
        label_lines.append(f'{class_id} {flat}')
    split='valid' if random.Random(20261123+group).random()<0.10 else 'train'
    out_image=MASK/split/'images'/image_path.name; out_label=MASK/split/'labels'/(image_path.stem+'.txt')
    out_image.symlink_to(image_path); out_label.write_text('\\n'.join(label_lines)+'\\n',encoding='utf-8')
    records.append({'group_id':group,'split':split,'image':image_path.name,'image_sha256':sha256_file(image_path),'annotation_sha256':sha256_file(ann_path),'label_sha256':sha256_file(out_label),'width':width,'height':height,'instances':2})
assert len(records)>=900, f'Mask conversion yielded too few images: {len(records)}'
assert len({r['group_id'] for r in records})==len(records)
assert all(sum(r['split']==s for r in records)>0 for s in ['train','valid'])
mask_manifest=pd.DataFrame(records).sort_values('group_id').reset_index(drop=True)
mask_csv=OUT/'iop_central_mask_manifest.csv'; mask_csv.write_text(mask_manifest.to_csv(index=False),encoding='utf-8')
MASK_MANIFEST_SHA=sha256_file(mask_csv)
(OUT/'iop_mask_quarantine.csv').write_text(pd.DataFrame(quarantine).to_csv(index=False),encoding='utf-8')
MASK_YAML=MASK/'data.yaml'; MASK_YAML.write_text(yaml.safe_dump({'path':str(MASK),'train':'train/images','val':'valid/images','names':{0:'FDI_11_upper_right_central_incisor',1:'FDI_21_upper_left_central_incisor'}},sort_keys=False))
counts=mask_manifest.groupby('split').agg(images=('image','size'),patients=('group_id','nunique'),instances=('instances','sum'))
display(counts); print({'converted_images':len(records),'quarantined':len(quarantine),'manifest_sha256':MASK_MANIFEST_SHA,'source_split_claimed':False})
"""),
md("""## 5. Visual QA of converted contours

The overlay is a conversion sanity check, not clinical review. Each image should show distinct left/right central-incisor masks aligned with the source tooth contours. If the display is wrong or the converted count falls below the gate, the notebook stops before launching training.
"""),
code("""rng=random.Random(42); examples=rng.sample(records,min(12,len(records)))
fig,axes=plt.subplots(math.ceil(len(examples)/3),3,figsize=(15,4*math.ceil(len(examples)/3)))
for ax,row in zip(np.asarray(axes).reshape(-1),examples):
    image_path=MASK/row['split']/'images'/row['image']; label_path=MASK/row['split']/'labels'/(Path(row['image']).stem+'.txt')
    image=Image.open(image_path).convert('RGB'); W,H=image.size; draw=ImageDraw.Draw(image,'RGBA')
    colors=[(20,200,255,110),(255,140,20,110)]
    for line in label_path.read_text().splitlines():
        parts=line.split(); cls=int(parts[0]); xy=np.array(list(map(float,parts[1:])),dtype=float).reshape(-1,2)*np.array([W,H])
        points=[tuple(map(float,p)) for p in xy]; draw.polygon(points,fill=colors[cls],outline=(255,255,255,255),width=max(2,W//1200))
    ax.imshow(image); ax.set_title(f"Patient group {row['group_id']} / {row['split']}"); ax.axis('off')
for ax in np.asarray(axes).reshape(-1)[len(examples):]: ax.axis('off')
plt.tight_layout(); plt.show()
"""),
md("""## 6. Write two isolated training workers

The control and method run concurrently on different T4s. The method first trains YOLO26s-seg on the verified two-tooth mask task for 25 epochs, then transfers only shared representation tensors into a fresh COCO YOLO26s detector and fine-tunes on the same spacing data. Both spacing stages share the same schedule. The task heads are never copied across tasks.
"""),
code("""WORKER=OUT/'train_worker.py'
WORKER.write_text(r'''import argparse,hashlib,json,re,time
from pathlib import Path
import pandas as pd, torch
from ultralytics import YOLO
p=argparse.ArgumentParser();p.add_argument('--arm',required=True);p.add_argument('--device',type=int,required=True);p.add_argument('--spacing',required=True);p.add_argument('--mask',required=True);p.add_argument('--out',required=True);a=p.parse_args()
root=Path(a.out); root.mkdir(parents=True,exist_ok=True)
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def guard(start):
 def cb(trainer):
  if time.monotonic()-start>5*3600: trainer.stop=True; print('Five-hour epoch-boundary guard reached',flush=True)
 return cb
if a.arm=='control':
 model=YOLO('yolo26s.pt'); starts=time.monotonic(); model.add_callback('on_train_epoch_end',guard(starts))
 model.train(data=a.spacing,epochs=60,patience=10,imgsz=640,batch=16,device=a.device,workers=2,seed=42,deterministic=True,optimizer='AdamW',lr0=.001,weight_decay=.0005,mosaic=.5,close_mosaic=10,project=str(root),name='spacing_control',save=True,save_period=5,plots=True,verbose=True)
 spacing_run=root/'spacing_control'
else:
 seg=YOLO('yolo26s-seg.pt'); pre_start=time.monotonic(); seg.add_callback('on_train_epoch_end',guard(pre_start))
 seg.train(data=a.mask,epochs=25,patience=6,imgsz=640,batch=16,device=a.device,workers=2,seed=42,deterministic=True,optimizer='AdamW',lr0=.001,weight_decay=.0005,mosaic=.3,close_mosaic=5,project=str(root),name='central_tooth_mask_pretrain',save=True,save_period=5,plots=True,verbose=True)
 seg_best=root/'central_tooth_mask_pretrain'/'weights'/'best.pt'; assert seg_best.is_file(),seg_best
 source=YOLO(str(seg_best)); detect=YOLO('yolo26s.pt')
 src=source.model.state_dict(); dst=detect.model.state_dict(); head=len(detect.model.model)-1
 def layer(k):
  m=re.match(r'model\\.(\\d+)\\.',k); return int(m.group(1)) if m else None
 shared={k:v for k,v in src.items() if k in dst and tuple(v.shape)==tuple(dst[k].shape) and layer(k) is not None and layer(k)<head}
 target={k:v for k,v in dst.items() if layer(k) is not None and layer(k)<head}
 fraction=sum(v.numel() for v in shared.values())/max(1,sum(v.numel() for v in target.values()))
 assert fraction>=.90,f'weight transfer gate failed: {fraction:.4f}'
 detect.model.load_state_dict(shared,strict=False)
 (root/'transfer_receipt.json').write_text(json.dumps({'compatible_tensors':len(shared),'target_tensors':len(target),'representation_parameter_fraction':fraction,'seg_checkpoint_sha256':sha(seg_best),'detect_coco_checkpoint_sha256':sha(Path('yolo26s.pt'))},indent=2))
 fine_start=time.monotonic(); detect.add_callback('on_train_epoch_end',guard(fine_start))
 detect.train(data=a.spacing,epochs=60,patience=10,imgsz=640,batch=16,device=a.device,workers=2,seed=42,deterministic=True,optimizer='AdamW',lr0=.001,weight_decay=.0005,mosaic=.5,close_mosaic=10,project=str(root),name='spacing_anatomy_transfer',save=True,save_period=5,plots=True,verbose=True)
 spacing_run=root/'spacing_anatomy_transfer'
best=spacing_run/'weights'/'best.pt'; assert best.is_file(),best
history=pd.read_csv(spacing_run/'results.csv');history.columns=history.columns.str.strip()
metrics=YOLO(str(best)).val(data=a.spacing,imgsz=640,batch=16,device=a.device,workers=2,plots=True)
result={'arm':a.arm,'device':torch.cuda.get_device_name(a.device),'epochs_completed':len(history),'best_sha256':sha(best),'metrics':metrics.results_dict,'validation_reused':True,'source_test_used':False}
(spacing_run/'result.json').write_text(json.dumps(result,indent=2,default=str));print(json.dumps(result,indent=2,default=str),flush=True)
''',encoding='utf-8')
print(WORKER.read_text()[:500])
"""),
md("""## 7. Launch the matched arms on separate T4s

The workers share the read-only prepared data but have separate devices and output directories. Logs are continuously flushed to the Kaggle output area. Do not stop/restart a worker unless its log shows a real failure.
"""),
code("""for checkpoint in ['yolo26s.pt','yolo26s-seg.pt']:
    _=YOLO(checkpoint)
    assert Path(checkpoint).is_file()
    print({'checkpoint':checkpoint,'sha256':sha256_file(checkpoint)})
processes={}; handles={}
for arm,device in [('control',0),('anatomy_transfer',1)]:
    log=(OUT/f'{arm}.log').open('w',encoding='utf-8'); handles[arm]=log
    args=[sys.executable,str(WORKER),'--arm',arm,'--device',str(device),'--spacing',str(SPACING_YAML),'--mask',str(MASK_YAML),'--out',str(OUT/arm)]
    processes[arm]=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT)
    print({'arm':arm,'device':device,'pid':processes[arm].pid,'log':str(OUT/f'{arm}.log')},flush=True)
deadline=time.monotonic()+6.5*3600
while any(p.poll() is None for p in processes.values()):
    states={k:p.poll() for k,p in processes.items()}; print({'worker_exit_codes':states,'elapsed_hours':round((6.5*3600-(deadline-time.monotonic()))/3600,2)},flush=True)
    if time.monotonic()>deadline:
        for p in processes.values():
            if p.poll() is None: p.terminate()
        raise TimeoutError('Six-and-a-half-hour hard notebook guard reached; inspect saved checkpoints/logs before resuming.')
    time.sleep(300)
for log in handles.values(): log.close()
assert all(p.returncode==0 for p in processes.values()),{k:p.returncode for k,p in processes.items()}
"""),
md("""## 8. Compare both arms on identical locked validation cohorts

Report AP50, AP50-95, precision and recall on all 477 rows and the predeclared 473-row sensitivity cohort. These are repeated-use development results, not independent generalization. Include the pretraining data manifest, exact checkpoint hashes, epoch counts and latency in the receipt.
"""),
code("""arm_results={}
for arm,run_name,device in [('control','spacing_control',0),('anatomy_transfer','spacing_anatomy_transfer',1)]:
    run=OUT/arm/run_name; best=run/'weights'/'best.pt'; assert best.is_file(),best
    history=pd.read_csv(run/'results.csv');history.columns=history.columns.str.strip()
    primary=YOLO(str(best)).val(data=str(SPACING_YAML),imgsz=640,batch=16,device=device,workers=2,plots=True)
    sensitivity=YOLO(str(best)).val(data=str(SENSITIVITY_YAML),imgsz=640,batch=16,device=device,workers=2,plots=False)
    arm_results[arm]={'run':run_name,'epochs':len(history),'checkpoint_sha256':sha256_file(best),'primary_477':primary.results_dict,'sensitivity_473':sensitivity.results_dict}
    shutil.copy2(best,OUT/f'{arm}_best.pt'); shutil.copy2(run/'results.csv',OUT/f'{arm}_results.csv')
comparison={'experiment':'matched_yolo26s_iop_central_tooth_mask_transfer','spacing_manifest_sha256':EXPECTED_MANIFEST,'mask_manifest_sha256':MASK_MANIFEST_SHA,'mask_images':len(records),'mask_split_counts':mask_manifest.groupby('split').size().to_dict(),'mask_class_ids':{'0':'FDI 11','1':'FDI 21'},'primary_validation_images':477,'sensitivity_validation_images':473,'source_test_used':False,'patient_independence_verified':False,'validation_reused':True,'source_negative_labels_clinically_verified':False,'arms':arm_results}
(OUT/'comparison.json').write_text(json.dumps(comparison,indent=2,default=str),encoding='utf-8')
display(pd.DataFrame({arm:{'AP50':v['primary_477'].get('metrics/mAP50(B)'),'AP50-95':v['primary_477'].get('metrics/mAP50-95(B)'),'precision':v['primary_477'].get('metrics/precision(B)'),'recall':v['primary_477'].get('metrics/recall(B)'),'epochs':v['epochs']} for arm,v in arm_results.items()}).T)
print(json.dumps(comparison,indent=2,default=str))
"""),
md("""## Decision rule

Promote the anatomy-pretrained model only if both AP50 and AP50-95 improve over the matched control on the unchanged validation, with no material recall collapse and an acceptable runtime profile. Otherwise retain the simpler control. Regardless of the result, report both arms and all limits. Do not tune on the test split or describe the reused validation as external validation.
""")
]

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python", "version": "3.11.0"}, "kaggle": {"accelerator": "GPU T4 x2", "dataSources": [{"sourceType": "datasetVersion", "sourceId": "ahmedbassuni/iop-compass-teeth-dataset"}, {"sourceType": "datasetVersion", "sourceId": "trihuynhviprovcl/dentalselfie-visible-alignment-v2/1"}] }}, "nbformat": 4, "nbformat_minor": 5}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print(OUT)
