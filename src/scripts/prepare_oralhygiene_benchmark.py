"""Prepare a grouped, source-specific calculus-crop benchmark."""
from pathlib import Path
import hashlib
import io
import json
import zipfile

import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[2]
ARCHIVE=ROOT/'data/raw/oralhygienedetection2_v1/original.zip'
AUDIT=ROOT/'docs/reports/calculus_oralhygiene_audit/positive_image_audit.csv'
TARGET=ROOT/'data/processed/calculus_oralhygiene_benchmark_v2'
REPORT=ROOT/'docs/reports/calculus_oralhygiene_benchmark'
REPORT.mkdir(parents=True,exist_ok=True)
frame=pd.read_csv(AUDIT)
assert len(frame)==407 and set(frame['split'])=={'train','valid'}
source_hash='c5a70f07bcced8901335cd0940b4f07bc4a92c6025b376f45f07aef25bd33eae'
assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()==source_hash
names=sorted(frame.source_stem.unique())
sift=cv2.SIFT_create(nfeatures=400)
matcher=cv2.BFMatcher(cv2.NORM_L2)


def extract(image):
    gray=np.array(ImageOps.grayscale(image).resize((512,512)))
    return sift.detectAndCompute(gray,None)


def phash(image):
    pixels=np.asarray(ImageOps.grayscale(image).resize((32,32)),dtype=np.float32)
    values=cv2.dct(pixels)[:8,:8].flatten()[1:]
    return values>np.median(values)


features=[]
with zipfile.ZipFile(ARCHIVE) as archive:
    for name in names:
        row=frame[frame.source_stem==name].iloc[0]
        image=Image.open(io.BytesIO(archive.read(row.image))).convert('RGB')
        variants=[image,ImageOps.mirror(image),ImageOps.flip(image),ImageOps.flip(ImageOps.mirror(image))]
        features.append(dict(hashes=[phash(v) for v in variants],sift=[extract(v) for v in variants]))
parents=list(range(len(names)))
def find(i):
    while parents[i]!=i:
        parents[i]=parents[parents[i]]
        i=parents[i]
    return i
def union(i,j): parents[find(i)]=find(j)
edges=[]
for i,a in enumerate(features):
    for j in range(i+1,len(features)):
        b=features[j]
        distance=min(int(np.count_nonzero(a['hashes'][0]!=h)) for h in b['hashes'])
        reasons=[]
        if distance<=4: reasons.append('phash_flip')
        points,desc=a['sift'][0]
        if not reasons and desc is not None and len(desc)>=15:
            for other_points,other_desc in b['sift']:
                if other_desc is None or len(other_desc)<15: continue
                good=[x for x,y in matcher.knnMatch(desc,other_desc,k=2) if x.distance<.72*y.distance]
                if len(good)<15: continue
                x=np.float32([points[m.queryIdx].pt for m in good])
                y=np.float32([other_points[m.trainIdx].pt for m in good])
                _,mask=cv2.findHomography(x,y,cv2.RANSAC,5.0)
                if mask is not None and int(mask.sum())>=15 and int(mask.sum())/len(good)>=.5:
                    reasons.append('sift'); break
        if reasons:
            union(i,j);edges.append(dict(left=names[i],right=names[j],reasons='|'.join(reasons),distance=distance))
groups=sorted(set(find(i) for i in range(len(names))))
assert len(groups)>=12, f'Insufficient independent visual groups: {len(groups)}'
rng=np.random.default_rng(42);rng.shuffle(groups)
evaluation=set(groups[:max(12,round(len(groups)*.2))])
group_map={name:find(i) for i,name in enumerate(names)}
frame['group']=frame.source_stem.map(group_map)
frame['benchmark_split']=frame['group'].map(lambda group:'valid' if group in evaluation else 'train')
assert set(frame[frame.benchmark_split=='train'].group).isdisjoint(frame[frame.benchmark_split=='valid'].group)
for folder in ['train/images','train/labels','valid/images','valid/labels']:
    (TARGET/folder).mkdir(parents=True,exist_ok=True)
records=[]
with zipfile.ZipFile(ARCHIVE) as archive:
    for row in frame.itertuples():
        raw=archive.read(row.image)
        assert hashlib.sha256(raw).hexdigest()==row.image_sha256
        labels=[line for line in archive.read(row.label).decode().splitlines() if line.strip() and line.split()[0]=='0']
        assert len(labels)==row.calculus_boxes and labels
        label_bytes=('\n'.join(labels)+'\n').encode()
        output_name=f'{row.split}_{Path(row.image).name}'
        (TARGET/row.benchmark_split/'images'/output_name).write_bytes(raw)
        (TARGET/row.benchmark_split/'labels'/(Path(output_name).stem+'.txt')).write_bytes(label_bytes)
        records.append(dict(source_image=row.image,source_stem=row.source_stem,group=row.group,
            split=row.benchmark_split,output_image=output_name,image_sha256=row.image_sha256,
            label_sha256=hashlib.sha256(label_bytes).hexdigest(),boxes=len(labels)))
result=pd.DataFrame(records)
result.to_csv(REPORT/'manifest.csv',index=False)
pd.DataFrame(edges).to_csv(REPORT/'group_edges.csv',index=False)
(TARGET/'data.yaml').write_text('path: .\ntrain: train/images\nval: valid/images\nnames:\n  0: calculus\n')
summary=dict(source_sha256=source_hash,source_test_used=False,
    source_test_bytes_read_during_integrity_check=True,positive_only=True,
    grouping='source names, flip-aware phash and SIFT; patient independence unverified',
    counts=result.groupby('split').agg(images=('output_image','size'),boxes=('boxes','sum'),groups=('group','nunique')).to_dict('index'))
(REPORT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
