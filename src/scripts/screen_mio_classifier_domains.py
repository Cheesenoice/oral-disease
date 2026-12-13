"""Screen cross-domain classifier train/validation images by exact and flip pHash."""
from pathlib import Path
import hashlib,io,zipfile,json
import cv2,numpy as np,pandas as pd
from PIL import Image,ImageOps
root=Path.cwd(); r=root/'docs/reports/gingivitis_mio';m=pd.read_csv(r/'classifier_manifest.csv')
def ph(im):
 x=np.asarray(ImageOps.grayscale(im).resize((32,32)),np.float32); z=cv2.dct(x)[:8,:8].ravel()[1:];return z>np.median(z)
def rec(im):
 im=ImageOps.exif_transpose(im).convert('RGB'); return (ph(im),ph(ImageOps.mirror(im)))
mio=[]
for label,filename in [('healthy','SANO.zip'),('gingivitis','GINGIVITIS.zip')]:
 with zipfile.ZipFile(root/'data/raw/gingivitis_mio'/filename) as z:
  for row in m[(m.label==label)&(m.split!='quarantine')].itertuples():
   with Image.open(io.BytesIO(z.read(row.source))) as im: h=rec(im)
   mio.append((row.split,row.source,row.sha256,h))
d2=[]
for split in ['train','val']:
 for p in sorted((root/'data/processed/gum_binary_v1/images'/split).glob('*')):
  with Image.open(p) as im: h=rec(im)
  d2.append((split,p.name,hashlib.sha256(p.read_bytes()).hexdigest(),h))
rows=[]
for split,name,sha,h in d2:
 other='valid' if split=='train' else 'train'
 near=[]
 for ms,mn,msha,mh in mio:
  if ms!=other:continue
  dist=min(int(np.count_nonzero(h[0]!=x)) for x in mh)
  if sha==msha or dist<=4: near.append((dist,mn))
 rows.append({'split':split,'image':name,'sha256':sha,'cross_split_near_count':len(near),'closest':min(near)[1] if near else ''})
f=pd.DataFrame(rows);f.to_csv(r/'classifier_d2_screen.csv',index=False)
print(f.groupby('split').agg(images=('image','size'),flagged=('cross_split_near_count',lambda x:int((x>0).sum()))).to_string())
