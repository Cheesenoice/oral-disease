from pathlib import Path
from lxml import etree as E
import re,zipfile,json,hashlib
base=Path(__file__).resolve().parent
src=base.parent.parent/'output/E11_Intro_IC2IT_2027.pptx'
dst=src.with_name(src.stem+'_EN.pptx')
z=zipfile.ZipFile(src)
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
def get(i,notes=False):
 return E.fromstring(z.read(('ppt/notesSlides/notesSlide' if notes else 'ppt/slides/slide')+str(i)+'.xml'))
def strings(t):return [x.text for x in t.findall('.//a:t',ns) if x.text]
if __name__=='__main__':
 seen={}
 for i in range(1,93):
  for x in strings(get(i)):
   if re.search('[a-zA-ZÀ-ỹ]',x) and x not in seen:seen[x]=i
 (base/'original.json').write_text(json.dumps(seen,ensure_ascii=False),encoding='utf8')
 for i in range(1,93): print(i,'|'.join(str(j)+':'+x for j,x in enumerate(seen) if seen[x]==i))
 print('charts',[(x,len(z.read(x))) for x in z.namelist() if re.search('charts/chart.*xml$',x)])
 print('notes',sum(len(''.join(strings(get(i,True)))) for i in range(1,93)))
