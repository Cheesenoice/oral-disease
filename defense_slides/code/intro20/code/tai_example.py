from pathlib import Path
import cv2,torch
from ultralytics import YOLO
torch.set_num_threads(4)
f=sorted(Path('data/processed/gum_binary_v1/images/val').glob('*.jpg'))[0]
model=YOLO('data/runs/gum_weak_balanced_v1/runs/gum_weak_balanced/weights/best.pt')
pred=model.predict(str(f),conf=.25,imgsz=640,device='cpu',verbose=False)[0]
print(f,len(pred.boxes),pred.orig_shape)
cv2.imwrite(str(Path(__file__).resolve().parents[1]/'assets/tai/detection.png'),pred.plot(labels=False,line_width=3))
