from pathlib import Path
import cv2,numpy as np,torch
from ultralytics import YOLO
from PIL import Image,ImageEnhance,ImageFilter
import io
dest=Path(__file__).resolve().parents[1]/'assets/va'
torch.set_num_threads(4)
for task,folder,model in [('caries','caries/dataset/images/val','E1_full_v4/experiments/E1_caries_seed42'),('calc','calculus_oralhygiene_benchmark_v3/valid/images','calculus_extra-coco-26_v1/runs/calculus_dual_yolo26s')]:
 m=YOLO('data/runs/'+model+'/weights/best.pt')
 for f in sorted(Path('data/processed',folder).glob('*.jpg'))[:30]:
  def predict():return m.predict(str(f),imgsz=640,conf=.25,verbose=False,device='cpu')[0]
  pred=predict()
  if len(pred.boxes)==1 and pred.boxes.conf[0]>.7:break
 print(task,f.name,pred.boxes.conf)
 cv2.imwrite(str(dest/(task+'.png')),pred.plot(labels=False,line_width=4))
 if task=='calc':continue
 a=Image.open(f).convert('RGB')
 a.save(dest/'original.png')
 a.filter(ImageFilter.GaussianBlur(1.5)).save(dest/'blur.png')
 ImageEnhance.Brightness(a).enhance(.65).save(dest/'dark.png')
 b=io.BytesIO();a.save(b,'JPEG',quality=35);Image.open(b).save(dest/'jpeg.png')
 gray=cv2.cvtColor(pred.orig_img,cv2.COLOR_BGR2GRAY)
 mask=cv2.threshold(gray,59,255,cv2.THRESH_BINARY_INV)[1]
 cv2.imwrite(str(dest/'gray.png'),gray)
 cv2.imwrite(str(dest/'mask.png'),mask)
 mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
 out=pred.orig_img.copy()
 for c in cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]:
  if cv2.contourArea(c)>100:
   x,y,w,h=cv2.boundingRect(c);cv2.rectangle(out,(x,y),(x+w,y+h),(0,180,255),3)
 cv2.imwrite(str(dest/'rule.png'),out)
 def hook(m,x,y):
  v=y[0].detach().abs().mean(0).numpy()
  v=cv2.normalize(v,None,0,255,cv2.NORM_MINMAX).astype('uint8')
  cv2.imwrite(str(dest/f'layer{m.i}.png'),cv2.applyColorMap(cv2.resize(v,(640,480)),cv2.COLORMAP_VIRIDIS))
 for k in [0,4,10]:m.model.model[k].register_forward_hook(hook)
 with torch.no_grad():m.model(m.predictor.preprocess([pred.orig_img]))


