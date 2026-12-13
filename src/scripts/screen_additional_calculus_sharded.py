"""Screen additional public calculus annotations against frozen validation."""
from pathlib import Path
import hashlib,io,zipfile,json,os
PART=int(os.environ["DENTAL_SCREEN_PART"])
import cv2,numpy as np,pandas as pd
from PIL import Image,ImageOps
cv2.setNumThreads(1)
root=Path.cwd(); out=root/'docs/reports/calculus_grouped';ref=root/'data/runs/calculus_v3/calculus_data/images/val'
sift=cv2.SIFT_create(nfeatures=350);matcher=cv2.BFMatcher(cv2.NORM_L2)
def feat(im): return sift.detectAndCompute(np.asarray(ImageOps.grayscale(im).resize((512,512))),None)
references=[]
for p in sorted(ref.iterdir()):
 with Image.open(p) as im: k,d=feat(im)
 if d is not None and len(d)>=8:references.append((p.name,k,d))
records=[]
for src in ['gigikita_discloration_v1','dental_app_v8']:
 path=root/'data/raw/alignment_external'/src/'original.zip';source_hash=hashlib.sha256(path.read_bytes()).hexdigest()
 with zipfile.ZipFile(path) as z:
  names=set(z.namelist()); assert "'calculus'" in z.read('data.yaml').decode()
  for idx,label in enumerate(sorted(n for n in names if n.startswith(('train/labels/','valid/labels/')) and n.endswith('.txt'))):
   if idx % 4 != PART: continue
   rows=[x.split() for x in z.read(label).decode().splitlines() if x.strip() and x.split()[0]=='0']
   if not rows:continue
   split=label.split('/')[0];stem=Path(label).stem
   imgs=[f'{split}/images/{stem}{ext}' for ext in ['.jpg','.jpeg','.png'] if f'{split}/images/{stem}{ext}' in names]
   assert len(imgs)==1;raw=z.read(imgs[0])
   with Image.open(io.BytesIO(raw)) as im: im=ImageOps.exif_transpose(im).convert('RGB');views=[im,ImageOps.mirror(im)]
   best=(0,'','')
   for mode,view in zip(['original','flipped'],views):
    k,d=feat(view)
    if d is None or len(d)<8:continue
    for name,rk,rd in references:
     pairs=matcher.knnMatch(d,rd,k=2);good=[a for a,b in pairs if a.distance<.72*b.distance]
     if len(good)<8:continue
     a=np.float32([k[m.queryIdx].pt for m in good]);b=np.float32([rk[m.trainIdx].pt for m in good]);_,mask=cv2.findHomography(a,b,cv2.RANSAC,5.0)
     count=int(mask.sum()) if mask is not None else 0
     if count>best[0]:best=(count,name,mode)
   records.append({'source':src,'source_sha256':source_hash,'split':split,'image':imgs[0],'label':label,'stem':stem.split('.rf.')[0], 'image_sha256':hashlib.sha256(raw).hexdigest(),'boxes':len(rows),'best_inliers':best[0],'validation_match':best[1],'mode':best[2]})
   if len(records)%25==0:print('Screened',len(records),flush=True)
f=pd.DataFrame(records);f.to_csv(out/f'additional_calculus_screen_part{PART}.csv',index=False)
print(f.groupby('source').agg(images=('image','size'),groups=('stem','nunique'),flagged=('best_inliers',lambda x:int((x>=8).sum()))).to_string(),flush=True)
