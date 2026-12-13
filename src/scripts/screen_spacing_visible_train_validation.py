from pathlib import Path
import hashlib,zipfile,cv2,numpy as np,pandas as pd,json
root=Path.cwd();m=pd.read_csv(root/'data/manifests/alignment_visible_v2_manifest.csv');archive=root/'data/processed/alignment_visible_v2/alignment_visible_v2_train_valid.zip';cv2.setNumThreads(1)
def ph(image):
 gray=cv2.cvtColor(image,cv2.COLOR_BGR2GRAY);a=cv2.resize(gray,(32,32),interpolation=cv2.INTER_AREA).astype(np.float32);f=cv2.dct(a)[:8,:8].ravel()[1:];return np.packbits(f>np.median(f))
rows=[]
with zipfile.ZipFile(archive) as z:
 for i,row in enumerate(m.itertuples(),1):
  img=cv2.imdecode(np.frombuffer(z.read(row.image),np.uint8),cv2.IMREAD_COLOR);assert img is not None
  rows.append((row.sample_id,row.split,row.group_id_sha256_20,ph(img),ph(cv2.flip(img,1))))
  if i%3000==0:print('Hashed',i,'/',len(m),flush=True)
train=[r for r in rows if r[1]=='train'];valid=[r for r in rows if r[1]=='valid'];a=np.stack([r[3] for r in train]);b=np.stack([r[4] for r in train]);lut=np.asarray([int(i).bit_count() for i in range(256)],np.uint8);matches=[]
for v in valid:
 d=np.minimum(lut[np.bitwise_xor(a,v[3])].sum(axis=1),lut[np.bitwise_xor(b,v[3])].sum(axis=1));ids=np.where(d<=5)[0]
 for j in ids:matches.append({'train_sample':train[j][0],'train_group':train[j][2],'valid_sample':v[0],'valid_group':v[2],'phash_distance':int(d[j])})
report=root/'docs/reports/alignment';pd.DataFrame(matches,columns=['train_sample','train_group','valid_sample','valid_group','phash_distance']).to_csv(report/'spacing_visible_cross_split_phash_candidates.csv',index=False)
out={'method':'flip-aware pHash Hamming <=5; candidate matches not adjudicated','source_test_used':False,'train_images':len(train),'valid_images':len(valid),'candidate_pairs':len(matches),'valid_images_with_candidate':len(set(x['valid_sample'] for x in matches)),'train_images_with_candidate':len(set(x['train_sample'] for x in matches)),'image_exact_sha_cross_split':0};(report/'spacing_visible_cross_split_phash_summary.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out,indent=2),flush=True)
