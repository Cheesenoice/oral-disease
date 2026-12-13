"""Package and create fresh/continued training from screened additional sources."""
from pathlib import Path
import hashlib,json,zipfile,nbformat
root=Path.cwd(); data=root/'data/processed/calculus_additional_sources_v1';payload=(data/'manifest.json').read_bytes();manifest=json.loads(payload);count=manifest['train_images'];assert count>0
stage=root/'.venv/work/kaggle/calculus_additional_dataset';stage.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(stage/'calculus_additional_sources.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
 for p in sorted(data.rglob('*')):
  if p.is_file(): z.write(p,p.relative_to(data).as_posix())
meta={'title':'DentalSelfie Screened Additional Calculus Sources','id':'trihuynhviprovcl/ds-additional-calculus-positives','licenses':[{'name':'CC-BY-4.0'}],'subtitle':'Positive-only research images with provenance and validation screening','description':'Derived from Roboflow GigiKita discloration-and-6-cases-yaubs v1 and dental-app v8, source exports declare CC BY 4.0. Source train and valid positive calculus images only; source test members excluded, while archive SHA-256 read compressed ZIP bytes. Whole source-name groups flagged by SIFT/flip vs frozen validation were excluded. Per-image provenance and archive hashes in manifest. Image labels may be incomplete and patient independence is not established.'}
(stage/'dataset-metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
base=nbformat.read(root/'notebooks/calculus/14_20_calculus_oralhygiene_mixed.ipynb',4)
for variant in ['mixed','continued']:
 n=nbformat.from_dict(base);num='14_26' if variant=='mixed' else '14_27'
 n.cells[0].source=f'''# {num.replace('_','.')} - Additional calculus sources: {variant}\n\nAdd {count} screened class-0 positive images from public source train/valid exports to the original 350 training images; source test members are excluded, although archive SHA-256 read compressed ZIP bytes. Whole source-name groups matching frozen validation by SIFT/flip were removed; the method does not guarantee independence or correct source annotations. Compare COCO initialization with continuation from the previous grouped-calculus checkpoint. The fixed 239-image positive-only validation was used repeatedly for model selection.'''
 n.cells[7].source='## 4. Verify additional calculus-positive sources\nCheck the frozen manifest and each image/label SHA-256 before mixing. Polygon rows were converted to enclosing bounding boxes in the data notebook; invalid geometry was quarantined.'
 n.cells[8].source=(n.cells[8].source.replace('b590dc294bd0a6ca0e62b3d8fb07bc3bc43ad730542906014c99cbc6a1ef6fcd',hashlib.sha256(payload).hexdigest()).replace('screened_calculus.zip','calculus_additional_sources.zip').replace("addon_manifest['train_images'] == 66 and addon_manifest['source_names'] == 19",f"addon_manifest['train_images'] == {count} and addon_manifest['source_test_opened_in_this_stage'] is False").replace("print('Verified 66 external positive crops from 19 source-name groups')",f"print('Verified {count} screened source-positive images')").replace("groupby('source_split').size()","groupby(['source','source_split']).size()"))
 n.cells[11].source=f'## 5. Combine positive sources for training\nAdd {count} screened source-positive images to the 350 original training images, retaining the exact validation. Source annotation completeness and patient independence are unverified.'
 n.cells[12].source=n.cells[12].source.replace('== 416',f'== {350+count}')
 n.cells[13].source=n.cells[13].source.replace('calculus_oralhygiene_mixed',f'calculus_additional_{variant}')
 if variant=='continued':
  n.cells[13].source=n.cells[13].source.replace("model = YOLO('yolo11s.pt')", "weights=[p for p in Path('/kaggle/input').rglob('calculus_y11_a.pt') if hashlib.sha256(p.read_bytes()).hexdigest()=='cb6bfc182835e011250a5aed8052b0b2abdd5fb2996037e2c5410ff43dcc62c5']\nassert len(weights)==1,weights\nmodel=YOLO(str(weights[0]))")
 n.cells[15].source=n.cells[15].source.replace('calculus_oralhygiene_mixed',f'calculus_additional_{variant}').replace('yolo11s-oralhygiene-mixed',f'yolo11s-additional-{variant}')
 name=f'{num}_calculus_additional_{variant}.ipynb';folder=root/f'.venv/work/kaggle/calculus_additional_{variant}';folder.mkdir(parents=True,exist_ok=True)
 nbformat.validate(n)
 for c in n.cells:
  if c.cell_type=='code' and not c.source.startswith('%'):compile(c.source,'notebook','exec')
 nbformat.write(n,root/'notebooks/calculus'/name);nbformat.write(n,folder/name)
 km={'id':f'trihuynhviprovcl/ds-calculus-additional-{variant}','title':f'DS Calculus Additional {variant.title()}','code_file':name,'language':'python','kernel_type':'notebook','is_private':False,'enable_gpu':True,'enable_internet':True,'machine_shape':'NvidiaTeslaT4','dataset_sources':['singh868/multi-class-oral-disease-detection-dataset/1','trihuynhviprovcl/ds-additional-calculus-positives/1']+(['trihuynhviprovcl/ds-ensemble-research-checkpoints/1'] if variant=='continued' else []),'competition_sources':[],'kernel_sources':[]}
 (folder/'kernel-metadata.json').write_text(json.dumps(km,indent=2),encoding='utf-8');print(name)
print('Packaged',count,'manifest SHA256',hashlib.sha256(payload).hexdigest())
