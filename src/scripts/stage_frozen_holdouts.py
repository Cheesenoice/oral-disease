from evaluate_frozen_holdouts import *
import zipfile,yaml
sources={
 'spacing_dental':('alignment/Dental*.zip',6,'gap_or_spacing'),
 'crowding_gigi':('alignment_external/gigikita*/original.zip',2,'crowded'),
 'crowding_fipdz':('alignment_external/crowded*/original.zip',0,'Crowded - v1 2025-10-29 10-35am'),
 'calculus_close':('oralhyg*/original.zip',0,'calculus'),
 'calculus_full':('calculus_singh868/*.zip',0,'calculus'),
 'calculus_app':('alignment_external/dental_app*/original.zip',0,'calculus'),
 'calculus_gigi':('alignment_external/gigikita*/original.zip',0,'calculus')}
def archive(name):
 path,k,classname=sources[name]
 p,=P('data/raw').glob(path)
 z=zipfile.ZipFile(p)
 y,={n for n in z.namelist() if n.endswith('data.yaml')}
 assert yaml.safe_load(z.read(y))['names'][k]==classname
 return z
def target(z,n,k):
 l=n.replace('/images/','/labels/').rsplit('.',1)[0]+'.txt'
 boxes=[]
 for line in z.read(l).decode().splitlines():
  a=line.split()
  if not a or int(a[0])!=k:continue
  x,y,w,h=map(float,a[1:])
  assert min(w,h)>0 and min(x-w/2,y-h/2)>=-1e-5 and max(x+w/2,y+h/2)<=1.00001
  boxes.append('0 '+' '.join(a[1:])+'\n')
 return ''.join(boxes).encode()
if __name__=='__main__':
 meta={}
 for name,(pat,k,cls) in sources.items():
  z=archive(name)
  all_images=[n for n in z.namelist() if 'test/images/' in n and P(n).suffix.lower() in ['.jpg','.jpeg','.png']]
  count=0
  for n in all_images:
   lb=target(z,n,k)
   if name.startswith('calculus') and not lb:continue
   stage(name,P(n).name,z.read(n),lb);count+=1
  assert len(list((root/name/'images').glob('*')))==count
  meta[name]=dict(archive=z.filename,sha256=sha(P(z.filename)),total=len(all_images),used=count,class_id=k,label=cls)
  print(name,count,flush=True)
 (out/'sources.json').write_text(json.dumps(meta,indent=2))

