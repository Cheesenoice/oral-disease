"""Screen PKNU image-level calculus source against locked detector validation."""
from pathlib import Path
import os,io,zipfile,hashlib
import cv2,numpy as np,pandas as pd
from PIL import Image,ImageOps
cv2.setNumThreads(1);part=int(os.environ['PKNU_PART']);root=Path.cwd();sift=cv2.SIFT_create(nfeatures=350);matcher=cv2.BFMatcher(cv2.NORM_L2)
def feat(im):return sift.detectAndCompute(np.asarray(ImageOps.grayscale(im).resize((512,512))),None)
refs=[]
for p in sorted((root/'data/runs/calculus_v3/calculus_data/images/val').iterdir()):
 with Image.open(p) as im:k,d=feat(im)
 if d is not None and len(d)>=8:refs.append((p.name,k,d))
rows=[]
for label in ['calculus','normal']:
 path=root/'data/raw/calculus_pknu_2023'/(label+'.zip')
 with zipfile.ZipFile(path) as z:
  names=sorted(n for n in z.namelist() if n.lower().endswith('.jpg'))
  for idx,name in enumerate(names):
   if idx%4!=part:continue
   raw=z.read(name)
   with Image.open(io.BytesIO(raw)) as im:im=ImageOps.exif_transpose(im).convert('RGB');views=[im,ImageOps.mirror(im)]
   best=(0,'','')
   for mode,view in zip(['original','flipped'],views):
    k,d=feat(view)
    if d is None or len(d)<8:continue
    for ref,rk,rd in refs:
     pair=matcher.knnMatch(d,rd,k=2);good=[a for a,b in pair if a.distance<.72*b.distance]
     if len(good)<8:continue
     a=np.float32([k[m.queryIdx].pt for m in good]);b=np.float32([rk[m.trainIdx].pt for m in good]);_,mask=cv2.findHomography(a,b,cv2.RANSAC,5.0)
     count=int(mask.sum()) if mask is not None else 0
     if count>best[0]:best=(count,ref,mode)
   rows.append({'label':label,'member':name,'sha256':hashlib.sha256(raw).hexdigest(),'best_inliers':best[0],'validation_match':best[1],'mode':best[2]})
   if len(rows)%20==0:print('part',part,'screened',len(rows),flush=True)
out=root/'docs/reports/calculus_grouped'/f'pknu_screen_part{part}.csv';pd.DataFrame(rows).to_csv(out,index=False);print('part',part,'images',len(rows),'flagged',sum(r['best_inliers']>=8 for r in rows),flush=True)
