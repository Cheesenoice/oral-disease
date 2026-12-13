"""Prepare an image-level MIO classifier experiment with grouped splits."""
from pathlib import Path
import hashlib, io, json, zipfile
import cv2, numpy as np, pandas as pd, nbformat
from PIL import Image, ImageOps
ROOT=Path(__file__).resolve().parents[2]
R=ROOT/'docs/reports/gingivitis_mio'; R.mkdir(parents=True,exist_ok=True)
healthy=pd.read_csv(R/'healthy_manifest.csv')
assert hashlib.sha256((R/'healthy_manifest.csv').read_bytes()).hexdigest()=='2a83809e7d5a0fc2754d77a9fb6732c67737c14ce8f4ba9376c9937105e3f5f6'
def phash(image):
    a=np.asarray(ImageOps.grayscale(image).resize((32,32)),dtype=np.float32)
    b=cv2.dct(a)[:8,:8].flatten()[1:]
    return b>np.median(b)
rows=[]
for label,archive,md5 in [('healthy','SANO.zip','bf581c25aa846037b0cac4673de9df90'),('gingivitis','GINGIVITIS.zip','db12175001086a685a5aa1579c82b961')]:
    p=ROOT/'data/raw/gingivitis_mio'/archive
    assert hashlib.md5(p.read_bytes()).hexdigest()==md5
    with zipfile.ZipFile(p) as z:
        for name in sorted(n for n in z.namelist() if n.lower().endswith(('.jpg','.jpeg','.png'))):
            raw=z.read(name)
            with Image.open(io.BytesIO(raw)) as im:
                im=ImageOps.exif_transpose(im).convert('RGB'); hashes=[phash(im),phash(ImageOps.mirror(im))]
            rows.append(dict(label=label,source=name,sha256=hashlib.sha256(raw).hexdigest(),hashes=hashes))
parents=list(range(len(rows)))
def find(i):
    while parents[i]!=i:
        parents[i]=parents[parents[i]]; i=parents[i]
    return i
def union(i,j): parents[find(i)]=find(j)
for i,a in enumerate(rows):
    for j in range(i+1,len(rows)):
        b=rows[j]
        if a['sha256']==b['sha256'] or min(int(np.count_nonzero(a['hashes'][0]!=h)) for h in b['hashes'])<=2: union(i,j)
bygroup={}
for i,row in enumerate(rows): bygroup.setdefault(find(i),[]).append(i)
# Retain the previous healthy holdout; quarantine groups with cross-label conflicts or links to both healthy partitions.
hmap=healthy.set_index('source')
positive_groups=[]
for group,ids in bygroup.items():
    labels={rows[i]['label'] for i in ids}
    hs={str(hmap.loc[rows[i]['source'],'split']) for i in ids if rows[i]['label']=='healthy'}
    if len(labels)>1 or len(hs)>1:
        for i in ids: rows[i]['split']='quarantine'
    elif labels=={'healthy'}:
        for i in ids: rows[i]['split']='valid' if 'eval' in hs else 'train'
    else: positive_groups.append(group)
rng=np.random.default_rng(42); rng.shuffle(positive_groups)
valid=set(positive_groups[:max(1,round(.2*len(positive_groups)))])
for group in positive_groups:
    for i in bygroup[group]: rows[i]['split']='valid' if group in valid else 'train'
for i,row in enumerate(rows): row['group']=find(i); del row['hashes']
f=pd.DataFrame(rows); assert set(f[f.split=='train'].group).isdisjoint(f[f.split=='valid'].group)
manifest=f.to_csv(index=False).encode(); (R/'classifier_manifest.csv').write_bytes(manifest)
counts=f.groupby(['split','label']).agg(images=('source','size'),groups=('group','nunique')).to_dict('index')
print('Counts:',counts,'manifest SHA256:',hashlib.sha256(manifest).hexdigest())
sha=hashlib.sha256(manifest).hexdigest(); payload=manifest.decode()
md=nbformat.v4.new_markdown_cell; code=nbformat.v4.new_code_cell
nb=nbformat.v4.new_notebook(); nb.cells=[
md('''# 15.8 MIO image-level gingivitis classifier\n\nThe baseline detector flags all 47 healthy MIO images; healthy-negative training then flags only 1/313 or 13/313 image-level gingivitis photos. This experiment tests a separate image-level classifier trained on both classes from the same source. Image labels do not establish lesion boxes, and the evaluation was previously explored with other detectors. Group independence is approximate; patient independence is unknown. This is an exploratory classification benchmark, not clinical validation.'''),
code('%pip install -q ultralytics==8.3.228'),
md('## 1. Verify source manifest and privacy\nThe frozen manifest records original image hashes, approximate duplicate groups and split assignments. Source images remain in temporary storage and are not saved as notebook output.'),
code(f'''from pathlib import Path\nimport hashlib, io, json, zipfile, requests\nimport pandas as pd\nfrom PIL import Image, ImageOps\nfrom IPython.display import display\nmanifest={payload!r}\nassert hashlib.sha256(manifest.encode()).hexdigest()=='{sha}'\nframe=pd.read_csv(io.StringIO(manifest))\ndisplay(frame.groupby(['split','label']).agg(images=('source','size'), groups=('group','nunique')))\nassert set(frame[frame.split=='train'].group).isdisjoint(frame[frame.split=='valid'].group)'''),
md('## 2. Download source archives and verify images\nEach image is checked against the frozen hash before being converted into a temporary classification dataset. Ambiguous groups are quarantined.'),
code('''root=Path('/tmp/mio_classifier'); root.mkdir(parents=True,exist_ok=True)\nsources={'healthy':('SANO.zip','bf581c25aa846037b0cac4673de9df90'),'gingivitis':('GINGIVITIS.zip','db12175001086a685a5aa1579c82b961')}\nfor label,(filename,expected) in sources.items():\n    path=Path('/tmp')/filename\n    with requests.get('https://zenodo.org/records/22047269/files/'+filename+'?download=1',stream=True,timeout=(30,120)) as response:\n        response.raise_for_status()\n        with path.open('wb') as out:\n            for chunk in response.iter_content(1048576):\n                if chunk: out.write(chunk)\n    assert hashlib.md5(path.read_bytes()).hexdigest()==expected\n    with zipfile.ZipFile(path) as archive:\n        for row in frame[(frame.label==label)&(frame.split!='quarantine')].itertuples():\n            raw=archive.read(row.source); assert hashlib.sha256(raw).hexdigest()==row.sha256\n            folder=root/row.split/label; folder.mkdir(parents=True,exist_ok=True)\n            image=ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')\n            image.save(folder/(str(row.Index)+'_'+row.sha256[:16]+'.jpg'),quality=95)\nprint('Images prepared in temporary storage:',len(list(root.rglob('*.jpg'))))'''),
md('## 3. Train an ImageNet-pretrained mobile-size classifier\nYOLOv8n-cls learns image-level healthy versus gingivitis cues. Validation uses separate perceptual groups. No region annotations are inferred from these image labels.'),
code('''from ultralytics import YOLO\nimport torch\nprint('GPU:',torch.cuda.get_device_name(0))\nmodel=YOLO('yolov8n-cls.pt')\nmodel.train(data=str(root),epochs=60,imgsz=224,batch=32,workers=2,device=0,patience=15,seed=42,project='/kaggle/working/runs',name='mio_cls',plots=False,verbose=True)'''),
md('## 4. Evaluate image and group-level results\nReport the confusion matrix and macro-F1 on the frozen image-level validation. A group is correct when the majority image prediction is correct. These are exploratory outcomes on a small source-specific set, not a verified phone or patient-level result.'),
code('''import numpy as np\nfrom sklearn.metrics import confusion_matrix, classification_report, f1_score\ncheckpoint=Path('/kaggle/working/runs/mio_cls/weights/best.pt'); assert checkpoint.exists()\nmodel=YOLO(str(checkpoint)); rows=[]\nfor row in frame[frame.split=='valid'].itertuples():\n    path=root/row.split/row.label/(str(row.Index)+'_'+row.sha256[:16]+'.jpg')\n    prediction=model.predict(str(path),imgsz=224,device=0,verbose=False)[0]\n    label=prediction.names[int(prediction.probs.top1)]\n    rows.append({'group':int(row.group),'truth':row.label,'prediction':label})\nresults=pd.DataFrame(rows); display(pd.crosstab(results.truth,results.prediction))\nprint(classification_report(results.truth,results.prediction,zero_division=0))\ngroups=results.groupby('group').agg(truth=('truth','first'),prediction=('prediction',lambda x:x.value_counts().index[0]))\nsummary={'experiment':'mio_image_classifier','manifest_sha256':hashlib.sha256(manifest.encode()).hexdigest(),'checkpoint_sha256':hashlib.sha256(checkpoint.read_bytes()).hexdigest(),'images':len(results),'groups':len(groups),'image_macro_f1':f1_score(results.truth,results.prediction,average='macro',zero_division=0),'group_macro_f1':f1_score(groups.truth,groups.prediction,average='macro',zero_division=0),'image_confusion':pd.crosstab(results.truth,results.prediction).to_dict()}\nprint(json.dumps(summary,indent=2)); Path('/kaggle/working/summary.json').write_text(json.dumps(summary,indent=2)); results.to_csv('/kaggle/working/image_predictions.csv',index=False)''')]
nb.metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}}
name='15_8_mio_image_classifier.ipynb'; folder=ROOT/'.venv/work/kaggle/gum_mio_classifier';folder.mkdir(parents=True,exist_ok=True)
nbformat.write(nb,ROOT/'notebooks/gingivitis'/name);nbformat.write(nb,folder/name)
meta={'id':'trihuynhviprovcl/ds-mio-gingivitis-classifier','title':'DS MIO Gingivitis Image Classifier','code_file':name,'language':'python','kernel_type':'notebook','is_private':False,'enable_gpu':True,'enable_internet':True,'machine_shape':'NvidiaTeslaT4','dataset_sources':[],'competition_sources':[],'kernel_sources':[]}
(folder/'kernel-metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
