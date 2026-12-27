from pathlib import Path as P
import hashlib,json,csv,shutil,sys,os,platform
root=P('.venv/work/heldout').resolve()
out=P('docs/reports/heldout')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
models={r['label']:r for r in json.loads(P('clinic-system/android-app/models/manifest.json').read_text())}
models['spacing']={**models['spacing'],'archive':'spacing_nwd/ciou_nwd_best.pt','sha256':'1acdcde12363e3e36a3f9cdb601923e1c0b01c59d04fa47db24095162f419197'}
def stage(name,key,ib,lb):
 d=root/name
 for sub in ['images','labels']:(d/sub).mkdir(exist_ok=True,parents=True)
 (d/'images'/key).write_bytes(ib)
 (d/'labels'/(P(key).stem+'.txt')).write_bytes(lb)
def primary(t):
 s='gum' if t=='gingiva' else t
 rows=list(csv.DictReader(open('data/manifests/'+s+'.splits.csv')))
 seen=[r for r in rows if r['split']!='test']
 test=[r for r in rows if r['split']=='test']
 for k in ['group_id','sha256','source_sha256']:
  assert not set(r[k] for r in seen).intersection(r[k] for r in test)
 for r in test:
  d=P('data/processed')/s/'dataset'
  i=d/'images/test'/P(r['image']).name;l=d/'labels/test'/P(r['label']).name
  assert sha(i)==r['sha256'] and sha(l)==r['label_sha256']
  lb=l.read_bytes()
  if s=='gum':
   lines=[x.split() for x in lb.decode().splitlines() if x.strip()]
   assert all(x[0] in ['0','1','2'] for x in lines)
   lb=''.join('0 '+' '.join(x[1:])+'\n' for x in lines if x[0]!='0').encode()
  stage(t,i.name,i.read_bytes(),lb)
 assert len(test)==(326 if s=='caries' else 160)
def evaluate(t,name):
 import torch,ultralytics
 torch.set_num_threads(7)
 m=models[t];p=P(m['archive']);assert sha(p)==m['sha256']
 d=root/name
 images=sorted((d/'images').glob('*'))
 rows=[]
 for i in images:
  l=d/'labels'/(i.stem+'.txt')
  rows.append([i.name,sha(i),sha(l),len(l.read_text().splitlines())])
 assert rows and sum(r[-1] for r in rows)
 with (out/(name+'.csv')).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['file','sha256','label_sha256','boxes']);w.writerows(rows)
 cfg=d/'eval.yaml';cfg.write_text(f'path: {d.as_posix()}\ntrain: images\nval: images\ntest: images\nnames: [{t}]\n')
 model=ultralytics.YOLO(str(p));assert len(model.names)==1
 opts=dict(imgsz=m['proposed_export_size'],batch={'caries':8,'crowding':32}.get(t,16),workers=0,device='cpu',conf=.001,iou=.7,max_det=300,half=False,augment=False,split='test',plots=False,verbose=False)
 v=model.val(data=str(cfg),project=str(root/'eval'),name=name,exist_ok=True,**opts)
 assert sum(v.nt_per_class)==sum(r[-1] for r in rows)
 info=dict(task=t,source=name,weights=m['archive'],sha256=sha(p),protocol=opts,torch=torch.__version__,ultralytics=ultralytics.__version__,images=len(rows),positive=sum(r[-1]>0 for r in rows),boxes=sum(r[-1] for r in rows),metrics={k:float(x) for k,x in v.results_dict.items()})
 (out/(name+'.json')).write_text(json.dumps(info,indent=2))
 print(info,flush=True)
if __name__=='__main__':
 for a in sys.argv[1:]:
  if a in ['caries','gingiva']:primary(a)
  evaluate(a.split('_')[0],a)
