from screen_frozen_holdouts import *
def sift_screen(zs,refs):
 def feat(a):return cv2.SIFT_create(nfeatures=350).detectAndCompute(a,None)
 def gray(b):return cv2.resize(cv2.imdecode(np.frombuffer(b,np.uint8),0),(512,512))
 def ref(r):
  k,n,s=r
  return s,feat(gray(zs[k].read(n)))
 def match(p):
  im=gray(p.read_bytes())
  matcher=cv2.BFMatcher()
  for a in [im,cv2.flip(im,1)]:
   kp,d=feat(a)
   if d is None:continue
   for s,(rk,rd) in database:
    if rd is None or len(rd)<8:continue
    good=[x for x,y in matcher.knnMatch(d,rd,k=2) if x.distance<.72*y.distance]
    if len(good)<8:continue
    x=np.float32([kp[m.queryIdx].pt for m in good]);y=np.float32([rk[m.trainIdx].pt for m in good])
    _,mask=cv2.findHomography(x,y,cv2.RANSAC,5.)
    if mask is not None and mask.sum()>=8:return [p.name,'','SIFT',s]
 with ThreadPoolExecutor(6) as pool:
  database=list(pool.map(ref,refs))
  for key in zs:
   path=out/(key+'_flags.csv')
   blocked={r['file'] for r in rows(path)}
   pending=[p for p in sorted((root/key/'images').glob('*')) if p.name not in blocked]
   matches=list(filter(None,pool.map(match,pending)))
   print(key,len(pending),len(matches),flush=True)
   with path.open('a',newline='') as f:csv.writer(f).writerows(matches)
