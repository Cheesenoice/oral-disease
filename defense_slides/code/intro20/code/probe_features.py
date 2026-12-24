"""Probe saved PyTorch detectors on one image per label. No retraining."""
import json,hashlib,cv2,torch,numpy as np
from pathlib import Path
from ultralytics import YOLO
torch.set_num_threads(4)
root=Path('clinic-system/android-app')
dest=Path(__file__).resolve().parents[1]/'assets/probes'
dest.mkdir(exist_ok=True)
data=json.loads((root/'models/exports.json').read_text())
results={}
for name,num in [('caries',1),('calculus',3),('gingiva',2),('crowding',4),('spacing',7)]:
 cfg=data[name];size=cfg['imgsz'];w=root/cfg['source']
 assert hashlib.sha256(w.read_bytes()).hexdigest()==cfg['source_sha256']
 model=YOLO(w)
 path=next(Path('data/demo_images/images').glob(f'{num:02}*'))
 im=cv2.imread(str(path))
 def run(a):return model.predict(a,imgsz=size,rect=False,device='cpu',conf=.25,verbose=False)[0]
 raw=run(im)
 print(name,raw.boxes.data.tolist()[:2])
 assert len(raw.boxes),name

 h,b=im.shape[:2]
 def save(key,a):cv2.imwrite(str(dest/f'{name}_{key}.png'),a)
 save('input',im)
 def mark(a):
  out=a.copy()
  for box in ares.boxes.xyxy.int().tolist():cv2.rectangle(out,tuple(box[:2]),tuple(box[2:]),(77,255,117),max(2,b//240))
  return out
 ares=raw;save('boxes',mark(im))
 def hook(module,args):
  for k,z in enumerate(args[0]):
   if k==1:continue
   m=z[0].abs().mean(0).cpu().numpy()
   s=m.shape[0];t=round(h*min(size/b,size/h));u=round(b*min(size/b,size/h))
   m=cv2.resize(m,(size,size))[(size-t)//2:(size-t)//2+t,(size-u)//2:(size-u)//2+u]
   m=cv2.normalize(m,None,0,255,cv2.NORM_MINMAX).astype(np.uint8)
   save('P'+str(k+3),cv2.applyColorMap(cv2.resize(m,(b,h)),cv2.COLORMAP_VIRIDIS))
 hand=model.model.model[-1].register_forward_pre_hook(hook)
 with torch.no_grad():model.model(model.predictor.preprocess([im]))
 hand.remove()
 gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
 alt=cv2.cvtColor(gray,cv2.COLOR_GRAY2BGR)
 if name=='calculus':alt=cv2.GaussianBlur(im,(0,0),4)
 if name=='crowding':
  alt=np.full_like(im,114);alt[h//4:h//4+h//2,b//4:b//4+b//2]=cv2.resize(im,(b//2,h//2),interpolation=cv2.INTER_AREA)
 if name=='spacing':
  alt=im.copy();alt[:,4:]=im[:,:-4];alt[:,:4]=114
 ares=run(alt);save('altered',mark(alt))
 results[name]=dict(image=path.name,size=size,shape=[b,h],count=len(raw.boxes),changed=len(ares.boxes),confidence=float(raw.boxes.conf.max()),other=float(ares.boxes.conf.max()) if len(ares.boxes) else None)
 print(results[name])
(dest/'probe.json').write_text(json.dumps(results,indent=2))

