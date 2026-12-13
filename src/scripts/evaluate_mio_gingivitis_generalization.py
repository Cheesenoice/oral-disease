"""Compare image-level detection on independent-source gingivitis photographs."""
from pathlib import Path
import hashlib
import io
import json
import zipfile

import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageOps
from ultralytics import YOLO

ROOT=Path(__file__).resolve().parents[2]
ARCHIVE=ROOT/'data/raw/gingivitis_mio/GINGIVITIS.zip'
REPORT=ROOT/'docs/reports/gingivitis_mio'
assert hashlib.md5(ARCHIVE.read_bytes()).hexdigest()=='db12175001086a685a5aa1579c82b961'
models={
    'baseline':ROOT/'data/runs/gum_binary_v8n_v4/runs/gum_binary_v8n/weights/best.pt',
    'mixed':ROOT/'data/runs/gum_healthy_mixed_v1/runs/gum_healthy_mixed/weights/best.pt',
    'adapt':ROOT/'data/runs/gum_healthy_adapt_v1/runs/gum_healthy_adapt/weights/best.pt',
}
expected={'baseline':'416d220979011a34aaf2aa227cf806734b749a639e1113c851b5ec0a058bedaa',
          'mixed':'3f8c2d0167f25460eccac47e660d482c6f3db671c824a933f7418e35e16499ad',
          'adapt':'7d0708181ee3b2d1efca4c0cdbc394e5b0042fc5f2ffffb3112c92fa41dc1d17'}
for name,path in models.items(): assert hashlib.sha256(path.read_bytes()).hexdigest()==expected[name]
records=[]
with zipfile.ZipFile(ARCHIVE) as archive:
    images=sorted(name for name in archive.namelist() if name.lower().endswith(('.jpg','.jpeg','.png')))
    print('Image-level gingivitis photos:',len(images))
    detectors={name:YOLO(str(path)) for name,path in models.items()}
    for index,name in enumerate(images,1):
        raw=archive.read(name)
        image=ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')
        array=cv2.cvtColor(np.asarray(image),cv2.COLOR_RGB2BGR)
        for model,detector in detectors.items():
            result=detector.predict(source=array,imgsz=640,device='cpu',conf=.25,verbose=False)[0]
            scores=result.boxes.conf.cpu().numpy()
            records.append(dict(model=model,source=name,sha256=hashlib.sha256(raw).hexdigest(),
                detections=len(scores),max_confidence=float(scores.max()) if len(scores) else 0))
        if index%25==0: print('Evaluated',index,'/',len(images),flush=True)
frame=pd.DataFrame(records)
frame.to_csv(REPORT/'external_gingivitis_predictions.csv',index=False)
summary=frame.groupby('model').agg(images=('source','size'),images_flagged=('detections',lambda x:int((x>0).sum())),
                                   total_boxes=('detections','sum'))
summary['image_detection_rate']=summary.images_flagged/summary.images
summary.to_csv(REPORT/'external_gingivitis_summary.csv')
print(summary.to_string())
