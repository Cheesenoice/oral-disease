"""Compare candidate gingivitis detector flags on identical original MIO images."""
from pathlib import Path
import hashlib,io,json,zipfile
import numpy as np,pandas as pd
from PIL import Image,ImageOps
from ultralytics import YOLO
root=Path.cwd();report=root/'docs/reports/gingivitis_mio';frame=pd.read_csv(report/'classifier_manifest.csv')
specs={'single_teacher':'gum_weak_mio_v1','consensus':'gum_weak_consensus_v1','balanced':'gum_weak_balanced_v1'};models={}
for name,run in specs.items():
 p=root/'data/runs'/run;s=json.loads((p/'summary.json').read_text());w=list(p.rglob('best.pt'));assert len(w)==1 and hashlib.sha256(w[0].read_bytes()).hexdigest()==s['best_sha256'];models[name]=YOLO(str(w[0]))
rows=[]
for label,archive,md5 in [('healthy','SANO.zip','bf581c25aa846037b0cac4673de9df90'),('gingivitis','GINGIVITIS.zip','db12175001086a685a5aa1579c82b961')]:
 p=root/'data/raw/gingivitis_mio'/archive;assert hashlib.md5(p.read_bytes()).hexdigest()==md5
 with zipfile.ZipFile(p) as z:
  for row in frame[(frame.label==label)&(frame.split=='valid')].itertuples():
   raw=z.read(row.source);assert hashlib.sha256(raw).hexdigest()==row.sha256
   image=ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')
   for name,model in models.items():
    boxes=len(model.predict(image,imgsz=640,device='cpu',conf=.25,verbose=False)[0].boxes)
    rows.append({'source':row.source,'label':label,'group':int(row.group),'model':name,'boxes':boxes})
   if len(rows)%60==0:print('Processed',len(rows)//3,'/ 112',flush=True)
f=pd.DataFrame(rows);f.to_csv(report/'weak_detector_comparison_original_images.csv',index=False)
rng=np.random.default_rng(42);summary={}
for name,g in f.groupby('model'):
 summary[name]={}
 for label,cohort in g.groupby('label'):
  groups=cohort.groupby('group').boxes.max().gt(0).astype(int).to_numpy(); draws=rng.choice(groups,size=(5000,len(groups)),replace=True).mean(axis=1)
  summary[name][label]={'images':len(cohort),'images_flagged':int((cohort.boxes>0).sum()),'groups':len(groups),'groups_flagged':int(groups.sum()),'group_flag_rate':float(groups.mean()),'group_bootstrap_95_percentile_interval':[float(x) for x in np.percentile(draws,[2.5,97.5])]}
(report/'weak_detector_group_comparison.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
