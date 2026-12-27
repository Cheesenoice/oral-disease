import zipfile,json,glob,io,csv,hashlib
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
p=Path('data/pilot/spacing_iop_geometry_top24')
a=Image.open(p/'images/IOP_Center_909.png').convert('RGB')
b=a.copy()
ts={t['FDI_NUM']:t for t in json.load(open(glob.glob('data/pilot/*200/candidate_json/*909.json')[0]))['teeth']}
pts=[]
for k,c in [('11','#00e7dd'),('21','#ffba21')]:
 t=ts[k];q=list(map(tuple,t['contour']));pts+=q
 assert t['contour_count']==1
 m=Image.new('L',a.size);ImageDraw.Draw(m).polygon(q,125)
 b.paste(c,(0,0,*a.size),m)
 d=ImageDraw.Draw(b);d.line(q+[q[0]],c,width=6);d.text((t['centroid_x'],t['centroid_y']),k,'white',ImageFont.truetype('arialbd.ttf',55),anchor='mm',stroke_width=3,stroke_fill='black')
x,y=zip(*pts);cx=(max(x)+min(x))//2;cy=(max(y)+min(y))//2;w=int((max(x)-min(x))*.83);h=w*3//4;box=(cx-w,cy-h,cx+w,cy+h)
z=zipfile.ZipFile(glob.glob('data/raw/alignment/*zip')[0]);f=next(x for x in z.namelist() if x.startswith('valid/labels/') and z.read(x).startswith(b'6 ') and len(z.read(x).splitlines())==1)
raw=z.read(f.replace('labels','images')[:-3]+'jpg')
print(z.read(f),[r['sample_id'] for r in csv.DictReader(open('data/manifests/alignment_visible_v2_manifest.csv')) if r['image_sha256']==hashlib.sha256(raw).hexdigest()])
im=Image.open(io.BytesIO(raw)).convert('RGB');W,H=im.size
_,x,y,w,h=map(float,z.read(f).split());x*=W;y*=H;w*=W;h*=H
u=max(100,round(max(w*3,h*1.35)));v=u*3//4;x0=max(0,min(W-2*u,round(x-u)));y0=max(0,min(H-2*v,round(y-v)))
rect=(x0,y0,x0+2*u,y0+2*v);draw=im.copy();ImageDraw.Draw(draw).rectangle((x-w/2,y-h/2,x+w/2,y+h/2),outline='#59ff50',width=2)
s=Image.new('RGB',(1230,1070),'#f3f8f7');d=ImageDraw.Draw(s)
for i,(pic,label) in enumerate(zip([a.crop(box),b.crop(box),im.crop(rect),draw.crop(rect)],['IOP-Compass   /   Original photo','Masks for teeth 11 and 21','Dental v1   /   Original photo','Spacing box   /   gap_or_spacing'])):
 l=20+i%2*605;t=i//2*520;d.text((l,t+18),label,'#103934',ImageFont.truetype('arialbd.ttf',28));s.paste(pic.resize((585,439)),(l,t+65))
d.text((20,1032),'Source: IOP-Compass · IOP_Center_909    |    Dental v1 · Okasha / Roboflow · CC BY 4.0    |    Crops and overlays', '#254c49',ImageFont.truetype('arial.ttf',20))
s.save(Path(__file__).with_name('iop_en.png'))
