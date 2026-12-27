from screen_frozen_holdouts import *
for s,t in [('caries','caries'),('gum','gingiva')]:
 d=P('data/processed')/s/'dataset/images'
 files=[p for p in d.glob('*/*') if p.is_file()]
 with ThreadPoolExecutor(5) as pool:
  data=dict(zip(files,pool.map(lambda p:features(p.read_bytes()),files)))
 flags=[]
 for i,(sha0,h1,h2) in data.items():
  if i.parent.name!='test':continue
  dist,split=min((min((h^h1).bit_count(),(h^h2).bit_count()),p.parent.name) for p,(_,h,_) in data.items() if p.parent.name!='test')
  if dist<=6:flags.append([i.name,dist,'visual',split])
 print(s,len(files),len(flags))
 with (out/(t+'_flags.csv')).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['file','phash_distance','reason','nearest_split']);w.writerows(flags)
