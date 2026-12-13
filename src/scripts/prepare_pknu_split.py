"""Build a split for the PKNU image-label source, locking project validation."""
from pathlib import Path
import hashlib,io,json,re,zipfile
import cv2,numpy as np,pandas as pd
from PIL import Image,ImageOps
cv2.setNumThreads(1);root=Path.cwd();report=root/'docs/reports/calculus_grouped';data=pd.concat([pd.read_csv(report/f'pknu_screen_part{i}.csv').fillna('') for i in range(4)],ignore_index=True);assert len(data)==220 and not data.duplicated(['label','member']).any()
data=data.sort_values(['label','member']).reset_index(drop=True)
sift=cv2.SIFT_create(nfeatures=250);matcher=cv2.BFMatcher(cv2.NORM_L2);images=[]
def ph(im):
 x=np.asarray(ImageOps.grayscale(im).resize((32,32)),np.float32);v=cv2.dct(x)[:8,:8].ravel()[1:];return v>np.median(v)
for row in data.itertuples():
 with zipfile.ZipFile(root/'data/raw/calculus_pknu_2023'/(row.label+'.zip')) as z:raw=z.read(row.member)
 assert hashlib.sha256(raw).hexdigest()==row.sha256
 with Image.open(io.BytesIO(raw)) as opened:im=ImageOps.exif_transpose(opened).convert('RGB');h=[ph(im),ph(ImageOps.mirror(im))];k,d=sift.detectAndCompute(np.asarray(ImageOps.grayscale(im).resize((512,512))),None)
 images.append((h,k,d))
parent=list(range(len(data)))
def find(i):
 while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
 return i
def join(a,b):parent[find(a)]=find(b)
edges=[]
for i in range(len(data)):
 for j in range(i+1,len(data)):
  dist=min(int(np.count_nonzero(images[i][0][0]!=h)) for h in images[j][0]);why=''
  if data.iloc[i].sha256==data.iloc[j].sha256:why='sha256'
  elif dist<=4:why='phash_flip'
  else:
   ka,da=images[i][1:];kb,db=images[j][1:]
   if da is None or db is None or len(da)<15 or len(db)<15:continue
   pairs=matcher.knnMatch(da,db,k=2);good=[a for a,b in pairs if a.distance<.72*b.distance]
   if len(good)<15:continue
   p1=np.float32([ka[m.queryIdx].pt for m in good]);p2=np.float32([kb[m.trainIdx].pt for m in good]);_,mask=cv2.findHomography(p1,p2,cv2.RANSAC,5.)
   inliers=int(mask.sum()) if mask is not None else 0
   if inliers>=15 and inliers/len(good)>=.5:why='sift'
  if why:join(i,j);edges.append({'a':i,'b':j,'reason':why})
for i in range(len(data)):data.loc[i,'group']=find(i)
data.group=data.group.astype(int);data['split']=''
groups=[]
for group,g in data.groupby('group'):
 labels=set(g.label)
 if (g.best_inliers>=8).any(): split='excluded_overlap_candidate'
 elif len(labels)>1: split='quarantine_cross_label'
 else: split='unassigned';groups.append((int(group),next(iter(labels))))
 data.loc[g.index,'split']=split
rng=np.random.default_rng(42)
for label in ['calculus','normal']:
 ids=np.array([x[0] for x in groups if x[1]==label],dtype=int);rng.shuffle(ids);val=set(ids[:max(1,round(len(ids)*.2))]);data.loc[(data.split=='unassigned')&(data.label==label),'split']=data.loc[(data.split=='unassigned')&(data.label==label),'group'].map(lambda x:'valid' if x in val else 'train')
assert set(data[data.split=='train'].group).isdisjoint(set(data[data.split=='valid'].group))
payload=data.to_csv(index=False).encode('utf-8');(report/'pknu_manifest.csv').write_bytes(payload);pd.DataFrame(edges).to_csv(report/'pknu_duplicate_edges.csv',index=False)
summary={'source':'PKNU-PR-ML-Lab/calculus','image_level_labels_only':True,'patient_identifiers_verified':False,'cross_validation_filter':'whole groups excluded if any member >=8 SIFT/RANSAC inliers against frozen detector validation','grouping':'exact SHA256, flipped pHash <=4, SIFT>=15 inliers and >=0.5 inlier ratio','manifest_sha256':hashlib.sha256(payload).hexdigest(),'counts':data.groupby(['split','label']).agg(images=('member','size'),groups=('group','nunique')).reset_index().to_dict('records')}
(report/'pknu_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))
