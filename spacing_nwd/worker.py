import argparse,hashlib,json,time
from pathlib import Path
import pandas as pd, torch
from ultralytics import YOLO
from ultralytics.utils.loss import BboxLoss

def patch_nwd(C, mix):
    original=BboxLoss.forward
    def forward(self,pred_dist,pred_bboxes,anchor_points,target_bboxes,target_scores,target_scores_sum,fg_mask,imgsz,stride):
        ciou_loss,l1_loss=original(self,pred_dist,pred_bboxes,anchor_points,target_bboxes,target_scores,target_scores_sum,fg_mask,imgsz,stride)
        selected=fg_mask.nonzero(as_tuple=True)
        if len(selected[0])==0:return ciou_loss,l1_loss
        weight=target_scores[selected].sum(-1,keepdim=True)
        scale=stride[selected[1]]
        pred=pred_bboxes[selected]*scale
        target=target_bboxes[selected]*scale
        pxy=(pred[:,:2]+pred[:,2:])*.5; txy=(target[:,:2]+target[:,2:])*.5
        pwh=(pred[:,2:]-pred[:,:2]).clamp(min=0); twh=(target[:,2:]-target[:,:2]).clamp(min=0)
        w2=((pxy-txy)**2).sum(-1,keepdim=True)+.25*((pwh-twh)**2).sum(-1,keepdim=True)
        distance=torch.sqrt(w2+1e-9)
        nwd_loss=((1-torch.exp(-distance/C))*weight).sum()/target_scores_sum
        return (1-mix)*ciou_loss+mix*nwd_loss,l1_loss
    BboxLoss.forward=forward

def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
p=argparse.ArgumentParser();p.add_argument('--arm',required=True);p.add_argument('--device',type=int,required=True);p.add_argument('--data',required=True);p.add_argument('--init',required=True);p.add_argument('--out',required=True);p.add_argument('--C',type=float,required=True);p.add_argument('--mix',type=float,required=True);a=p.parse_args()
if a.arm=='ciou_nwd':patch_nwd(a.C,a.mix)
model=YOLO(a.init);root=Path(a.out);root.mkdir(parents=True,exist_ok=True);start=time.monotonic()
def guard(trainer):
 if time.monotonic()-start>5*3600:trainer.stop=True;print('Five-hour epoch-boundary guard reached',flush=True)
model.add_callback('on_train_epoch_end',guard)
model.train(data=a.data,epochs=60,patience=10,imgsz=640,batch=16,device=a.device,workers=2,seed=42,deterministic=True,optimizer='AdamW',lr0=.001,weight_decay=.0005,mosaic=.5,close_mosaic=10,project=str(root),name=a.arm,save=True,save_period=5,plots=True,verbose=True)
run=root/a.arm;best=run/'weights'/'best.pt';assert best.is_file(),best
history=pd.read_csv(run/'results.csv');history.columns=history.columns.str.strip()
val=YOLO(str(best)).val(data=a.data,imgsz=640,batch=16,device=a.device,workers=2,plots=True)
result={'arm':a.arm,'device':torch.cuda.get_device_name(a.device),'epochs_completed':len(history),'best_sha256':sha(best),'common_init_sha256':sha(a.init),'validation_reused':True,'source_test_used':False,'metrics':val.results_dict}
(run/'result.json').write_text(json.dumps(result,indent=2,default=str));print(json.dumps(result,indent=2,default=str),flush=True)
