"""Exploratory classifier gating for the MIO weak detector on grouped validation."""
from pathlib import Path
import hashlib,io,json,zipfile
import pandas as pd
from PIL import Image,ImageOps
from ultralytics import YOLO
R=Path.cwd(); report=R/'docs/reports/gingivitis_mio';frame=pd.read_csv(report/'classifier_manifest.csv')
paths={'classifier':R/'data/runs/mio_d2_joint_v1/runs/mio_d2_joint/weights/best.pt','detector':R/'data/runs/gum_weak_mio_v1/runs/gum_weak_mio/weights/best.pt'}
expected={'classifier':'e1c7442e52204737f72c1f95950cebb27ae3fda405997bf81b83a074331d9958','detector':'c35486acc06454a67fc39a120ce00885a4bb53e3f20062d384bf2ddafc718c3a'}
for k,p in paths.items():assert hashlib.sha256(p.read_bytes()).hexdigest()==expected[k]
models={k:YOLO(str(p)) for k,p in paths.items()};out=[]
for label,archive,md5 in [('healthy','SANO.zip','bf581c25aa846037b0cac4673de9df90'),('gingivitis','GINGIVITIS.zip','db12175001086a685a5aa1579c82b961')]:
 p=R/'data/raw/gingivitis_mio'/archive;assert hashlib.md5(p.read_bytes()).hexdigest()==md5
 with zipfile.ZipFile(p) as z:
  for row in frame[(frame.label==label)&(frame.split=='valid')].itertuples():
   raw=z.read(row.source);assert hashlib.sha256(raw).hexdigest()==row.sha256
   image=ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')
   cls=models['classifier'].predict(image,imgsz=224,device='cpu',verbose=False)[0]; name=cls.names[int(cls.probs.top1)]
   det=models['detector'].predict(image,imgsz=640,conf=.25,device='cpu',verbose=False)[0]
   out.append({'label':label,'group':row.group,'source':row.source,'classifier_prediction':name,'detector_boxes':len(det.boxes),'gated_boxes':len(det.boxes) if name=='gingivitis' else 0})
   if len(out)%20==0:print('Evaluated',len(out),'/ 112',flush=True)
f=pd.DataFrame(out);f.to_csv(report/'classifier_gate_weak_detector.csv',index=False)
summary={}
for label,g in f.groupby('label'):
 summary[label]={'images':len(g),'detector_flagged':int((g.detector_boxes>0).sum()),'gate_flagged':int((g.gated_boxes>0).sum()),'groups':g.group.nunique(),'detector_groups_flagged':int((g.groupby('group').detector_boxes.max()>0).sum()),'gate_groups_flagged':int((g.groupby('group').gated_boxes.max()>0).sum())}
(report/'classifier_gate_weak_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
