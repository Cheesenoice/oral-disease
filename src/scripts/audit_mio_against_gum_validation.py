"""Screen healthy MIO photographs against locked gingival validation images."""
from pathlib import Path
import io
import zipfile

import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT/'docs/reports/gingivitis_mio'
frame = pd.read_csv(REPORT/'healthy_manifest.csv')
sift = cv2.SIFT_create(nfeatures=400)
matcher = cv2.BFMatcher(cv2.NORM_L2)


def features(image):
    pixels=np.asarray(image.convert('L').resize((512,512)))
    return sift.detectAndCompute(pixels,None)


reference=[]
for path in sorted((ROOT/'data/processed/gum_binary_v1/images/val').iterdir()):
    with Image.open(path) as image:
        points,desc=features(image)
    if desc is not None and len(desc)>=8:
        reference.append((path.name,points,desc))
rows=[]
with zipfile.ZipFile(ROOT/'data/raw/gingivitis_mio/SANO.zip') as archive:
    for index,row in enumerate(frame.itertuples(),1):
        with Image.open(io.BytesIO(archive.read(row.source))) as opened:
            image=ImageOps.exif_transpose(opened).convert('RGB')
        best=(0,'','')
        for mode,view in [('original',image),('horizontal',ImageOps.mirror(image))]:
            points,desc=features(view)
            if desc is None or len(desc)<8: continue
            for name,ref_points,ref_desc in reference:
                matches=matcher.knnMatch(desc,ref_desc,k=2)
                good=[a for a,b in matches if a.distance<.72*b.distance]
                if len(good)<8: continue
                a=np.float32([points[m.queryIdx].pt for m in good])
                b=np.float32([ref_points[m.trainIdx].pt for m in good])
                _,mask=cv2.findHomography(a,b,cv2.RANSAC,5.0)
                count=int(mask.sum()) if mask is not None else 0
                if count>best[0]: best=(count,name,mode)
        rows.append(dict(source=row.source,group=row.group,split=row.split,inliers=best[0],match=best[1],transform=best[2]))
        if index%50==0: print('Screened',index,'/',len(frame),flush=True)
result=pd.DataFrame(rows)
result.to_csv(REPORT/'gum_validation_overlap.csv',index=False)
print('Images flagged >=8 inliers:',int((result.inliers>=8).sum()),'groups:',result[result.inliers>=8].group.nunique())
