"""Build a paired, prediction-level Kaggle audit for the collected spacing models."""
from __future__ import annotations

import json
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "notebooks/alignment/16_63_spacing_prediction_error_audit.ipynb"
STAGE = ROOT / ".venv/work/kaggle/spacing_prediction_audit"
MANIFEST_SHA = "38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b"
WEIGHTS = {
    "control": "dc10e3081b5f84c57cc156b1a38407ccbea9afb5c7dcaf30317ca5cc590e8d52",
    "anatomy_transfer": "c420f576ca30321ba3fde12a702a9aac3d296bd3d98fc34f5b32ab0933b754c9",
}

md = nbformat.v4.new_markdown_cell
code = nbformat.v4.new_code_cell
cells = [
    md("""# 16.63 - Spacing Prediction Error Audit

## Purpose

Compare the already-trained YOLO26s control and tooth-anatomy-transfer checkpoints at the prediction level. This is inference and diagnosis only; it does not retrain, tune thresholds, or change the locked validation set.

The audit measures standard COCO AP50, AP75 and AP50:95, plus fixed-rule per-image false positives, target misses, best-IoU matches, center error and box-size error. A seeded set of overlays helps identify whether the next large method change should target recall or localization.

| Arm | Checkpoint |
|---|---|
| Control | COCO-pretrained YOLO26s, spacing fine-tuned |
| Anatomy transfer | YOLO26s after IOP FDI 11/21 mask representation transfer, spacing fine-tuned |

This validation has been reused during development. Results are diagnostic, not an independent test or clinical performance estimate. No IOP source test is attached or evaluated."""),
    md("## 1. Install the pinned evaluator"),
    code("%pip -q install ultralytics==8.4.183 pycocotools scipy"),
    md("## 2. Locate and verify frozen inputs"),
    code(f"""from pathlib import Path
import hashlib, json, os, subprocess, sys, textwrap, time
import numpy as np, pandas as pd, torch
from PIL import Image
from IPython.display import display

INPUT = Path('/kaggle/input')
EXPECTED_MANIFEST = '{MANIFEST_SHA}'
EXPECTED_WEIGHTS = {WEIGHTS!r}
assert torch.cuda.is_available() and torch.cuda.device_count() >= 2
assert all('T4' in torch.cuda.get_device_name(i) for i in range(2))
print({{'gpu0': torch.cuda.get_device_name(0), 'gpu1': torch.cuda.get_device_name(1),
       'torch': torch.__version__, 'python': sys.version.split()[0]}})

manifest_matches = [p for p in INPUT.rglob('manifest.csv')
                    if hashlib.sha256(p.read_bytes()).hexdigest() == EXPECTED_MANIFEST]
assert len(manifest_matches) == 1, manifest_matches
DATA_ROOT = manifest_matches[0].parent
manifest = pd.read_csv(manifest_matches[0])
assert manifest.split.value_counts().to_dict() == {{'train': 15034, 'valid': 477}}
assert not (DATA_ROOT / 'test').exists()
weight_paths = {{arm: next((p for p in INPUT.rglob('best.pt')
                           if hashlib.sha256(p.read_bytes()).hexdigest() == sha), None)
                for arm, sha in EXPECTED_WEIGHTS.items()}}
assert all(weight_paths.values()), weight_paths
print({{'data_root': str(DATA_ROOT), 'manifest_sha256': EXPECTED_MANIFEST,
       'checkpoints': {{k: str(v) for k, v in weight_paths.items()}},
       'source_test_opened': False}})"""),
    md("## 3. Validate the 477-image evaluation pairs"),
    code("""IMAGE_DIR, LABEL_DIR = DATA_ROOT / 'valid/images', DATA_ROOT / 'valid/labels'
images = sorted(p for p in IMAGE_DIR.iterdir() if p.is_file())
assert len(images) == 477
records = []
for image_id, image_path in enumerate(images, 1):
    label_path = LABEL_DIR / f'{image_path.stem}.txt'
    assert label_path.is_file()
    with Image.open(image_path) as im:
        width, height = im.size
    targets = []
    for line in label_path.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        parts = line.split()
        assert len(parts) == 5 and int(parts[0]) in (0, 1)
        if int(parts[0]) != 0:
            continue
        xc, yc, bw, bh = map(float, parts[1:])
        assert np.isfinite([xc, yc, bw, bh]).all() and min(xc, yc, bw, bh) >= 0
        assert max(xc, yc, bw, bh) <= 1 and bw > 0 and bh > 0
        targets.append([xc, yc, bw, bh])
    records.append({'image_id': image_id, 'path': str(image_path), 'width': width,
                    'height': height, 'targets': targets})
assert sum(len(r['targets']) for r in records) == 215
assert sum(bool(r['targets']) for r in records) == 150
print({'images': len(records), 'positive_images': 150, 'boxes': 215,
       'fixed_validation_manifest': EXPECTED_MANIFEST})"""),
    md("## 4. Define the same inference and diagnostics for each arm\n\nEach arm runs on its own T4. The confidence floor is fixed at 0.001 for AP calculation. For the diagnostic counts, a fixed 0.25 confidence threshold is used and predictions are greedily matched one-to-one by descending IoU. This threshold does not alter AP or choose the winning checkpoint."),
    code("""worker_source = r'''import argparse, json, time
from pathlib import Path
import numpy as np, torch
from PIL import Image
from ultralytics import YOLO
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval
from scipy.optimize import linear_sum_assignment

def box_iou(a, b):
    if not len(a) or not len(b): return np.zeros((len(a), len(b)))
    lt = np.maximum(a[:, None, :2], b[None, :, :2]); rb = np.minimum(a[:, None, 2:], b[None, :, 2:])
    wh = np.maximum(rb-lt, 0); inter = wh[..., 0]*wh[..., 1]
    area_a = np.maximum(a[:,2]-a[:,0],0)*np.maximum(a[:,3]-a[:,1],0)
    area_b = np.maximum(b[:,2]-b[:,0],0)*np.maximum(b[:,3]-b[:,1],0)
    return inter / np.maximum(area_a[:,None]+area_b[None,:]-inter, 1e-9)

ap = argparse.ArgumentParser(); ap.add_argument('--arm',required=True); ap.add_argument('--gpu',type=int,required=True)
ap.add_argument('--checkpoint',required=True); ap.add_argument('--records',required=True); ap.add_argument('--out',required=True)
a=ap.parse_args(); torch.cuda.set_device(a.gpu); model=YOLO(a.checkpoint); records=json.loads(Path(a.records).read_text())
gt_images=[]; gt_anns=[]; pred_rows=[]; detail=[]; seconds=0.; ann_id=0
for r in records:
    gt_boxes=[]
    for xc,yc,bw,bh in r['targets']:
        gt_boxes.append([(xc-bw/2)*r['width'],(yc-bh/2)*r['height'],(xc+bw/2)*r['width'],(yc+bh/2)*r['height']])
    gt_images.append({'id':r['image_id'],'file_name':Path(r['path']).name,'width':r['width'],'height':r['height']})
    for x1,y1,x2,y2 in gt_boxes:
        ann_id+=1; gt_anns.append({'id':ann_id,'image_id':r['image_id'],'category_id':1,
          'bbox':[float(x1),float(y1),float(x2-x1),float(y2-y1)],'area':float((x2-x1)*(y2-y1)),'iscrowd':0})
    t=time.perf_counter(); out=model.predict(r['path'],imgsz=640,conf=0.001,iou=0.70,max_det=300,device=a.gpu,verbose=False)[0]; seconds+=time.perf_counter()-t
    pb=out.boxes.xyxy.cpu().numpy() if out.boxes is not None else np.zeros((0,4)); ps=out.boxes.conf.cpu().numpy() if out.boxes is not None else np.zeros(0)
    for box,score in zip(pb,ps):
        x1,y1,x2,y2=map(float,box); pred_rows.append({'image_id':r['image_id'],'category_id':1,'bbox':[x1,y1,max(0,x2-x1),max(0,y2-y1)],'score':float(score)})
    ious=box_iou(np.asarray(gt_boxes).reshape(-1,4),pb)
    best=ious.max(axis=1) if len(gt_boxes) and len(pb) else np.zeros(len(gt_boxes))
    keep=np.where(ps>=0.25)[0]; th_iou=ious[:,keep] if len(gt_boxes) and len(keep) else np.zeros((len(gt_boxes),len(keep)))
    if th_iou.size:
        gi,pi=linear_sum_assignment(1-th_iou); pairs=[(int(g),int(keep[p]),float(th_iou[g,p])) for g,p in zip(gi,pi) if th_iou[g,p]>=0.5]
    else: pairs=[]
    matched_g={p[0] for p in pairs}; matched_p={p[1] for p in pairs}
    match_errors=[]
    for g,p,iou in pairs:
        gb=np.asarray(gt_boxes[g]); pred=pb[p]; gc=(gb[:2]+gb[2:])/2; pc=(pred[:2]+pred[2:])/2
        gw,gh=gb[2:]-gb[:2]; pw,ph=pred[2:]-pred[:2]
        match_errors.append({'iou':iou,'center_error_px':float(np.linalg.norm(gc-pc)),
          'width_abs_error_px':float(abs(gw-pw)),'height_abs_error_px':float(abs(gh-ph))})
    detail.append({'image_id':r['image_id'],'image':Path(r['path']).name,'gt_count':len(gt_boxes),
      'prediction_count_conf025':int(len(keep)),'unmatched_gt_conf025_iou05':len(gt_boxes)-len(matched_g),
      'unmatched_prediction_conf025_iou05':len(keep)-len(matched_p),
      'target_best_iou':best.tolist(),'match_errors':match_errors,
      'target_boxes_xyxy':np.asarray(gt_boxes).reshape(-1,4).tolist(),
      'pred_boxes_xyxy':pb.tolist(),'pred_scores':ps.tolist()})
gt=COCO();gt.dataset={'info':{},'images':gt_images,'annotations':gt_anns,'categories':[{'id':1,'name':'gap_or_spacing'}]};gt.createIndex()
dt=gt.loadRes(pred_rows) if pred_rows else gt.loadRes([]); ev=COCOeval(gt,dt,'bbox');ev.params.imgIds=[x['id'] for x in gt_images]
ev.params.iouThrs=np.asarray([.5,.55,.6,.65,.7,.75,.8,.85,.9,.95]);ev.params.maxDets=[1,10,100]
ev.evaluate();ev.accumulate();ev.summarize()
summary={'arm':a.arm,'gpu':torch.cuda.get_device_name(a.gpu),'images':len(gt_images),'gt_boxes':len(gt_anns),
 'predictions':len(pred_rows),'ap50':float(ev.stats[1]),'ap75':float(ev.stats[2]),'ap50_95':float(ev.stats[0]),
 'seconds':seconds,'seconds_per_image':seconds/len(gt_images),'fixed_diagnostic_confidence':.25,'fixed_diagnostic_iou':.5,
 'targets_unmatched_at_fixed_threshold':sum(x['unmatched_gt_conf025_iou05'] for x in detail),
 'predictions_unmatched_at_fixed_threshold':sum(x['unmatched_prediction_conf025_iou05'] for x in detail)}
Path(a.out).write_text(json.dumps({'summary':summary,'predictions':pred_rows,'per_image':detail},indent=2));print(json.dumps(summary,indent=2),flush=True)
'''
work = Path('/kaggle/working/spacing_error_audit'); work.mkdir(exist_ok=True)
records_path = work / 'records.json'; records_path.write_text(json.dumps(records), encoding='utf-8')
worker_path = work / 'worker.py'; worker_path.write_text(worker_source, encoding='utf-8')
print({'audit_workers': 2, 'gpu_assignment': {'control': 0, 'anatomy_transfer': 1},
       'same_images_labels_confidence_and_evaluator': True, 'fixed_diagnostic_thresholds': {'confidence': 0.25, 'IoU': 0.5}})"""),
    md("## 5. Run both checkpoint audits in parallel on T4 x2"),
    code("""jobs = {}
for gpu, arm in enumerate(['control', 'anatomy_transfer']):
    out_path = f'/kaggle/working/spacing_error_audit/{arm}.json'
    log_path = f'/kaggle/working/spacing_error_audit/{arm}.log'
    command = [sys.executable, '/kaggle/working/spacing_error_audit/worker.py',
               '--arm', arm, '--gpu', str(gpu), '--checkpoint', str(weight_paths[arm]),
               '--records', '/kaggle/working/spacing_error_audit/records.json', '--out', out_path]
    log = open(log_path, 'w', encoding='utf-8')
    process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
    jobs[arm] = {'process': process, 'log': log, 'out': out_path, 'log_path': log_path}
print({arm: {'pid': job['process'].pid, 'gpu': i, 'log': job['log_path']}
       for i, (arm, job) in enumerate(jobs.items())})"""),
    code("""for arm, job in jobs.items():
    code = job['process'].wait()
    job['log'].close()
    print({'arm': arm, 'exit_code': code, 'log_tail': Path(job['log_path']).read_text(encoding='utf-8')[-2500:]})
    assert code == 0 and Path(job['out']).is_file()"""),
    md("## 6. Summarize paired failure modes"),
    code("""arm_outputs = {arm: json.loads(Path(job['out']).read_text(encoding='utf-8'))
               for arm, job in jobs.items()}
summary = {'experiment': 'spacing_prediction_error_audit', 'manifest_sha256': EXPECTED_MANIFEST,
           'checkpoint_sha256': EXPECTED_WEIGHTS, 'validation_images': 477,
           'validation_boxes': 215, 'validation_reused_for_development': True,
           'source_test_opened': False, 'patient_independence_verified': False,
           'arms': {arm: obj['summary'] for arm, obj in arm_outputs.items()}}
out = Path('/kaggle/working/spacing_error_audit')
(out / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
for arm, obj in arm_outputs.items():
    pd.DataFrame(obj['per_image']).drop(columns=['target_boxes_xyxy','pred_boxes_xyxy','pred_scores','target_best_iou','match_errors']).to_csv(out / f'{arm}_per_image.csv', index=False)
print(json.dumps(summary, indent=2))
display(pd.DataFrame([{'arm':k, **v['summary']} for k,v in arm_outputs.items()]).set_index('arm'))"""),
    md("## 7. Render a fixed-seed diagnostic gallery"),
    code("""import random
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

random.seed(51324)
gallery_dir = Path('/kaggle/working/spacing_error_audit/gallery'); gallery_dir.mkdir(exist_ok=True)
# Select by fixed error rules after scoring: hardest misses and representative matched targets.
for arm, obj in arm_outputs.items():
    rows = obj['per_image']
    missed = [r for r in rows if r['unmatched_gt_conf025_iou05'] > 0]
    sampled = sorted(missed, key=lambda r: (-r['unmatched_gt_conf025_iou05'], r['image']))[:8]
    if len(sampled) < 8:
        sampled += random.sample([r for r in rows if r not in sampled], min(8-len(sampled), 8-len(sampled)))
    fig, axes = plt.subplots(2, 4, figsize=(16, 8))
    for ax, row in zip(axes.flat, sampled):
        image_path = IMAGE_DIR / row['image']
        im = np.asarray(Image.open(image_path).convert('RGB')); ax.imshow(im)
        for x1,y1,x2,y2 in row['target_boxes_xyxy']:
            ax.add_patch(Rectangle((x1,y1),x2-x1,y2-y1,fill=False,edgecolor='lime',linewidth=1.4))
        for (x1,y1,x2,y2),score in zip(row['pred_boxes_xyxy'],row['pred_scores']):
            if score >= .25: ax.add_patch(Rectangle((x1,y1),x2-x1,y2-y1,fill=False,edgecolor='red',linewidth=1.2))
        ax.set_title(f"{row['image']}\\nmiss={row['unmatched_gt_conf025_iou05']} FP={row['unmatched_prediction_conf025_iou05']}",fontsize=8)
        ax.axis('off')
    fig.suptitle(f'{arm}: green=target, red=prediction (conf >= 0.25)'); fig.tight_layout()
    fig.savefig(gallery_dir / f'{arm}_diagnostic.png', dpi=160); plt.show()
print('Gallery:', gallery_dir)"""),
    md("""## Interpretation rules

- AP50/AP75/AP50:95 use all 477 images, confidence 0.001, and identical COCO IoU thresholds.
- Fixed-threshold misses and extra predictions are diagnostics at confidence 0.25 and IoU 0.50; they are not AP.
- Best-IoU and box errors are localization diagnostics, not a model selection criterion by themselves.
- Overlays are intentionally error-focused and must not be presented as a representative random sample.
- No validation image or annotation is modified. The source test remains unopened.
- No patient-level or clinical performance claim is supported by this reused validation."""),
]

nb = nbformat.v4.new_notebook(cells=cells)
nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
               "language_info": {"name": "python", "version": "3.11"}}
nbformat.validate(nb)
for i, cell in enumerate(cells):
    if cell.cell_type == "code" and not cell.source.startswith("%"):
        compile(cell.source, f"cell_{i}", "exec")
OUT.parent.mkdir(parents=True, exist_ok=True)
STAGE.mkdir(parents=True, exist_ok=True)
nbformat.write(nb, OUT)
nbformat.write(nb, STAGE / OUT.name)
metadata = {
    "id": "hngphc73/ds-spacing-prediction-error-audit",
    "title": "DS Spacing Prediction Error Audit",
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
print(f"Created {OUT} with {len(cells)} cells; all Python cells parsed; staged at {STAGE}")
