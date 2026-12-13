"""Screen all benchmark train/validation pairs for feature-level overlap."""
from pathlib import Path
import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[2]
TARGET=ROOT/'data/processed/calculus_oralhygiene_benchmark_v2'
REPORT=ROOT/'docs/reports/calculus_oralhygiene_benchmark'
frame=pd.read_csv(REPORT/'manifest.csv')
sift=cv2.SIFT_create(nfeatures=400)
matcher=cv2.BFMatcher(cv2.NORM_L2)
def features(image):
    return sift.detectAndCompute(np.asarray(image.convert('L').resize((512,512))),None)
train=[]
for row in frame[frame.split=='train'].itertuples():
    image=Image.open(TARGET/row.split/'images'/row.output_image).convert('RGB')
    variants=[image,ImageOps.mirror(image),ImageOps.flip(image),ImageOps.flip(ImageOps.mirror(image))]
    train.append((row, [features(v) for v in variants]))
matches=[]
for number,row in enumerate(frame[frame.split=='valid'].itertuples(),1):
    image=Image.open(TARGET/row.split/'images'/row.output_image).convert('RGB')
    points,desc=features(image)
    if desc is None or len(desc)<15: continue
    for other,variants in train:
        best=0
        for op,od in variants:
            if od is None or len(od)<15: continue
            good=[a for a,b in matcher.knnMatch(desc,od,k=2) if a.distance<.72*b.distance]
            if len(good)<15: continue
            src=np.float32([points[m.queryIdx].pt for m in good])
            dst=np.float32([op[m.trainIdx].pt for m in good])
            _,mask=cv2.findHomography(src,dst,cv2.RANSAC,5.0)
            if mask is not None and int(mask.sum())>=15 and int(mask.sum())/len(good)>=.5:
                best=max(best,int(mask.sum()))
        if best:
            matches.append(dict(valid=row.output_image,train=other.output_image,
                                valid_group=row.group,train_group=other.group,inliers=best))
    if number%20==0: print('Screened',number,'validation images',flush=True)
out=pd.DataFrame(matches,columns=['valid','train','valid_group','train_group','inliers'])
out.to_csv(REPORT/'cross_split_sift_candidates.csv',index=False)
print('Cross-split candidates:',len(out),'train groups:',out.train_group.nunique(),'validation groups:',out.valid_group.nunique())
