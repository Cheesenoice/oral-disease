from pathlib import Path
import json,hashlib,io,zipfile
from PIL import Image,ImageOps
import pandas as pd
from ultralytics import YOLO
r=Path.cwd();df=pd.read_csv(r/'docs/reports/calculus_grouped/pknu_manifest.csv').fillna('');models={}
for label,path,sha in [('baseline','data/runs/calculus_yolo11s_mosaic_half_v1/runs/calculus_yolo11s_mosaic_half/weights/best.pt','cb6bfc182835e011250a5aed8052b0b2abdd5fb2996037e2c5410ff43dcc62c5'),('inner_ciou','data/runs/calculus_inner_ciou_v1/runs/calculus_inner_ciou/weights/best.pt','7287227cf2e1b44322e68f46a5236e0fbfbb69e7d81604dae08c016d41b91d4f')]:
 p=r/path;assert hashlib.sha256(p.read_bytes()).hexdigest()==sha;models[label]=YOLO(str(p))
rows=[]
for label,group in df[df.split=='valid'].groupby('label'):
 with zipfile.ZipFile(r/'data/raw/calculus_pknu_2023'/(label+'.zip')) as z:
  for row in group.itertuples():
   raw=z.read(row.member);assert hashlib.sha256(raw).hexdigest()==row.sha256
   image=ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')
   for name,m in models.items():rows.append({'label':label,'group':row.group,'member':row.member,'model':name,'boxes':len(m.predict(image,imgsz=640,conf=.25,device='cpu',verbose=False)[0].boxes)})
f=pd.DataFrame(rows);f.to_csv(r/'docs/reports/calculus_grouped/pknu_baseline_flags.csv',index=False)
print(f.groupby(['model','label']).agg(images=('boxes','size'),flagged=('boxes',lambda x:int((x>0).sum())),groups=('group','nunique')).to_string())
