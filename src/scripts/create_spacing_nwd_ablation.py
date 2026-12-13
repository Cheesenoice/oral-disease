"""Create a matched CIoU vs CIoU-NWD YOLO26s spacing ablation."""
from __future__ import annotations

import json
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "notebooks/alignment/16_64_spacing_ciou_nwd_ablation.ipynb"
STAGE = ROOT / ".venv/work/kaggle/spacing_nwd_ablation"
MANIFEST_SHA = "38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b"
MASK_CKPT_SHA = "e70739ddc2d48163d2aab75bc4116294189253c325e77f960dbe02aad4dd5337"

md = nbformat.v4.new_markdown_cell
code = nbformat.v4.new_code_cell
cells = [
    md("""# 16.64 - CIoU vs CIoU-NWD Spacing Regression

## Research question

Can a scale-tolerant normalized Wasserstein distance (NWD) term improve localization of tiny visible-gap boxes when combined with YOLO26's native CIoU regression objective?

Both arms start from exactly the same detector state: the COCO YOLO26s detector with the compatible representation tensors copied from the already-trained IOP FDI 11/21 tooth-mask model. Both use the same frozen spacing train/validation IDs, seed, schedule, augmentations, task-aligned assignment, class loss, and YOLO26 L1 distance term. The only intended difference is the box-overlap regression component:

| Arm | Box overlap objective |
|---|---|
| Control | native CIoU loss |
| Method | 0.5 x CIoU loss + 0.5 x NWD loss |

NWD is used as an **auxiliary regression term only**. This is not a reproduction of NWD-RKA, because sample assignment remains the native task-aligned IoU procedure. The NWD scale normalizer is computed from training boxes only. Standard validation mAP remains the comparison metric.

This is a cross-domain, literature-motivated hypothesis. Prior tiny-object results do not guarantee improvement on intraoral images. The 477-image validation is reused development data, not an independent clinical test; no source test is attached."""),
    md("## 1. Pin runtime and verify both T4 devices"),
    code("%pip -q install ultralytics==8.4.183"),
    code("""from pathlib import Path
import hashlib, json, math, os, random, re, shutil, subprocess, sys, time
import numpy as np, pandas as pd, torch, yaml
from PIL import Image
from IPython.display import display
from ultralytics import YOLO

INPUT=Path('/kaggle/input'); OUT=Path('/kaggle/working/spacing_nwd'); OUT.mkdir(parents=True,exist_ok=True)
assert torch.cuda.is_available() and torch.cuda.device_count()>=2
GPUS=[torch.cuda.get_device_name(i) for i in range(2)]; assert all('T4' in n for n in GPUS),GPUS
assert __import__('ultralytics').__version__=='8.4.183'
print({'gpus':GPUS,'torch':torch.__version__,'ultralytics':__import__('ultralytics').__version__})"""),
    md("## 2. Verify and lock the spacing manifest"),
    code("""EXPECTED_MANIFEST='__MANIFEST_SHA__'
def sha256_file(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
manifest_paths=[p for p in INPUT.rglob('manifest.csv') if sha256_file(p)==EXPECTED_MANIFEST]
assert len(manifest_paths)==1,manifest_paths
SOURCE=manifest_paths[0].parent; manifest=pd.read_csv(manifest_paths[0],dtype={'sample_id':str})
assert len(manifest)==15511 and manifest.sample_id.is_unique
assert manifest.split.value_counts().to_dict()=={'train':15034,'valid':477}
assert not (SOURCE/'test').exists()
TRAIN_OVERLAP_IDS={'d7f3e2f640c5c219cf0486d4','cdd4842bb15ff4a10286b1d2','2d317bf73290741503a7b773','84558726296547622c33c6cf'}
VALID_OVERLAP_IDS={'ebb582d897abd9e1f55f4618','1a279792c0f591cf6dabe546','f8c55f96a0c5d7e0fe735d32','5b52ca77ecd22069f79c356d'}
assert TRAIN_OVERLAP_IDS.issubset(set(manifest.loc[manifest.split.eq('train'),'sample_id']))
assert VALID_OVERLAP_IDS.issubset(set(manifest.loc[manifest.split.eq('valid'),'sample_id']))
train_rows=manifest[manifest.split.eq('train')&~manifest.sample_id.isin(TRAIN_OVERLAP_IDS)].copy()
valid_rows=manifest[manifest.split.eq('valid')].copy()
sensitivity_rows=valid_rows[~valid_rows.sample_id.isin(VALID_OVERLAP_IDS)].copy()
assert (len(train_rows),len(valid_rows),len(sensitivity_rows))==(15030,477,473)
print({'manifest_sha256':EXPECTED_MANIFEST,'train_images':len(train_rows),'primary_valid':len(valid_rows),'sensitivity_valid':len(sensitivity_rows),'source_test_opened':False})""".replace('__MANIFEST_SHA__', MANIFEST_SHA)),
    md("## 3. Prepare the identical class-filtered spacing data"),
    code("""SPACING=Path('/kaggle/working/spacing_locked'); counts={}
for split,rows in [('train',train_rows),('valid',valid_rows),('valid_sensitivity',sensitivity_rows)]:
    image_dir=SPACING/split/'images'; label_dir=SPACING/split/'labels'
    image_dir.mkdir(parents=True,exist_ok=True); label_dir.mkdir(parents=True,exist_ok=True)
    positives=boxes=0
    for row in rows.itertuples(index=False):
        image=SOURCE/row.image; label=SOURCE/row.label
        assert image.is_file() and label.is_file()
        raw=label.read_bytes(); assert hashlib.sha256(raw).hexdigest()==row.label_sha256
        kept=[]
        for line in raw.decode('utf-8').splitlines():
            fields=line.split(); assert len(fields)==5 and fields[0] in ('0','1')
            if fields[0]=='0': kept.append(line)
        assert len(kept)==int(row.gap_or_spacing_boxes)
        target_image=image_dir/image.name; target_label=label_dir/(image.stem+'.txt')
        if not target_image.exists():target_image.symlink_to(image)
        target_label.write_text(('\\n'.join(kept)+'\\n') if kept else '',encoding='utf-8')
        boxes+=len(kept); positives+=bool(kept)
    counts[split]={'images':len(rows),'positive_images':int(positives),'boxes':int(boxes)}
assert counts['train']['boxes']==8223 and counts['valid']['boxes']==215 and counts['valid_sensitivity']['boxes']==213
DATA_YAML=SPACING/'data.yaml'; DATA_YAML.write_text(yaml.safe_dump({'path':str(SPACING),'train':'train/images','val':'valid/images','names':{0:'gap_or_spacing'}},sort_keys=False))
SENS_YAML=SPACING/'sensitivity.yaml'; SENS_YAML.write_text(yaml.safe_dump({'path':str(SPACING),'train':'train/images','val':'valid_sensitivity/images','names':{0:'gap_or_spacing'}},sort_keys=False))
display(pd.DataFrame(counts).T)"""),
    md("## 4. Reconstruct one common tooth-anatomy initialization"),
    code("""EXPECTED_MASK_CKPT='__MASK_CKPT_SHA__'
mask_matches=[p for p in INPUT.rglob('best.pt') if sha256_file(p)==EXPECTED_MASK_CKPT]
assert len(mask_matches)==1,mask_matches
mask_model=YOLO(str(mask_matches[0])); detector=YOLO('yolo26s.pt')
src=mask_model.model.state_dict(); dst=detector.model.state_dict(); detect_head=len(detector.model.model)-1
def layer_number(key):
    m=re.match(r'model\\.(\\d+)\\.',key); return int(m.group(1)) if m else None
shared={k:v for k,v in src.items() if k in dst and tuple(v.shape)==tuple(dst[k].shape) and layer_number(k) is not None and layer_number(k)<detect_head}
target={k:v for k,v in dst.items() if layer_number(k) is not None and layer_number(k)<detect_head}
transfer_fraction=sum(v.numel() for v in shared.values())/sum(v.numel() for v in target.values())
assert len(shared)==468 and transfer_fraction>=.90
detector.model.load_state_dict(shared,strict=False)
COMMON_INIT=OUT/'common_anatomy_init.pt'; detector.save(COMMON_INIT)
assert COMMON_INIT.is_file()
print({'mask_checkpoint_sha256':EXPECTED_MASK_CKPT,'common_init_sha256':sha256_file(COMMON_INIT),'copied_tensors':len(shared),'representation_parameter_fraction':transfer_fraction,'task_head_copied':False})""".replace('__MASK_CKPT_SHA__', MASK_CKPT_SHA)),
    md("## 5. Compute NWD scale from spacing training boxes only\n\nNWD models each box as a Gaussian and uses `exp(-W2/C)` as a similarity. The box center and width/height are first expressed in input-pixel units. Set `C` to the median geometric-mean target size after scaling the training annotations to 640 px; no validation annotation contributes to this value."),
    code("""train_sizes=[]
for row in train_rows.itertuples(index=False):
    raw=(SOURCE/row.label).read_text(encoding='utf-8')
    with Image.open(SOURCE/row.image) as im: width,height=im.size
    resize_scale=min(640/width,640/height)
    for line in raw.splitlines():
        if not line.strip():continue
        cls,xc,yc,bw,bh=line.split()
        if cls=='0': train_sizes.append((float(bw)*width*resize_scale,float(bh)*height*resize_scale))
sizes=np.asarray(train_sizes); C_NWD=float(np.median(np.sqrt(sizes[:,0]*sizes[:,1])))
assert len(sizes)==8223 and 5.0<=C_NWD<=80.0
NWD_LAMBDA=.5
print({'train_target_count':len(sizes),'median_width_640':float(np.median(sizes[:,0])),
       'median_height_640':float(np.median(sizes[:,1])),'NWD_C_pixels':C_NWD,
       'NWD_mix_weight':NWD_LAMBDA,'validation_used_for_C':False})"""),
    md("## 6. Write isolated matched training workers\n\nThe method worker patches only the box-overlap regression term inside Ultralytics 8.4.183. It preserves native task-aligned assignment, classification BCE, and YOLO26's L1 distance term. The blend is computed with the same foreground target-score weights and normalization as native CIoU. The NWD distance is converted back to input pixels using each positive anchor's stride."),
    code("""worker_source = r'''import argparse,hashlib,json,time
from pathlib import Path
import pandas as pd, torch
from ultralytics import YOLO
from ultralytics.utils.loss import BboxLoss

def patch_nwd(C, mix):
    original=BboxLoss.forward
    def forward(self,pred_dist,pred_bboxes,anchor_points,target_bboxes,target_scores,target_scores_sum,fg_mask,imgsz,stride):
        ciou_loss,l1_loss=original(self,pred_dist,pred_bboxes,anchor_points,target_bboxes,target_scores,target_scores_sum,fg_mask,imgsz,stride)
        selected=fg_mask.nonzero(as_tuple=True)
        if len(selected[0])==0:return ciou_loss,l1_loss
        weight=target_scores[selected].sum(-1,keepdim=True)
        scale=stride[selected[1]]
        pred=pred_bboxes[selected]*scale
        target=target_bboxes[selected]*scale
        pxy=(pred[:,:2]+pred[:,2:])*.5; txy=(target[:,:2]+target[:,2:])*.5
        pwh=(pred[:,2:]-pred[:,:2]).clamp(min=0); twh=(target[:,2:]-target[:,:2]).clamp(min=0)
        w2=((pxy-txy)**2).sum(-1,keepdim=True)+.25*((pwh-twh)**2).sum(-1,keepdim=True)
        distance=torch.sqrt(w2+1e-9)
        nwd_loss=((1-torch.exp(-distance/C))*weight).sum()/target_scores_sum
        return (1-mix)*ciou_loss+mix*nwd_loss,l1_loss
    BboxLoss.forward=forward

def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
p=argparse.ArgumentParser();p.add_argument('--arm',required=True);p.add_argument('--device',type=int,required=True);p.add_argument('--data',required=True);p.add_argument('--init',required=True);p.add_argument('--out',required=True);p.add_argument('--C',type=float,required=True);p.add_argument('--mix',type=float,required=True);a=p.parse_args()
if a.arm=='ciou_nwd':patch_nwd(a.C,a.mix)
model=YOLO(a.init);root=Path(a.out);root.mkdir(parents=True,exist_ok=True);start=time.monotonic()
def guard(trainer):
 if time.monotonic()-start>5*3600:trainer.stop=True;print('Five-hour epoch-boundary guard reached',flush=True)
model.add_callback('on_train_epoch_end',guard)
model.train(data=a.data,epochs=60,patience=10,imgsz=640,batch=16,device=a.device,workers=2,seed=42,deterministic=True,optimizer='AdamW',lr0=.001,weight_decay=.0005,mosaic=.5,close_mosaic=10,project=str(root),name=a.arm,save=True,save_period=5,plots=True,verbose=True)
run=root/a.arm;best=run/'weights'/'best.pt';assert best.is_file(),best
history=pd.read_csv(run/'results.csv');history.columns=history.columns.str.strip()
val=YOLO(str(best)).val(data=a.data,imgsz=640,batch=16,device=a.device,workers=2,plots=True)
result={'arm':a.arm,'device':torch.cuda.get_device_name(a.device),'epochs_completed':len(history),'best_sha256':sha(best),'common_init_sha256':sha(a.init),'validation_reused':True,'source_test_used':False,'metrics':val.results_dict}
(run/'result.json').write_text(json.dumps(result,indent=2,default=str));print(json.dumps(result,indent=2,default=str),flush=True)
'''
worker_path=OUT/'worker.py';worker_path.write_text(worker_source,encoding='utf-8')
compile(worker_source,'spacing_nwd_worker','exec')
print({'worker_source_chars':len(worker_source),'method':'CIoU-NWD regression mixture','assignment':'native task-aligned IoU unchanged','L1_term':'unchanged'})"""),
    md("## 7. Launch both arms on separate T4 devices"),
    code("""processes={}; logs={}
for gpu,arm in enumerate(['ciou_control','ciou_nwd']):
    log_path=OUT/f'{arm}.log'; handle=log_path.open('w',encoding='utf-8');logs[arm]=handle
    cmd=[sys.executable,str(worker_path),'--arm',arm,'--device',str(gpu),'--data',str(DATA_YAML),
         '--init',str(COMMON_INIT),'--out',str(OUT/arm),'--C',str(C_NWD),'--mix',str(NWD_LAMBDA)]
    processes[arm]=subprocess.Popen(cmd,stdout=handle,stderr=subprocess.STDOUT)
    print({'arm':arm,'gpu':gpu,'pid':processes[arm].pid,'log':str(log_path)},flush=True)
deadline=time.monotonic()+6.25*3600
while any(p.poll() is None for p in processes.values()):
    states={k:p.poll() for k,p in processes.items()}
    print({'worker_exit_codes':states,'elapsed_hours':round((6.25*3600-(deadline-time.monotonic()))/3600,2)},flush=True)
    if time.monotonic()>deadline:
        for p in processes.values():
            if p.poll() is None:p.terminate()
        raise TimeoutError('Safety guard reached. Preserve checkpoints and logs for continuation.')
    time.sleep(300)
for h in logs.values():h.close()
assert all(p.returncode==0 for p in processes.values()),{k:p.returncode for k,p in processes.items()}"""),
    md("## 8. Evaluate the frozen primary and sensitivity cohorts"),
    code("""arms={}
for gpu,arm in enumerate(['ciou_control','ciou_nwd']):
    run=OUT/arm/arm;best=run/'weights'/'best.pt';assert best.is_file()
    history=pd.read_csv(run/'results.csv');history.columns=history.columns.str.strip()
    primary=YOLO(str(best)).val(data=str(DATA_YAML),imgsz=640,batch=16,device=gpu,workers=2,plots=True)
    sensitivity=YOLO(str(best)).val(data=str(SENS_YAML),imgsz=640,batch=16,device=gpu,workers=2,plots=False)
    arms[arm]={'epochs':len(history),'checkpoint_sha256':sha256_file(best),'primary_477':primary.results_dict,'sensitivity_473':sensitivity.results_dict}
    shutil.copy2(best,OUT/f'{arm}_best.pt');shutil.copy2(run/'results.csv',OUT/f'{arm}_results.csv')
summary={'experiment':'matched_common_anatomy_init_ciou_vs_ciou_nwd','spacing_manifest_sha256':EXPECTED_MANIFEST,
 'mask_pretrain_checkpoint_sha256':EXPECTED_MASK_CKPT,'common_initialization_sha256':sha256_file(COMMON_INIT),
 'train_box_count':8223,'NWD_C_input_pixels':C_NWD,'NWD_mix_weight':NWD_LAMBDA,
 'primary_validation_images':477,'sensitivity_validation_images':473,'source_test_opened':False,
 'validation_reused':True,'patient_independence_verified':False,'arms':arms}
(OUT/'comparison.json').write_text(json.dumps(summary,indent=2,default=str),encoding='utf-8')
display(pd.DataFrame({k:{'AP50':v['primary_477'].get('metrics/mAP50(B)'),'AP50-95':v['primary_477'].get('metrics/mAP50-95(B)'),'precision':v['primary_477'].get('metrics/precision(B)'),'recall':v['primary_477'].get('metrics/recall(B)'),'epochs':v['epochs']} for k,v in arms.items()}).T)
print(json.dumps(summary,indent=2,default=str))"""),
    md("""## Interpretation and promotion

Compare the NWD arm with its matched CIoU control, not only with historical runs. Report AP50, AP50-95, precision, recall, the 473-image sensitivity view, checkpoint hashes and complete logs. Promote only if both AP50 and AP50-95 improve materially, with stable direction on sensitivity and no material recall collapse. Otherwise keep the simpler loss and record a negative result.

The result remains a reused-validation development result. No source test, patient-independent test, or clinical validation is claimed."""),
]

nb = nbformat.v4.new_notebook(cells=cells)
nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
               "language_info": {"name": "python", "version": "3.11"}}
nbformat.validate(nb)
for i, cell in enumerate(cells):
    if cell.cell_type == "code" and not cell.source.startswith("%"):
        compile(cell.source, f"cell_{i}", "exec")
    if cell.cell_type == "code" and "worker_source =" in cell.source:
        import ast
        tree = ast.parse(cell.source)
        value = next(ast.literal_eval(n.value) for n in ast.walk(tree)
                     if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "worker_source" for t in n.targets))
        compile(value, "embedded_worker", "exec")

OUT.parent.mkdir(parents=True, exist_ok=True)
STAGE.mkdir(parents=True, exist_ok=True)
nbformat.write(nb, OUT)
nbformat.write(nb, STAGE / OUT.name)
metadata = {
    "id": "hngphc73/ds-spacing-ciou-nwd-ablation",
    "title": "DS Spacing CIoU NWD Ablation",
    "code_file": OUT.name,
    "language": "python",
    "kernel_type": "notebook",
    "is_private": False,
    "enable_gpu": True,
    "enable_internet": True,
    "machine_shape": "NvidiaTeslaT4",
    "dataset_sources": ["trihuynhviprovcl/dentalselfie-visible-alignment-v2/1"],
    "competition_sources": [],
    "kernel_sources": ["hngphc73/ds-spacing-iop-anatomy-transfer/2"],
}
(STAGE / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
print(f"Created {OUT} with {len(cells)} cells; notebook and embedded training code parsed; staged at {STAGE}")
