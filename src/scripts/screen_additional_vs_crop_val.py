"""Screen full-image detector training against fixed crop-domain validation."""
from pathlib import Path
import os,json,hashlib
import cv2,numpy as np,pandas as pd
from PIL import Image,ImageOps
cv2.setNumThreads(1);part=int(os.environ['CALC_SCREEN_PART']);root=Path.cwd();m=json.loads((root/'data/processed/calculus_additional_sources_v1/manifest.json').read_text());train=sorted([dict(r,name=r['image_name'],group=r['source']+'::'+r['source_stem']) for r in m['records']],key=lambda r:r['name']);assert len(train)==44
refroot=root/'data/processed/calculus_oralhygiene_benchmark_v3/valid/images';refs=[];sift=cv2.SIFT_create(nfeatures=350);matcher=cv2.BFMatcher(cv2.NORM_L2)
def feat(image):return sift.detectAndCompute(np.asarray(ImageOps.grayscale(image).resize((512,512))),None)
for p in sorted(refroot.iterdir()):
 with Image.open(p) as image:k,d=feat(image)
 if d is not None and len(d)>=8:refs.append((p.name,k,d))
assert len(list(refroot.iterdir()))==127
rows=[]
for idx,row in enumerate(train):
 if idx%4!=part:continue
 path=root/'data/processed/calculus_additional_sources_v1/images/train'/row['name'];raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==row['image_sha256']
 with Image.open(path) as im: im=ImageOps.exif_transpose(im).convert('RGB');views=[im,ImageOps.mirror(im)]
 best=(0,'','')
 for mode,view in zip(['original','flipped'],views):
  k,d=feat(view)
  if d is None or len(d)<8:continue
  for name,rk,rd in refs:
   pairs=matcher.knnMatch(d,rd,k=2);good=[a for a,b in pairs if a.distance<.72*b.distance]
   if len(good)<8:continue
   a=np.float32([k[x.queryIdx].pt for x in good]);b=np.float32([rk[x.trainIdx].pt for x in good]);_,mask=cv2.findHomography(a,b,cv2.RANSAC,5.)
   count=int(mask.sum()) if mask is not None else 0
   if count>best[0]:best=(count,name,mode)
 rows.append({'name':row['name'],'group':row['group'],'sha256':row['image_sha256'],'best_inliers':best[0],'crop_match':best[1],'mode':best[2]})
 if len(rows)%20==0:print('part',part,'images',len(rows),flush=True)
out=root/'docs/reports/calculus_grouped'/f'additional_vs_crop_val_part{part}.csv';pd.DataFrame(rows).to_csv(out,index=False);print('part',part,'images',len(rows),'flagged',sum(x['best_inliers']>=8 for x in rows),flush=True)

