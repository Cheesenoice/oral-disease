"""Create the 16.74 controlled auxiliary-class spacing ablation notebook."""

from __future__ import annotations

import json
from pathlib import Path
import textwrap

ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK = ROOT / "notebooks/alignment/16_74_spacing_auxiliary_detection.ipynb"
STAGE = ROOT / ".venv/work/kaggle/spacing_auxiliary_detection"


def md(source: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": textwrap.dedent(source).strip().splitlines(keepends=True)}


def code(source: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": textwrap.dedent(source).strip().splitlines(keepends=True),
    }


def ascii_notebook_cells(items: list[dict]) -> list[dict]:
    """Avoid Kaggle CLI's Windows default-code-page notebook decode failure."""
    for item in items:
        item["source"] = [line.replace("“", '"').replace("”", '"').encode("ascii", "ignore").decode("ascii") for line in item["source"]]
    return items


cells = ascii_notebook_cells([
    md("""
    # 16.74 - Auxiliary malposition supervision for spacing detection

    ## Research question

    Does training a shared YOLO26s detector to recognize both `gap_or_spacing` and the already-annotated `malposition_present` class improve spacing detection?

    This is a controlled, train-only use of existing labels. It follows the auxiliary-detection idea of recycling available bounding-box supervision (Lee et al., CVPR 2019), adapted to these two project labels; it is not a reproduction of that paper. The reported endpoint is **spacing-only AP**, evaluated on the same locked project validation images. No validation image, label, threshold, or membership is modified.

    ```mermaid
    flowchart LR
      A[Locked train images and two verified labels] --> B[Control: spacing-only detector]
      A --> C[Candidate: shared two-class detector]
      B --> D[Same locked 477-image spacing evaluation]
      C --> D
      D --> E[Compare spacing AP, precision, recall]
    ```

    **Hypothesis:** the second class provides a useful related localization signal while preserving the spacing-negative examples that the 16.73 filter removed. A gain is not assumed. Do not interpret validation results as independent clinical accuracy.
    """),
    md("""
    ## 1. Install pinned dependencies

    Use the same Ultralytics build as the matched 16.73 control. Kaggle must provide two Tesla T4 GPUs so each arm gets one GPU.
    """),
    code("""
    %pip -q install ultralytics==8.4.183 imagehash==4.3.2
    """),
    md("""
    ## 2. Initialize paths, reproducibility helpers, and hardware checks

    Fail before training if the runtime, model library, or accelerator differs from the pinned recipe. Artifacts are written to Kaggle's output directory.
    """),
    code("""
    from pathlib import Path
    import hashlib, json, math, os, random, re, shutil, subprocess, sys, time
    import numpy as np, pandas as pd, torch, yaml
    import matplotlib.pyplot as plt
    from PIL import Image, ImageDraw
    from IPython.display import display
    from ultralytics import YOLO

    INPUT=Path('/kaggle/input')
    OUT=Path('/kaggle/working/spacing_auxiliary_detection')
    TMP=Path('/tmp/spacing_auxiliary_detection')
    OUT.mkdir(parents=True,exist_ok=True); TMP.mkdir(parents=True,exist_ok=True)
    assert torch.cuda.is_available() and torch.cuda.device_count()>=2
    GPUS=[torch.cuda.get_device_name(i) for i in range(2)]
    assert all('T4' in n for n in GPUS),GPUS
    assert __import__('ultralytics').__version__=='8.4.183'
    RUN_MODE='smoke'  # Change to 'full' only after the paired smoke passes and quota is sufficient.
    assert RUN_MODE in {'smoke','full'}
    print({'mode':RUN_MODE,'gpus':GPUS,'torch':torch.__version__,'ultralytics':__import__('ultralytics').__version__})
    """),
    md("""
    ## 3. Verify the immutable manifest and fixed cohorts

    The four known train-overlap rows are excluded exactly as in 16.73. The primary 477-image view and predeclared 473-image sensitivity view remain unchanged. Source test files are explicitly absent from the selected manifest.
    """),
    code("""
    EXPECTED_MANIFEST='38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b'
    def sha256_file(path):
        h=hashlib.sha256()
        with open(path,'rb') as f:
            for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
        return h.hexdigest()
    manifest_paths=[p for p in INPUT.rglob('manifest.csv') if sha256_file(p)==EXPECTED_MANIFEST]
    assert len(manifest_paths)==1,manifest_paths
    SOURCE=manifest_paths[0].parent
    manifest=pd.read_csv(manifest_paths[0],dtype={'sample_id':str})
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
    assert int(train_rows.gap_or_spacing_boxes.sum())==8223
    assert int(train_rows.malposition_boxes.sum())==4159
    print({'manifest_sha256':EXPECTED_MANIFEST,'train_images':len(train_rows),'spacing_train_boxes':int(train_rows.gap_or_spacing_boxes.sum()),
           'auxiliary_train_boxes':int(train_rows.malposition_boxes.sum()),'primary_images':len(valid_rows),
           'sensitivity_images':len(sensitivity_rows),'source_test_opened':False})
    """),
    md("""
    ## 4. Build paired one-class and two-class data views

    Both arms use every eligible project training image. The control keeps spacing labels only; the candidate keeps spacing and malposition labels with class IDs 0 and 1. For model selection, both validation YAMLs contain only the locked spacing labels, with the candidate retaining a two-class name map. This makes the training-time fitness track the primary spacing task. A separate auxiliary validation is descriptive only.
    """),
    code("""
    BASE=TMP/'project_control'; AUX=TMP/'auxiliary_two_class'; counts={}
    def write_split(root,split,rows,include_aux):
        image_dir=root/split/'images'; label_dir=root/split/'labels'
        image_dir.mkdir(parents=True,exist_ok=True); label_dir.mkdir(parents=True,exist_ok=True)
        spacing=auxiliary=spacing_positive=aux_positive=0
        for row in rows.itertuples(index=False):
            image=SOURCE/row.image; label=SOURCE/row.label
            assert image.is_file() and label.is_file()
            raw=label.read_bytes()
            assert hashlib.sha256(raw).hexdigest()==row.label_sha256
            keep=[]; seen={0:0,1:0}
            for line in raw.decode('utf-8').splitlines():
                fields=line.split(); assert len(fields)==5 and fields[0] in ('0','1')
                cls=int(fields[0]); seen[cls]+=1
                if cls==0 or (include_aux and cls==1): keep.append(line)
            assert seen[0]==int(row.gap_or_spacing_boxes)
            assert seen[1]==int(row.malposition_boxes)
            name=row.sample_id+image.suffix.lower()
            target=image_dir/name
            if not target.exists():target.symlink_to(image)
            (label_dir/(row.sample_id+'.txt')).write_text(('\\n'.join(keep)+'\\n') if keep else '',encoding='utf-8')
            spacing+=seen[0]; auxiliary+=seen[1] if include_aux else 0
            spacing_positive+=seen[0]>0; aux_positive+=seen[1]>0 if include_aux else 0
        return {'images':len(rows),'spacing_boxes':spacing,'spacing_positive_images':int(spacing_positive),
                'malposition_boxes':auxiliary,'malposition_positive_images':int(aux_positive)}

    for root,include_aux in [(BASE,False),(AUX,True)]:
        counts[root.name]={}
        counts[root.name]['train']=write_split(root,'train',train_rows,include_aux)
        counts[root.name]['valid']=write_split(root,'valid',valid_rows,False)
        counts[root.name]['valid_sensitivity']=write_split(root,'valid_sensitivity',sensitivity_rows,False)
        names=['gap_or_spacing','malposition_present'] if include_aux else ['gap_or_spacing']
        nc=len(names)
        yaml.safe_dump({'path':str(root),'train':'train/images','val':'valid/images','nc':nc,'names':names},open(root/'data.yaml','w'))
        yaml.safe_dump({'path':str(root),'train':'train/images','val':'valid_sensitivity/images','nc':nc,'names':names},open(root/'sensitivity.yaml','w'))
        if include_aux:
            counts[root.name]['valid_aux']=write_split(root,'valid_aux',valid_rows,True)
            yaml.safe_dump({'path':str(root),'train':'train/images','val':'valid_aux/images','nc':nc,'names':names},open(root/'auxiliary_validation.yaml','w'))
    assert counts['project_control']['train']['spacing_boxes']==counts['auxiliary_two_class']['train']['spacing_boxes']==8223
    assert counts['auxiliary_two_class']['train']['malposition_boxes']==4159
    assert counts['project_control']['valid']['spacing_boxes']==counts['auxiliary_two_class']['valid']['spacing_boxes']==215
    assert counts['auxiliary_two_class']['valid_aux']['malposition_boxes']==149
    display(pd.DataFrame({arm:values['train'] for arm,values in counts.items()}).T)
    """),
    md("""
    ## 5. Inspect the generated training labels

    Render a small deterministic train-only sample with spacing boxes in red and auxiliary malposition boxes in blue. The overlay is a file/geometry check, not a clinical relabeling step.
    """),
    code("""
    sample_rows=train_rows[train_rows.gap_or_spacing_boxes.gt(0)].sample(n=4,random_state=20261124)
    fig,axes=plt.subplots(2,2,figsize=(12,9))
    for ax,row in zip(axes.flat,sample_rows.itertuples(index=False)):
        image_path=AUX/'train'/'images'/(row.sample_id+Path(row.image).suffix.lower())
        image=Image.open(image_path).convert('RGB'); draw=ImageDraw.Draw(image); w,h=image.size
        for line in (AUX/'train'/'labels'/(row.sample_id+'.txt')).read_text().splitlines():
            cls,xc,yc,bw,bh=map(float,line.split()); x1=(xc-bw/2)*w; y1=(yc-bh/2)*h; x2=(xc+bw/2)*w; y2=(yc+bh/2)*h
            draw.rectangle((x1,y1,x2,y2),outline='red' if int(cls)==0 else 'deepskyblue',width=3)
        ax.imshow(image); ax.set_title(f"Train sample {row.sample_id[:10]} | red=spacing, blue=auxiliary"); ax.axis('off')
    plt.tight_layout(); plt.show()
    """),
    md("""
    ## 6. Create the common tooth-anatomy initialization

    Copy only shape-compatible backbone/neck tensors from the verified tooth-mask checkpoint into YOLO26s. The detector heads are not transferred. Both arms then start from the same initialization; the auxiliary candidate receives a two-class head from the training YAML.
    """),
    code("""
    EXPECTED_MASK_CKPT='e70739ddc2d48163d2aab75bc4116294189253c325e77f960dbe02aad4dd5337'
    mask_matches=[p for p in INPUT.rglob('best.pt') if sha256_file(p)==EXPECTED_MASK_CKPT]
    assert len(mask_matches)==1,mask_matches
    mask_model=YOLO(str(mask_matches[0])); detector=YOLO('yolo26s.pt')
    src=mask_model.model.state_dict(); dst=detector.model.state_dict(); detect_head=len(detector.model.model)-1
    def layer_number(key):
        m=re.match(r'model\\.(\\d+)\\.',key); return int(m.group(1)) if m else None
    shared={k:v for k,v in src.items() if k in dst and tuple(v.shape)==tuple(dst[k].shape) and layer_number(k) is not None and layer_number(k)<detect_head}
    target={k:v for k,v in dst.items() if layer_number(k) is not None and layer_number(k)<detect_head}
    fraction=sum(v.numel() for v in shared.values())/sum(v.numel() for v in target.values())
    assert len(shared)==468 and fraction>=.90
    detector.model.load_state_dict(shared,strict=False)
    COMMON_INIT=OUT/'common_anatomy_init.pt'; detector.save(COMMON_INIT)
    assert COMMON_INIT.is_file()
    print({'source_sha256':EXPECTED_MASK_CKPT,'common_init_sha256':sha256_file(COMMON_INIT),
           'copied_tensors':len(shared),'backbone_neck_parameter_fraction':fraction,'heads_transferred':False})
    """),
    md("""
    ## 7. Set the NWD scale using spacing boxes from train only

    Keep the previous loss recipe identical. The median target-size scale uses the same 8,223 train boxes in both arms; malposition boxes do not enter this spacing-loss normalizer.
    """),
    code("""
    train_sizes=[]
    for row in train_rows.itertuples(index=False):
        with Image.open(SOURCE/row.image) as im: width,height=im.size
        scale=min(640/width,640/height)
        raw=(SOURCE/row.label).read_text(encoding='utf-8')
        for line in raw.splitlines():
            if not line.strip():continue
            cls,xc,yc,bw,bh=line.split()
            if cls=='0':train_sizes.append((float(bw)*width*scale,float(bh)*height*scale))
    sizes=np.asarray(train_sizes); C_NWD=float(np.median(np.sqrt(sizes[:,0]*sizes[:,1])))
    assert len(sizes)==8223 and 5<=C_NWD<=80
    NWD_LAMBDA=.5
    print({'spacing_train_boxes':len(sizes),'median_width_640':float(np.median(sizes[:,0])),
           'median_height_640':float(np.median(sizes[:,1])),'nwd_scale_C':C_NWD,'nwd_mix':NWD_LAMBDA,
           'validation_used_for_loss_scale':False})
    """),
    md("""
    ## 8. Define the matched YOLO26s + CIoU-NWD worker

    Architecture scale, seed, optimizer, image size, batch, augmentation, stopping rule, and loss remain fixed. Only the training labels/head change from one class to two. Smoke mode uses a deterministic 600-image subset and three epochs strictly to test class mapping, loss, execution, and output collection; it is not a score result.
    """),
    code("""
    worker_source = r'''import argparse,hashlib,json,time
    from pathlib import Path
    import pandas as pd, torch
    from ultralytics import YOLO
    from ultralytics.utils.loss import BboxLoss
    def patch_nwd(C,mix):
        original=BboxLoss.forward
        def forward(self,pred_dist,pred_bboxes,anchor_points,target_bboxes,target_scores,target_scores_sum,fg_mask,imgsz,stride):
            ciou,l1=original(self,pred_dist,pred_bboxes,anchor_points,target_bboxes,target_scores,target_scores_sum,fg_mask,imgsz,stride)
            selected=fg_mask.nonzero(as_tuple=True)
            if len(selected[0])==0:return ciou,l1
            weight=target_scores[selected].sum(-1,keepdim=True); scale=stride[selected[1]]
            pred=pred_bboxes[selected]*scale; target=target_bboxes[selected]*scale
            pxy=(pred[:,:2]+pred[:,2:])*.5; txy=(target[:,:2]+target[:,2:])*.5
            pwh=(pred[:,2:]-pred[:,:2]).clamp(min=0); twh=(target[:,2:]-target[:,:2]).clamp(min=0)
            dist=torch.sqrt(((pxy-txy)**2).sum(-1,keepdim=True)+.25*((pwh-twh)**2).sum(-1,keepdim=True)+1e-9)
            nwd=((1-torch.exp(-dist/C))*weight).sum()/target_scores_sum
            return (1-mix)*ciou+mix*nwd,l1
        BboxLoss.forward=forward
    def sha(path):
        h=hashlib.sha256()
        with open(path,'rb') as f:
            for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
        return h.hexdigest()
    p=argparse.ArgumentParser()
    for name,kw in [('arm',{}),('device',{'type':int}),('data',{}),('init',{}),('out',{}),('C',{'type':float}),('mix',{'type':float}),('epochs',{'type':int}),('patience',{'type':int})]:p.add_argument('--'+name,required=True,**kw)
    a=p.parse_args(); patch_nwd(a.C,a.mix); model=YOLO(a.init); root=Path(a.out); root.mkdir(parents=True,exist_ok=True); start=time.monotonic()
    def guard(trainer):
        elapsed=time.monotonic()-start
        print({'arm':a.arm,'epoch':trainer.epoch+1,'elapsed_seconds':round(elapsed,1)},flush=True)
        if elapsed>5*3600:trainer.stop=True
    model.add_callback('on_train_epoch_end',guard)
    model.train(data=a.data,epochs=a.epochs,patience=a.patience,imgsz=640,batch=16,device=a.device,workers=2,seed=42,deterministic=True,
        optimizer='AdamW',lr0=.001,weight_decay=.0005,mosaic=.5,close_mosaic=10,project=str(root),name=a.arm,save=True,save_period=5,plots=True,verbose=True)
    run=root/a.arm; best=run/'weights'/'best.pt'; assert best.is_file(),best
    history=pd.read_csv(run/'results.csv'); history.columns=history.columns.str.strip()
    result={'arm':a.arm,'device':torch.cuda.get_device_name(a.device),'epochs_completed':len(history),'best_sha256':sha(best),'common_init_sha256':sha(a.init),'run_mode':'smoke_or_full'}
    (run/'training_receipt.json').write_text(json.dumps(result,indent=2)); print(json.dumps(result),flush=True)
    '''
    worker_source=textwrap.dedent(worker_source)
    worker_path=OUT/'worker.py'; worker_path.write_text(worker_source,encoding='utf-8')
    compile(worker_source,'spacing_auxiliary_worker','exec')
    print({'worker_source_chars':len(worker_source),'method':'shared two-class detection with spacing-only early-stopping labels',
           'training_mode':RUN_MODE,'class-1 is auxiliary only':True})
    """),
    md("""
    ## 9. Run a bounded smoke or the paired full comparison

    One worker runs on each T4. In smoke mode, all images remain in their original split, but only a deterministic 600-row train subset is used for three epochs. In full mode, both workers use all 15,030 eligible project train images and the 60-epoch/10-patience schedule. Do not switch to full until the smoke passes and available GPU quota covers the measured runtime.
    """),
    code("""
    def write_smoke_data(root, name, seed=20261124, n=600):
        rows=train_rows.sample(n=min(n,len(train_rows)),random_state=seed).copy()
        smoke=root/'smoke_train'; result=write_split(root,'smoke_train',rows,include_aux=(root==AUX))
        yaml.safe_dump({'path':str(root),'train':'smoke_train/images','val':'valid/images','nc':2 if root==AUX else 1,
                        'names':['gap_or_spacing','malposition_present'] if root==AUX else ['gap_or_spacing']},open(root/'smoke.yaml','w'))
        return result
    if RUN_MODE=='smoke':
        smoke_counts={'project_control':write_smoke_data(BASE,'control'),'auxiliary_two_class':write_smoke_data(AUX,'auxiliary')}
        print(smoke_counts)
        epochs,patience=3,3
    else:
        epochs,patience=60,10
    arms=[('project_control',BASE/'smoke.yaml' if RUN_MODE=='smoke' else BASE/'data.yaml',0),
          ('auxiliary_two_class',AUX/'smoke.yaml' if RUN_MODE=='smoke' else AUX/'data.yaml',1)]
    procs={}; handles={}; start=time.monotonic()
    for arm,data_path,gpu in arms:
        handle=(OUT/f'{arm}.log').open('w',encoding='utf-8'); handles[arm]=handle
        cmd=[sys.executable,'-u',str(worker_path),'--arm',arm,'--device',str(gpu),'--data',str(data_path),'--init',str(COMMON_INIT),
             '--out',str(OUT/arm),'--C',str(C_NWD),'--mix',str(NWD_LAMBDA),'--epochs',str(epochs),'--patience',str(patience)]
        procs[arm]=subprocess.Popen(cmd,stdout=handle,stderr=subprocess.STDOUT)
        print({'arm':arm,'gpu':gpu,'pid':procs[arm].pid},flush=True)
    max_seconds=45*60 if RUN_MODE=='smoke' else 6.25*3600
    stale_limit=15*60; changes={a:time.monotonic() for a,_,_ in arms}; mtimes={a:(OUT/f'{a}.log').stat().st_mtime for a,_,_ in arms}
    while any(p.poll() is None for p in procs.values()):
        now=time.monotonic()
        for arm,_,_ in arms:
            mtime=(OUT/f'{arm}.log').stat().st_mtime
            if mtime>mtimes[arm]:mtimes[arm]=mtime; changes[arm]=now
        stale=[a for a in procs if procs[a].poll() is None and now-changes[a]>stale_limit]
        if stale or now-start>max_seconds:
            for p in procs.values():
                if p.poll() is None:p.terminate()
            for p in procs.values():
                try:p.wait(timeout=20)
                except subprocess.TimeoutExpired:p.kill()
            for h in handles.values():h.close()
            raise TimeoutError({'no_progress_arms':stale,'elapsed_seconds':round(now-start),'mode':RUN_MODE})
        time.sleep(45)
    for h in handles.values():h.close()
    assert all(p.returncode==0 for p in procs.values()),{a:p.returncode for a,p in procs.items()}
    print({'paired_workers':'completed','mode':RUN_MODE,'elapsed_minutes':round((time.monotonic()-start)/60,1)})
    """),
    md("""
    ## 10. Evaluate spacing only, then inspect the auxiliary task separately

    For both models, AP and P/R are taken from class 0 (`gap_or_spacing`) on the same target-only labels. The auxiliary candidate is also evaluated on the two-class annotation view as a diagnostic. Promotion depends only on spacing metrics and the predeclared paired gate, not the auxiliary-class score.
    """),
    code("""
    results={}
    if RUN_MODE=='full':
        eval_arms=[('project_control',BASE,0),('auxiliary_two_class',AUX,1)]
        for arm,root,gpu in eval_arms:
            best=OUT/arm/arm/'weights'/'best.pt'; assert best.is_file(),best
            model=YOLO(str(best))
            primary=model.val(data=str(root/'data.yaml'),imgsz=640,batch=16,device=gpu,workers=2,plots=True)
            sensitivity=model.val(data=str(root/'sensitivity.yaml'),imgsz=640,batch=16,device=gpu,workers=2,plots=False)
            primary_ids=list(map(int,primary.box.ap_class_index.tolist()))
            sensitivity_ids=list(map(int,sensitivity.box.ap_class_index.tolist()))
            assert primary_ids==[0] and sensitivity_ids==[0],(arm,primary_ids,sensitivity_ids)
            def class0(m):
                p,r,ap50,ap=m.box.class_result(0)
                return {'precision':float(p),'recall':float(r),'mAP50':float(ap50),'mAP50-95':float(np.mean(ap))}
            results[arm]={'epochs':len(pd.read_csv(OUT/arm/arm/'results.csv')),'checkpoint_sha256':sha256_file(best),
                          'primary_477':class0(primary),'sensitivity_473':class0(sensitivity)}
            if arm=='auxiliary_two_class':
                aux=model.val(data=str(root/'auxiliary_validation.yaml'),imgsz=640,batch=16,device=gpu,workers=2,plots=False)
                results[arm]['auxiliary_two_class_validation_descriptive']={'map50':float(aux.box.map50),'map50_95':float(aux.box.map)}
        print(pd.DataFrame({k:v['primary_477'] for k,v in results.items()}).T)
        control=results['project_control']; candidate=results['auxiliary_two_class']
        d50=100*(candidate['primary_477']['mAP50']-control['primary_477']['mAP50'])
        d95=100*(candidate['primary_477']['mAP50-95']-control['primary_477']['mAP50-95'])
        dr=100*(candidate['primary_477']['recall']-control['primary_477']['recall'])
        gate=d50>=1 and d95>=0 and (candidate['sensitivity_473']['mAP50-95']>=control['sensitivity_473']['mAP50-95']) and dr>=-1.5
        summary={'experiment':'spacing_auxiliary_malposition_detection','mode':RUN_MODE,'manifest_sha256':EXPECTED_MANIFEST,
                 'spacing_class_id':0,'auxiliary_class_id':1,'train_images':15030,'spacing_train_boxes':8223,'auxiliary_train_boxes':4159,
                 'primary_images':477,'sensitivity_images':473,'validation_membership_unchanged':True,'source_test_opened':False,
                 'patient_independence_verified':False,'arms':results,'deltas_primary_pp':{'mAP50':d50,'mAP50_95':d95,'recall':dr},
                 'predeclared_gate_passed':bool(gate)}
        (OUT/'comparison.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
        shutil.copy2(OUT/'project_control/project_control/weights/best.pt',OUT/'project_control_best.pt')
        shutil.copy2(OUT/'auxiliary_two_class/auxiliary_two_class/weights/best.pt',OUT/'auxiliary_two_class_best.pt')
        print(json.dumps(summary,indent=2))
    else:
        receipts={}
        for arm,_,_ in arms:
            run=OUT/arm/arm
            receipts[arm]={'checkpoint_exists':(run/'weights/best.pt').is_file(),
                           'history_rows':len(pd.read_csv(run/'results.csv')) if (run/'results.csv').is_file() else 0,
                           'receipt':json.loads((run/'training_receipt.json').read_text()) if (run/'training_receipt.json').is_file() else None}
        assert all(v['checkpoint_exists'] and v['history_rows']==3 for v in receipts.values()),receipts
        (OUT/'smoke_receipt.json').write_text(json.dumps({'manifest_sha256':EXPECTED_MANIFEST,'mode':RUN_MODE,'arms':receipts},indent=2))
        print(json.dumps(receipts,indent=2))
    """),
    md("""
    ## Interpretation and promotion rule

    - Smoke outputs verify code and class mapping only; they are not comparative model metrics.
    - For a full run, promote auxiliary training only if spacing AP50 improves by at least 1 percentage point on the primary view, spacing AP50-95 is nondecreasing on both views, and primary recall falls by no more than 1.5 points.
    - Report both fixed cohorts, epochs, checkpoint hashes and the secondary-class diagnostic. If the gate fails, keep the project-only one-class model.
    - The project validation is reused development data, not an independent clinical test. The source test split was not opened; patient independence is unverified.

    **Reference:** Lee et al., “Multi-Task Self-Supervised Object Detection via Recycling of Bounding Box Annotations,” CVPR 2019. The paper motivates reusing box-derived auxiliary supervision; this experiment tests an ordinary two-class shared detector and makes no reproduction claim. [CVF paper](https://openaccess.thecvf.com/content_CVPR_2019/papers/Lee_Multi-Task_Self-Supervised_Object_Detection_via_Recycling_of_Bounding_Box_Annotations_CVPR_2019_paper.pdf)
    """),
])

NOTEBOOK.parent.mkdir(parents=True, exist_ok=True)
NOTEBOOK.write_text(
    json.dumps(
        {
            "cells": cells,
            "metadata": {
                "accelerator": "GPU T4 x2",
                "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                "language_info": {"name": "python", "version": "3.10.12"},
                "kaggle": {"accelerator": "NvidiaTeslaT4", "isInternetEnabled": True},
            },
            "nbformat": 4,
            "nbformat_minor": 5,
        },
        indent=1,
        ensure_ascii=False,
    )
    + "\n",
    encoding="utf-8",
)

STAGE.mkdir(parents=True, exist_ok=True)
(STAGE / NOTEBOOK.name).write_bytes(NOTEBOOK.read_bytes())
metadata = {
    "id": "hngphc73/ds-spacing-auxiliary-detection",
    "title": "DS Spacing Auxiliary Detection",
    "code_file": NOTEBOOK.name,
    "language": "python",
    "kernel_type": "notebook",
    "is_private": False,
    "enable_gpu": True,
    "enable_tpu": False,
    "enable_internet": True,
    "keywords": ["dental", "object-detection", "multitask"],
    "dataset_sources": ["trihuynhviprovcl/dentalselfie-visible-alignment-v2/1"],
    "kernel_sources": ["hngphc73/ds-spacing-iop-anatomy-transfer/2"],
    "competition_sources": [],
    "model_sources": [],
    "docker_image": "",
    "machine_shape": "NvidiaTeslaT4",
}
(STAGE / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
print(f"Wrote {NOTEBOOK}")
print(f"Staged {STAGE}")
