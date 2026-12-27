from original import *
import io
keys=list(json.loads((base/'original.json').read_text(encoding='utf8')))
assert hashlib.sha256(src.read_bytes()).hexdigest()=='be450e5517f632b3dd4a7d1c714406d0710081f0cddce6dc8a92a6eb02b88805'
tr={'Mô hình cơ sở':'Baseline','Mô hình nhóm chọn':'Selected model'}
for line in (base/'en.txt').read_text(encoding='utf-8-sig').splitlines():
 n,items=line.split(' ',1)
 for j,s in enumerate(items.split('|')):tr[keys[int(n)+j]]=s
notes={int(n):s for n,s in (line.split(' ',1) for line in (base/'notes.txt').read_text(encoding='utf-8-sig').splitlines())}
def xml(t):return E.tostring(t,encoding='UTF-8',xml_declaration=True,standalone=True)
def convert(x,i):
 if i==4 and x=='YOLO':return 'YOLO models'
 if i==5 and x=='Hai mô hình':return 'Two'
 if i==5 and x=='YOLO':return 'YOLO models'
 if i==81 and x=='33 đoạn':return '33 passages'
 if i==9 and x=='trong kho':return '33 passages'
 if i==81 and x=='trong kho':return 'in the library'
 if i==7 and x=='trên máy':return 'on the device'
 if i==79 and x=='sâu răng':return 'Caries'
 if x in tr:return tr[x]
 if re.search('[A-Za-z]',x):return x
 return re.sub(r'(?<=\d)[.,](?=\d)',lambda m:',' if m[0]=='.' else '.',x)
def localized(t,i):
 for a in t.findall('.//a:t',ns):
  if a.text:a.text=convert(a.text,i)
 for a in t.iter():
  if 'lang' in a.attrib:a.set('lang','en-US')
  for k in ('name','descr','title'):
   if k in a.attrib and a.get(k) in tr:a.set(k,tr[a.get(k)])
 return xml(t)
def note(t,i):
 if not strings(t):return xml(t)
 refs=[]
 for x in strings(t):
  if x.startswith(('Huỳnh Hữu Trí','Nguyễn Việt Anh','Đinh Trí Tài')) and len(x)<20:continue
  if any(q in x for q in ['https://','.md','.py','.csv','.json','.ipynb','.png','.jpg','.pdf','.pt','.ts','DentalSelfie RAG 88']) and len(x)<250:
   if x.startswith('Bản thảo'):x='Spacing_IC2IT.pdf, introduction, methods and Table 2. Conference call for papers.'
   if ' — https' in x:x=tr.get(x.split(' — ')[0],x.split(' — ')[0])+' — '+x.split(' — ')[1]
   x=x.replace(' và ',' and ').replace('trang ','page ')
   if not re.search('[À-ỹ]',x):refs.append(x)
 if i==60:refs.append('report/figure/IOP_Dental_compare.png')
 for s in t.findall('.//p:sp',ns):
  ph=s.find('.//p:ph',ns)
  if ph is None or ph.get('type')!='body':continue
  b=s.find('p:txBody',ns)
  for par in b.findall('a:p',ns):b.remove(par)
  for line in [notes[i]]+(['Sources']+refs if refs else []):
   p=E.SubElement(b,'{'+ns['a']+'}p');r=E.SubElement(p,'{'+ns['a']+'}r');E.SubElement(r,'{'+ns['a']+'}t').text=line
 assert notes[i] in strings(t),i
 return xml(t)
def chart(raw):
 t=E.fromstring(raw)
 for a in t.iter():
  if a.text in tr:a.text=tr[a.text]
 return xml(t)
def workbook(raw):
 buf=io.BytesIO()
 with zipfile.ZipFile(io.BytesIO(raw)) as book, zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as wb:
  for n in book.namelist():
   b=book.read(n)
   wb.writestr(n,chart(b) if n.endswith('.xml') else b)
 return buf.getvalue()
tmp=base/'temp.pptx'
with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as out:
 for n in z.namelist():
  b=z.read(n)
  m=re.match(r'ppt/(slides/slide|notesSlides/notesSlide)(\d+)\.xml$',n)
  if m:
   i=int(m[2]);b=(note if 'notes' in n else localized)(E.fromstring(b),i)
  elif n=='ppt/media/image61.png':b=(base/'iop_en.png').read_bytes()
  elif n.startswith('ppt/charts/chart') and n.endswith('.xml'):b=chart(b)
  elif n.endswith('.xlsx'):b=workbook(b)
  out.writestr(n,b)
tmp.replace(dst)
print(dst)
