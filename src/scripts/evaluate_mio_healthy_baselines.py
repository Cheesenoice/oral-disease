"""Measure gum-detector flags on the held-out MIO healthy-image cohort."""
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

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT/'docs/reports/gingivitis_mio'
ARCHIVE = ROOT/'data/raw/gingivitis_mio/SANO.zip'
summary = json.loads((REPORT/'healthy_summary.json').read_text())
assert hashlib.sha256((REPORT/'healthy_manifest.csv').read_bytes()).hexdigest()==summary['manifest_sha256']
frame = pd.read_csv(REPORT/'healthy_manifest.csv')
evaluation = frame[frame.split=='eval']
models = {
    'yolov8n': ROOT/'data/runs/gum_binary_v8n_v4/runs/gum_binary_v8n/weights/best.pt',
    'yolov8s': ROOT/'data/runs/gum_binary_v8s_v3/runs/gum_binary_v8s/weights/best.pt',
}
records=[]
with zipfile.ZipFile(ARCHIVE) as archive:
    for name,path in models.items():
        assert path.exists(), path
        model=YOLO(str(path))
        for number,row in enumerate(evaluation.itertuples(),1):
            raw=archive.read(row.source)
            assert hashlib.sha256(raw).hexdigest()==row.sha256
            image=ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')
            bgr=cv2.cvtColor(np.asarray(image),cv2.COLOR_RGB2BGR)
            result=model.predict(source=bgr,imgsz=640,device='cpu',conf=.25,verbose=False)[0]
            scores=result.boxes.conf.cpu().numpy()
            records.append(dict(model=name,source=row.source,sha256=row.sha256,
                                detections=len(scores),max_confidence=float(scores.max()) if len(scores) else 0.0))
            if number % 10 == 0:
                print(name,number,'/',len(evaluation),flush=True)
result=pd.DataFrame(records)
result.to_csv(REPORT/'healthy_baseline_predictions.csv',index=False)
stats=result.groupby('model').agg(images=('source','size'),images_flagged=('detections',lambda x:int((x>0).sum())),
                                  total_boxes=('detections','sum'))
stats['image_flag_rate']=stats.images_flagged/stats.images
stats.to_csv(REPORT/'healthy_baseline_summary.csv')
print(stats.to_string())
