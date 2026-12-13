"""Freeze a healthy-image train/evaluation split without publishing images."""
from pathlib import Path
import hashlib
import io
import json
import zipfile

import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT/'data/raw/gingivitis_mio/SANO.zip'
REPORT = ROOT/'docs/reports/gingivitis_mio'
EXPECTED_MD5 = 'bf581c25aa846037b0cac4673de9df90'
assert hashlib.md5(ARCHIVE.read_bytes()).hexdigest() == EXPECTED_MD5
REPORT.mkdir(parents=True,exist_ok=True)


def phash(image):
    gray=np.asarray(ImageOps.grayscale(image).resize((32,32)),dtype=np.float32)
    values=cv2.dct(gray)[:8,:8].flatten()[1:]
    return values > np.median(values)


rows=[]
with zipfile.ZipFile(ARCHIVE) as archive:
    files = sorted(n for n in archive.namelist() if n.lower().endswith(('.jpg','.jpeg','.png')))
    assert len(files)==225
    for name in files:
        raw=archive.read(name)
        with Image.open(io.BytesIO(raw)) as opened:
            image=ImageOps.exif_transpose(opened).convert('RGB')
            hashes=[phash(image),phash(ImageOps.mirror(image))]
            width,height=image.size
        rows.append(dict(source=name,sha256=hashlib.sha256(raw).hexdigest(),width=width,height=height,hashes=hashes))

parents=list(range(len(rows)))
def find(i):
    while parents[i]!=i:
        parents[i]=parents[parents[i]]
        i=parents[i]
    return i
def union(i,j):
    parents[find(i)]=find(j)
edges=[]
for i,a in enumerate(rows):
    for j in range(i+1,len(rows)):
        b=rows[j]
        distance=min(int(np.count_nonzero(a['hashes'][0] != h)) for h in b['hashes'])
        if a['sha256']==b['sha256'] or distance<=2:
            union(i,j)
            edges.append(dict(left=i,right=j,distance=distance))
groups=sorted(set(find(i) for i in range(len(rows))))
rng=np.random.default_rng(42)
rng.shuffle(groups)
evaluation=set(groups[:max(1,round(.2*len(groups)))])
for i,row in enumerate(rows):
    row['group']=find(i)
    row['split']='eval' if row['group'] in evaluation else 'train'
    del row['hashes']
frame=pd.DataFrame(rows)
assert set(frame[frame.split=='train'].group).isdisjoint(frame[frame.split=='eval'].group)
manifest=frame.to_csv(index=False).encode('utf-8')
(REPORT/'healthy_manifest.csv').write_bytes(manifest)
pd.DataFrame(edges).to_csv(REPORT/'healthy_group_edges.csv',index=False)
summary=dict(source='MIO Zenodo 22047269 v2 SANO',source_md5=EXPECTED_MD5,
    manifest_sha256=hashlib.sha256(manifest).hexdigest(),
    description='Image-level healthy labels; no gum-region boxes; patient IDs not verified.',
    counts=frame.groupby('split').agg(images=('source','size'),groups=('group','nunique')).to_dict('index'))
(REPORT/'healthy_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
