# WORKER_SECTION: imports_and_data
import os, json, time, random, hashlib, argparse
from pathlib import Path
import numpy as np, pandas as pd
from PIL import Image
import torch, torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support, balanced_accuracy_score
try:
    from transformers import AutoModel
except ImportError:
    AutoModel=None  # Source-only version; the bounded run installs the pinned package first.

MODEL_ID='facebook/dinov3-vits16-pretrain-lvd1689m'
MODEL_REVISION='114c1379950215c8b35dfcd4e90a5c251dde0d32'
MANIFEST_SHA='b9feaaceb4b9ea94ad540b553927ffb7f67e731098f7a78c770941804cbb4f06'
IMAGE_TRANSFORM=transforms.Compose([transforms.Resize((224,224),interpolation=transforms.InterpolationMode.BILINEAR),
    transforms.ToTensor(),transforms.Normalize((.485,.456,.406),(.229,.224,.225))])
TRAIN_TRANSFORM=transforms.Compose([transforms.Resize((224,224),interpolation=transforms.InterpolationMode.BILINEAR),
    transforms.RandomHorizontalFlip(),transforms.RandomRotation(7,interpolation=transforms.InterpolationMode.BILINEAR,fill=(128,128,128)),
    transforms.ToTensor(),transforms.Normalize((.485,.456,.406),(.229,.224,.225))])
class CropDataset(Dataset):
    def __init__(self,frame,root,training,verify):self.frame=frame.reset_index(drop=True);self.root=Path(root);self.transform=TRAIN_TRANSFORM if training else IMAGE_TRANSFORM;self.verify=verify
    def __len__(self):return len(self.frame)
    def __getitem__(self,index):
        row=self.frame.iloc[index];path=self.root/row.local_path
        if self.verify and hashlib.sha256(path.read_bytes()).hexdigest()!=row.local_sha256:raise ValueError(f'Image hash mismatch: {row.crop_id}')
        with Image.open(path) as image:x=self.transform(image.convert('RGB'))
        return x,int(row.class_id),str(row.crop_id)

class Classifier(nn.Module):
    def __init__(self,backbone):super().__init__();self.backbone=backbone;self.head=nn.Linear(backbone.config.hidden_size,3)
    def forward(self,pixel_values,adapt):
        if adapt:out=self.backbone(pixel_values=pixel_values)
        else:
            with torch.no_grad():out=self.backbone(pixel_values=pixel_values)
        return self.head(out.last_hidden_state[:,0,:].float())

def metrics(y,p):
    cm=confusion_matrix(y,p,labels=[0,1,2]);precision,recall,f1,support=precision_recall_fscore_support(y,p,labels=[0,1,2],zero_division=0)
    return {'accuracy':float(accuracy_score(y,p)),'macro_f1':float(f1.mean()),'balanced_accuracy':float(recall.mean()),
            'class_precision':precision.tolist(),'class_recall':recall.tolist(),'class_f1':f1.tolist(),'support':support.tolist(),'confusion_matrix':cm.tolist()}

def seed_all(seed):
    random.seed(seed);np.random.seed(seed);torch.manual_seed(seed);torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic=True;torch.backends.cudnn.benchmark=False;torch.set_num_threads(2)

def token_from_secret():
    value=os.environ.get('HF_TOKEN')
    if value:return value
    from kaggle_secrets import UserSecretsClient
    return UserSecretsClient().get_secret('HF_TOKEN')

# WORKER_SECTION: training_and_checkpointing
def run_trial(trial,config):
    seed_all(config['seed']);adapt=trial=='last2_blocks_norm_CE'
    root=Path(config['data_root']);out=Path(config['output_root'])/trial;out.mkdir(parents=True,exist_ok=True)
    temp=Path(config['temp_root'])/trial;temp.mkdir(parents=True,exist_ok=True)
    frame=pd.read_csv(config['manifest_path']);train=frame[frame.split.eq('train')].copy();valid=frame[frame.split.eq('val')].copy()
    if config['phase']=='smoke':
        train=train.groupby('class_id',group_keys=False).head(16);valid=valid.groupby('class_id',group_keys=False).head(16)
    assert set(train.class_id)==set(valid.class_id)=={0,1,2}
    token=token_from_secret()
    backbone=AutoModel.from_pretrained(MODEL_ID,revision=MODEL_REVISION,token=token,use_safetensors=True,trust_remote_code=False).to('cuda:0')
    del token
    assert backbone.config._commit_hash==MODEL_REVISION and backbone.config.num_hidden_layers==12
    model=Classifier(backbone).to('cuda:0')
    for parameter in model.parameters():parameter.requires_grad=False
    if adapt:
        for block in model.backbone.layer[-2:]:
            for parameter in block.parameters():parameter.requires_grad=True
        for parameter in model.backbone.norm.parameters():parameter.requires_grad=True
    for parameter in model.head.parameters():parameter.requires_grad=True
    trainable={n:p for n,p in model.named_parameters() if p.requires_grad}
    if adapt:assert any('backbone.layer.10.' in n for n in trainable) and any('backbone.layer.11.' in n for n in trainable)
    else:assert set(trainable)=={'head.weight','head.bias'}
    trainable_count=sum(p.numel() for p in trainable.values());total_count=sum(p.numel() for p in model.parameters())
    groups=[]
    enc=[p for n,p in trainable.items() if n.startswith('backbone.')]
    head=[p for n,p in trainable.items() if n.startswith('head.')]
    if enc:groups.append({'params':enc,'lr':config['encoder_lr']})
    groups.append({'params':head,'lr':config['head_lr']})
    optimizer=torch.optim.AdamW(groups,weight_decay=config['weight_decay'])
    scaler=torch.amp.GradScaler('cuda')
    train_generator=torch.Generator().manual_seed(config['seed'])
    train_loader=DataLoader(CropDataset(train,root,True,False),batch_size=config['batch_size'],shuffle=True,num_workers=2,pin_memory=True,
       generator=train_generator,worker_init_fn=lambda wid:np.random.seed(torch.initial_seed()%2**32))
    val_loader=DataLoader(CropDataset(valid,root,False,False),batch_size=64,shuffle=False,num_workers=2,pin_memory=True)
    signature=hashlib.sha256(json.dumps({k:v for k,v in config.items() if k not in ['output_root','temp_root','manifest_path','data_root'] }|{'trial':trial},sort_keys=True).encode()).hexdigest()
    resume=temp/'resume.pt';best=temp/'best.pt';history=[];best_score=-1.;stale=0;start_epoch=1
    if resume.exists() and config['phase']=='full':
        state=torch.load(resume,map_location='cpu',weights_only=False);assert state['signature']==signature
        model.load_state_dict(state['model']);optimizer.load_state_dict(state['optimizer']);scaler.load_state_dict(state['scaler'])
        start_epoch=state['epoch']+1;history=state['history'];best_score=state['best_score'];stale=state['stale']
        random.setstate(state['python_rng']);np.random.set_state(state['numpy_rng']);torch.set_rng_state(state['torch_rng']);torch.cuda.set_rng_state(state['cuda_rng']);train_generator.set_state(state['loader_rng'])
    def evaluate():
        model.eval();ys=[];ps=[];probs=[];losses=[]
        with torch.inference_mode():
            for step,(x,y,_) in enumerate(val_loader):
                x=x.cuda(non_blocking=True);y=y.cuda(non_blocking=True)
                with torch.autocast('cuda',dtype=torch.float16):logits=model(x,adapt)
                loss=nn.functional.cross_entropy(logits.float(),y);prob=logits.float().softmax(1)
                ys.extend(y.cpu().tolist());ps.extend(prob.argmax(1).cpu().tolist());probs.extend(prob.cpu().tolist());losses.append(float(loss)*len(y))
                if config['phase']=='smoke' and step>=1:break
        return metrics(ys,ps),sum(losses)/len(ys),ys,ps,probs
    max_epochs=1 if config['phase']=='smoke' else config['max_epochs']
    started=time.monotonic();stop_reason='max_epochs'
    for epoch in range(start_epoch,max_epochs+1):
        if time.monotonic()-started>config['worker_seconds']:stop_reason='time_budget';break
        if config['phase']=='full' and stale>=config['patience']:stop_reason='early_stopping';break
        model.train();loss_sum=0.;seen=0
        for step,(x,y,_) in enumerate(train_loader):
            if config['phase']=='smoke' and step>=2:break
            x=x.cuda(non_blocking=True);y=y.cuda(non_blocking=True);optimizer.zero_grad(set_to_none=True)
            with torch.autocast('cuda',dtype=torch.float16):logits=model(x,adapt)
            loss=nn.functional.cross_entropy(logits.float(),y);scaler.scale(loss).backward()
            if step==0:
                assert model.head.weight.grad is not None and torch.isfinite(model.head.weight.grad).all()
                backbone_grads=[(name,p.grad) for name,p in model.backbone.named_parameters()]
                if adapt:
                    assert any(name.startswith('layer.10.') and grad is not None for name,grad in backbone_grads)
                    assert any(name.startswith('layer.11.') and grad is not None for name,grad in backbone_grads)
                    assert all(grad is None for name,grad in backbone_grads
                               if not (name.startswith('layer.10.') or name.startswith('layer.11.') or name.startswith('norm.')))
                else:assert all(grad is None for _,grad in backbone_grads)
                print('Gradient routing check passed:',trial,flush=True)
            scaler.step(optimizer);scaler.update()
            loss_sum+=float(loss.detach())*len(y);seen+=len(y)
            if step%50==0:(temp/'heartbeat.txt').write_text(str(time.time()))
        vm,vl,ys,ps,probs=evaluate();improved=vm['macro_f1']>best_score
        if improved:
            best_score=vm['macro_f1'];stale=0
            torch.save(model.state_dict(),best)
        else:stale+=1
        history.append({'epoch':epoch,'train_loss':loss_sum/seen,'val_loss':vl,'macro_f1':vm['macro_f1'],'accuracy':vm['accuracy'],
                        'trainable_parameters':trainable_count,'seconds':time.monotonic()-started})
        torch.save({'signature':signature,'epoch':epoch,'model':model.state_dict(),'optimizer':optimizer.state_dict(),
                    'scaler':scaler.state_dict(),'best_score':best_score,'stale':stale,'history':history,
                    'python_rng':random.getstate(),'numpy_rng':np.random.get_state(),'torch_rng':torch.get_rng_state(),
                    'loader_rng':train_generator.get_state(),
                    'cuda_rng':torch.cuda.get_rng_state()},resume)
        pd.DataFrame(history).to_csv(out/'history.csv',index=False)
        (temp/'heartbeat.txt').write_text(str(time.time()))
        print(json.dumps({'trial':trial,**history[-1]}),flush=True)
        if config['phase']=='smoke':
            restore=torch.load(resume,map_location='cpu',weights_only=False);assert restore['signature']==signature
            model.load_state_dict(restore['model']);optimizer.load_state_dict(restore['optimizer']);scaler.load_state_dict(restore['scaler'])
            print('SMOKE_CHECKPOINT_RESTORE_OK',flush=True)
    if not best.exists():raise RuntimeError(f'No checkpoint saved for {trial}')
    model.load_state_dict(torch.load(best,map_location='cuda:0',weights_only=True));vm,vl,ys,ps,probs=evaluate()
    pred_frame=pd.DataFrame({'crop_id':valid.crop_id.tolist()[:len(ys)],'true_class':ys,'predicted_class':ps,
                             'probabilities':[json.dumps(x) for x in probs]})
    pred_frame.to_csv(out/'validation_predictions.csv',index=False)
    result={'trial':trial,'phase':config['phase'],'seed':config['seed'],'metrics':vm,'val_loss':vl,
            'epochs_completed':len(history),'selected_epoch':int(max(history,key=lambda r:r['macro_f1'])['epoch']),
            'stop_reason':stop_reason,'elapsed_seconds':time.monotonic()-started,'gpu':torch.cuda.get_device_name(0),
            'torch':torch.__version__,'transformers':__import__('transformers').__version__,
            'model_id':MODEL_ID,'model_revision':MODEL_REVISION,'manifest_sha256':MANIFEST_SHA,
            'trainable_parameters':trainable_count,'total_parameters':total_count,'trainable_names':list(trainable),
            'test_images_opened':0,'signature':signature}
    (out/'metrics.json').write_text(json.dumps(result,indent=2));return result

# WORKER_SECTION: worker_entrypoint
def worker_main():
    parser=argparse.ArgumentParser();parser.add_argument('--trial',required=True);parser.add_argument('--config',required=True)
    args=parser.parse_args();config=json.loads(Path(args.config).read_text())
    run_trial(args.trial,config)

if __name__=="__main__":
    worker_main()
