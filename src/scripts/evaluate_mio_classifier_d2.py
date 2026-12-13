"""Evaluate the MIO-trained image classifier on D2 validation, never test."""
from pathlib import Path
import hashlib,json
import pandas as pd
from ultralytics import YOLO
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'data/runs/mio_classifier_v1'
summary=json.loads((OUT/'summary.json').read_text())
weights=list(OUT.rglob('best.pt')); assert len(weights)==1
assert hashlib.sha256(weights[0].read_bytes()).hexdigest()==summary['checkpoint_sha256']
images=sorted((ROOT/'data/processed/gum_binary_v1/images/val').glob('*'))
labels=ROOT/'data/processed/gum_binary_v1/labels/val'
assert len(images)==160 and all((labels/(p.stem+'.txt')).read_text().strip() for p in images)
model=YOLO(str(weights[0])); rows=[]
for i,path in enumerate(images,1):
    out=model.predict(str(path),imgsz=224,device='cpu',verbose=False)[0]
    scores=out.probs.data.cpu().numpy()
    by_name={out.names[j]:float(score) for j,score in enumerate(scores)}
    rows.append({'image':path.name,'predicted':out.names[int(out.probs.top1)],'p_gingivitis':by_name['gingivitis']})
    if i%40==0: print(i,'/',len(images),flush=True)
frame=pd.DataFrame(rows); report=ROOT/'docs/reports/gingivitis_mio'; frame.to_csv(report/'mio_classifier_d2_validation_predictions.csv',index=False)
print(json.dumps({'images':len(frame),'classified_gingivitis':int((frame.predicted=='gingivitis').sum()),'rate':float((frame.predicted=='gingivitis').mean()),'weight_sha256':summary['checkpoint_sha256']},indent=2))
