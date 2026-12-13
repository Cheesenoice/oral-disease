from pathlib import Path
import json,nbformat
root=Path.cwd()
for num,arch,oldnum in [('14_37','yolo11s','14_35'),('14_38','yolo26s','14_36')]:
 n=nbformat.read(root/'notebooks/calculus'/f'{oldnum}_calculus_source_{arch}.ipynb',4)
 n.cells[0].source=f'''# {num.replace('_','.')} - Bounded source-specific calculus benchmark: {arch}\n\nFor a fast, explicitly scoped benchmark, select source filenames beginning with `calculus` from the public Faizan mirror's train/valid subsets. Before inspecting any model outputs, choose at most 600 source-name families by a deterministic SHA256 ordering, validate their actual class-0 labels, and group family/exact bytes/flip-aware perceptual hashes before train/validation split. This name-based subset is not a representative sample of all oral photos, labels are positive-only, and patient independence is unknown. Source test is not opened. Initialize from COCO rather than earlier project weights. This benchmark and its metrics are separate from the old full-image validation.'''
 n.cells[4].source='''## 2. Select and validate a bounded source subset\nRead only source train and valid filenames beginning with `calculus`. Deterministically select up to 600 filename families before loading labels or model predictions; retain only explicit class-0 calculus annotations. Quarantine malformed geometry. Source test is untouched.'''
 s=n.cells[5].source
 s=s.replace("records=[];quarantine=[]\nfor split in ['train','valid']:","""# Fix the eligible image families before reading labels or predictions.\ncandidate_labels=[]\nfor split in ['train','valid']:\n    candidate_labels.extend((split,p) for p in (source/split/'labels').glob('*.txt') if p.stem.lower().startswith('calculus'))\nall_families=sorted({p.stem.split('.rf.')[0] for _,p in candidate_labels})\nselected_families=set(sorted(all_families,key=lambda f:hashlib.sha256(('42:'+f).encode()).hexdigest())[:600])\nprint('Eligible filename families:',len(all_families),'selected:',len(selected_families),'candidate files:',len(candidate_labels),flush=True)\nassert len(selected_families)>=20\nrecords=[];quarantine=[];visited=0\nfor split in ['train','valid']:""")
 s=s.replace("    for label in sorted((source/split/'labels').glob('*.txt')):\n        try:","""    selected_labels=sorted(p for split_name,p in candidate_labels if split_name==split and p.stem.split('.rf.')[0] in selected_families)\n    for label in selected_labels:\n        visited+=1\n        if visited%100==0:print('Read candidate labels:',visited,'/',len(selected_labels),flush=True)\n        try:""")
 assert 'selected_families' in s and 'Read candidate labels:' in s
 n.cells[5].source=s
 n.cells[12].source=f'''## 6. Train {arch} with bounded checkpoints\nThe 600-family cap limits both preparation and training. Use one T4, 60 epochs maximum, early stopping, periodic checkpoint saves, and a five-hour epoch-boundary guard.'''
 n.cells[15].source=n.cells[15].source.replace("'source_test_opened':False,", "'source_test_opened':False,'source_subset':'calculus filename prefix and up to 600 preselected families','eligible_families':len(all_families),'selected_families':len(selected_families),")
 n.cells[13].source=n.cells[13].source.replace(f"calculus_source_{arch}",f"calculus_focused_{arch}")
 n.cells[15].source=n.cells[15].source.replace(f"calculus_source_{arch}",f"calculus_focused_{arch}")
 name=f'{num}_calculus_focused_{arch}.ipynb';stage=root/f'.venv/work/kaggle/calculus_focused_{arch}';stage.mkdir(parents=True,exist_ok=True);nbformat.validate(n)
 for c in n.cells:
  if c.cell_type=='code' and not c.source.startswith('%'):compile(c.source,'notebook','exec')
 nbformat.write(n,root/'notebooks/calculus'/name);nbformat.write(n,stage/name)
 meta={'id':f'trihuynhviprovcl/ds-calculus-focused-{arch}','title':f'DS Calculus Focused {arch.upper()}','code_file':name,'language':'python','kernel_type':'notebook','is_private':True,'enable_gpu':True,'enable_internet':True,'machine_shape':'NvidiaTeslaT4','dataset_sources':['faizan729/dental-cancer-and-abnormality-dataset/1'],'competition_sources':[],'kernel_sources':[]}
 (stage/'kernel-metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8');print(name)
