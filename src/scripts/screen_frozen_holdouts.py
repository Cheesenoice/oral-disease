"""Flag potential source reuse without consulting any model outputs."""
from stage_frozen_holdouts import *
import cv2,numpy as np
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)
def rows(path):return list(csv.DictReader(open(path,encoding='utf-8-sig')))
def read(p):return json.loads(P(p).read_text())
def features(b):
 a=cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_REDUCED_GRAYSCALE_4)
 small=cv2.resize(a,(32,32),interpolation=cv2.INTER_AREA)
 def h(x):
  d=cv2.dct(np.float32(x))[:8,:8].flatten()
  return int.from_bytes(np.packbits(d>np.median(d[1:])),'big')
 return hashlib.sha256(b).hexdigest(),h(small),h(cv2.flip(small,1))
def find(task):
 refs=[]
 def add(key,n,split):refs.append((key,n,split))
 if task=='spacing':
  z=archive('spacing_dental')
  ignore={'d7f3e2f640c5c219cf0486d4','cdd4842bb15ff4a10286b1d2','2d317bf73290741503a7b773','84558726296547622c33c6cf'}
  keep={r['image_sha256'] for r in rows('data/manifests/alignment_visible_v2_manifest.csv') if r['sample_id'] not in ignore}
  for n in z.namelist():
   if n.startswith(('train/images/','valid/images/')) and n.endswith(('.jpg','.png','.jpeg')) and hashlib.sha256(z.read(n)).hexdigest() in keep:add('spacing_dental',n,n.split('/')[0])
  assert len(refs)==15507,len(refs)
 if task=='crowding':
  for r in rows('data/processed/alignment_crowding_gigikita_v1/manifest.csv'):add('crowding_gigi',r['source_image'],r['split'])
  for r in rows(out/'fipdz_training.csv'):add('crowding_fipdz',r['source_image'],'train')
  assert len(refs)==7140
 if task=='calculus':
  g=P('docs/reports/calculus_grouped')
  for r in rows(g.parent/'calculus_oralhygiene_benchmark/screened_manifest.csv'):add('calculus_close',r['source_image'],r['split'])
  train=read(g/'dual_domain_training_selection.json')['full_train_blocked_groups']
  val=read(g/'crop_train_hard_val_selection.json')['full_val_blocked_groups']
  for r in rows(g/'membership.csv'):
   s=r['split']
   if s=='excluded' or int(r['group']) in (train if s=='train' else val):continue
   add('calculus_full','oral_dataset/'+('valid' if s=='val' else s)+'/images/'+r['name'],s)
  extra=read(g/'additional_dual_validation_selection.json')['retained_image_sha256']
  for r in read('data/processed/calculus_additional_sources_v1/manifest.json')['records']:
   if r['image_sha256'] in extra:add('calculus_app' if 'app' in r['source'] else 'calculus_gigi',r['source_image'],'train')
  assert len(refs)==440,len(refs)
 print(task,Counter((k,s) for k,n,s in refs))
 zs={k:archive(k) for k in sources if k.startswith(task)}
 def extract(r):return features(zs[r[0]].read(r[1]))
 with ThreadPoolExecutor(4) as pool: hashes=list(pool.map(extract,refs))
 for key in zs:
  flags=[]
  for im in sorted((root/key/'images').glob('*')):
   sha0,h1,h2=features(im.read_bytes())
   best=(65,'','')
   for (src,n,s),(sig,h,_) in zip(refs,hashes):
    dist=min((h^h1).bit_count(),(h^h2).bit_count())
    reason='exact' if sha0==sig else 'stem' if src==key and P(n).name.split('.rf.')[0]==im.name.split('.rf.')[0] else 'visual' if dist<=6 else ''
    if reason and dist<best[0]:best=(dist,reason,s)
   if best[1]:flags.append([im.name,*best])
  with (out/(key+'_flags.csv')).open('w',newline='') as f:
   w=csv.writer(f);w.writerow(['file','phash_distance','reason','nearest_split']);w.writerows(flags)
  print(key,len(flags),Counter(r[2] for r in flags))
 if task=='calculus':
  from holdout_sift import sift_screen
  sift_screen(zs,refs)
if __name__=='__main__':
 for t in sys.argv[1:]:find(t)

