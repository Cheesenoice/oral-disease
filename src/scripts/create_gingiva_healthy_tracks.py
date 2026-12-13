"""Create healthy-negative augmentation and adaptation experiments."""
from pathlib import Path
import json
import nbformat

root=Path(__file__).resolve().parents[2]
source=root/'.venv/work/kaggle/gum_binary_v8n/15_2n_binary_gingival_yolov8n.ipynb'
manifest=(root/'docs/reports/gingivitis_mio/healthy_manifest.csv').read_bytes().decode('utf-8')
manifest_hash='2a83809e7d5a0fc2754d77a9fb6732c67737c14ce8f4ba9376c9937105e3f5f6'
weight_hash='416d220979011a34aaf2aa227cf806734b749a639e1113c851b5ec0a058bedaa'
for tag in ['mixed','adapt']:
    notebook=nbformat.read(source,4)
    notebook.cells[0].source=f'''# 15.7 {tag} - Healthy-image negatives for gingival detection

In the MIO healthy evaluation cohort, both original detectors flagged 47/47 images at confidence 0.25. Train with 178 image-level healthy negatives and retain 47 grouped healthy images for a separate evaluation. The original 160-image D2 validation remains fixed. MIO has no gum-region boxes or verified patient identifiers. Only models and aggregated evidence are saved in Kaggle output; source photographs stay in the temporary working area.'''
    md=nbformat.v4.new_markdown_cell('''## 3. Download and verify the healthy image source
Download the public research archive directly from Zenodo into temporary storage. Verify the published MD5, the frozen manifest SHA-256 and each original image hash. Images labeled healthy at the image level supply no positive detection boxes. Train and evaluation groups are separate.''')
    stage=nbformat.v4.new_code_cell(f'''import io, requests
import numpy as np
from PIL import ImageOps
healthy_manifest = {manifest!r}
assert hashlib.sha256(healthy_manifest.encode('utf-8')).hexdigest() == '{manifest_hash}'
from io import StringIO
healthy = pd.read_csv(StringIO(healthy_manifest))
assert int((healthy.split=='train').sum()) == 178 and int((healthy.split=='eval').sum()) == 47
archive_path = Path('/tmp/mio_sano.zip')
url='https://zenodo.org/records/22047269/files/SANO.zip?download=1'
with requests.get(url,stream=True,timeout=(30,120)) as response:
    response.raise_for_status()
    with archive_path.open('wb') as output:
        for chunk in response.iter_content(chunk_size=1048576):
            if chunk: output.write(chunk)
assert hashlib.md5(archive_path.read_bytes()).hexdigest() == 'bf581c25aa846037b0cac4673de9df90'
eval_root=Path('/tmp/mio_healthy_eval'); eval_root.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(archive_path) as z:
    for row in healthy.itertuples():
        raw=z.read(row.source)
        assert hashlib.sha256(raw).hexdigest()==row.sha256
        image=ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')
        if row.split=='train':
            image.save(target/'images/train'/(f'mio_{{row.Index:04d}}_'+row.sha256[:20]+'.jpg'),quality=95)
            (target/'labels/train'/(f'mio_{{row.Index:04d}}_'+row.sha256[:20]+'.txt')).write_text('')
        else:
            image.save(eval_root/(f'{{row.Index:04d}}_'+row.sha256[:20]+'.jpg'),quality=95)
print('Training negative images:',int((healthy.split=='train').sum()))
print('Held-out healthy images:',len(list(eval_root.glob('*.jpg'))))
assert len(list(eval_root.glob('*.jpg')))==47''')
    notebook.cells[7:7]=[md,stage]
    notebook.cells[9].source='''## 4. Train the healthy-negative model
Compare this data intervention with the original YOLOv8n detector. The held-out healthy cohort is excluded from training. The two arms differ in initialization.'''
    if tag=='adapt':
        notebook.cells[10].source=notebook.cells[10].source.replace("model=YOLO('yolov8n.pt')",f'''weights=[p for p in Path('/kaggle/input').rglob('best.pt') if hashlib.sha256(p.read_bytes()).hexdigest()=='{weight_hash}']
assert len(weights)==1, weights
model=YOLO(str(weights[0]))''')
    notebook.cells[10].source=notebook.cells[10].source.replace("name='gum_binary_v8n'",f"name='gum_healthy_{tag}'").replace('print(results.results_dict)',"print('Training result:',results.results_dict if results is not None else 'see saved outputs')")
    notebook.cells[10].source=notebook.cells[10].source.replace('save=True,save_period=10,plots=True', 'save=True,save_period=10,plots=False')
    notebook.cells[11].source='''## 5. Evaluate the saved checkpoint
Report original D2 detection metrics and the fraction of healthy MIO evaluation images receiving at least one box at confidence 0.25. The source's image-level healthy label does not provide region-level boundaries.'''
    notebook.cells[12].source=f'''run=Path('/kaggle/working/runs/gum_healthy_{tag}')
history=pd.read_csv(run/'results.csv'); history.columns=history.columns.str.strip()
display(history.tail())
history.plot(x='epoch',y=['metrics/mAP50(B)','metrics/mAP50-95(B)'],grid=True); plt.show()
best=run/'weights/best.pt'; assert best.exists()
detector=YOLO(str(best))
metrics=detector.val(data=str(data),imgsz=640,batch=16,device=0,workers=2,plots=True)
baseline_weights=[p for p in Path('/kaggle/input').rglob('best.pt') if hashlib.sha256(p.read_bytes()).hexdigest()=='{weight_hash}']
assert len(baseline_weights)==1, baseline_weights
healthy_results={{}}
eval_rows=healthy[healthy.split=='eval']
for name, current_model in [('baseline',YOLO(str(baseline_weights[0]))),('candidate',detector)]:
    observations=[]
    for row in eval_rows.itertuples():
        path=eval_root/(f'{{row.Index:04d}}_'+row.sha256[:20]+'.jpg')
        prediction=current_model.predict(source=str(path),imgsz=640,device=0,conf=.25,verbose=False)[0]
        observations.append(dict(group=row.group,boxes=len(prediction.boxes)))
    observations=pd.DataFrame(observations)
    assert len(observations)==47
    group_flags=observations.groupby('group').boxes.max()
    healthy_results[name] = dict(images=len(observations), images_flagged=int((observations.boxes>0).sum()),
        groups=len(group_flags),groups_flagged=int((group_flags>0).sum()),total_boxes=int(observations.boxes.sum()))
result=dict(model='gum_healthy_{tag}',manifest_sha256='{manifest_hash}',completed_epochs=len(history),
    best_sha256=hashlib.sha256(best.read_bytes()).hexdigest(), metrics=metrics.results_dict,
    healthy_comparison=healthy_results,healthy_confidence=.25)
print(json.dumps(result,indent=2,default=str))
Path('/kaggle/working/summary.json').write_text(json.dumps(result,indent=2,default=str))'''
    name=f'15_7_gingiva_healthy_{tag}.ipynb'
    stage_dir=root/f'.venv/work/kaggle/gum_healthy_{tag}';stage_dir.mkdir(parents=True,exist_ok=True)
    nbformat.write(notebook,root/'notebooks/gingivitis'/name);nbformat.write(notebook,stage_dir/name)
    metadata=dict(id=f'trihuynhviprovcl/ds-gum-healthy-{tag}',title=f'DS Gum Healthy {tag.title()}',
        code_file=name,language='python',kernel_type='notebook',is_private=False,enable_gpu=True,enable_internet=True,
        machine_shape='NvidiaTeslaT4',dataset_sources=['trihuynhviprovcl/dentalselfie-gum-binary-v1/1'],
        competition_sources=[],kernel_sources=['trihuynhviprovcl/dentalselfie-gum-binary-v8n-20261117/4'])
    (stage_dir/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    print(name)
