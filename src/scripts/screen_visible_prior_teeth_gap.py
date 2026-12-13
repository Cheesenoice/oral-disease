"""Screen previously trained visible-alignment source against fixed spacing validation."""
from pathlib import Path
import hashlib,io,zipfile
import cv2,numpy as np,pandas as pd
from PIL import Image,ImageOps
root=Path.cwd(); archive=root/'data/processed/alignment_visible_v2/alignment_visible_v2_train_valid.zip'; manifest=pd.read_csv(root/'docs/reports/alignment/teeth_gap_v1/manifest.csv')
def ph(im):
 a=np.asarray(ImageOps.grayscale(im).resize((32,32)),dtype=np.float32);x=cv2.dct(a)[:8,:8].ravel()[1:];return x>np.median(x)
target=[]
for row in manifest[manifest.split=='valid'].itertuples():
 p=root/'data/processed/teeth_gap_v1_screened2/valid/images'/row.output_image
 with Image.open(p) as im:
  im=ImageOps.exif_transpose(im).convert('RGB');hs=[ph(im),ph(ImageOps.mirror(im))]
 target.append((row.output_image,row.group,row.image_sha256,hs))
reference=np.asarray([h for _,_,_,hs in target for h in hs]); matches=[]; total=0
with zipfile.ZipFile(archive) as z:
 names=[n for n in z.namelist() if n.lower().endswith(('.jpg','.jpeg','.png')) and ('/train/' in '/'+n or '/val/' in '/'+n)]
 for name in names:
  raw=z.read(name)
  try:
   with Image.open(io.BytesIO(raw)) as im: h=ph(ImageOps.exif_transpose(im)); sha=hashlib.sha256(raw).hexdigest()
  except Exception as exc: raise RuntimeError(name) from exc
  ds=np.count_nonzero(reference!=h,axis=1).reshape(-1,2).min(axis=1)
  for i in np.where(ds<=5)[0]: matches.append({'source':name,'target':target[i][0],'target_group':target[i][1],'distance':int(ds[i]),'exact':sha==target[i][2]})
  total+=1
  if total%3000==0: print('Screened',total,'/',len(names),flush=True)
p=root/'docs/reports/alignment/teeth_gap_v1/visible_prior_phash_matches.csv'
pd.DataFrame(matches,columns=['source','target','target_group','distance','exact']).to_csv(p,index=False)
print('Total',total,'candidate pairs',len(matches),'groups',len(set(x['target_group'] for x in matches)),flush=True)
