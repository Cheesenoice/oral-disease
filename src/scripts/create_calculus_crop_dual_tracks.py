from pathlib import Path
import json,hashlib,nbformat,pandas as pd
root=Path.cwd(); report=root/'docs/reports/calculus_grouped'
frames=[pd.read_csv(report/f'full_val_vs_crop_train_part{i}.csv') for i in range(4)]
df=pd.concat(frames,ignore_index=True); assert len(df)==239 and df['name'].nunique()==239
blocked=set(df.loc[df.best_inliers>=8,'group']); keep=df[~df.group.isin(blocked)]
selection={'method':'SIFT/RANSAC 8-inlier candidate, exclude full validation visual group; original and horizontal flip; potential false positives and missed duplicates','full_val_blocked_groups':sorted(blocked),'full_val_retained':len(keep),'full_val_retained_groups':int(keep.group.nunique()),'full_val_excluded':239-len(keep),'crop_train_count':156,'crop_val_count':127,'source_test_used':False}
(report/'crop_train_hard_val_selection.json').write_text(json.dumps(selection,indent=2),encoding='utf8');print(selection)
for num,arch,version,base in [('14_41','yolo11m','8.3.228','14_39_calculus_dual_validation_yolo11s.ipynb'),('14_42','yolo26s','8.4.183','14_40_calculus_dual_validation_yolo26s.ipynb')]:
 n=nbformat.read(root/'notebooks/calculus'/base,as_version=4)
 for c in n.cells:
  s=c.source
  s=s.replace('14.39','14.41').replace('14.40','14.42').replace('yolo11s',arch).replace('ultralytics==8.3.228','ultralytics=='+version)
  s=s.replace('full-image oral photographs (239 images)','full-image oral photographs (screened subset of the original 239 images)')
  s=s.replace('Both cohorts were fixed before this experiment','Both cohorts were fixed before this experiment using source-domain and overlap screening criteria')
  s=s.replace('The training data are screened against both validations using approximate SIFT matching and groups','The crop training source is screened against the hard validation using approximate SIFT matching and visual groups')
  if c.cell_type=='code' and 'selection_payload=' in s:
   start=s.index('selection_payload=');end=s.index('\nfull_manifest=',start)
   payload=(report/'crop_train_hard_val_selection.json').read_text(encoding='utf8')
   s=s[:start]+f"selection_payload={payload!r}\nassert hashlib.sha256(full_payload.encode()).hexdigest()=='831e8768df7ed11d7608b008297380a2014be4a1badeb56c21a1d0f70e828a50'\nassert hashlib.sha256(selection_payload.encode()).hexdigest()=='{hashlib.sha256(payload.encode()).hexdigest()}'"+s[end:]
   s=s.replace("print('Selected training: full',selection['full_train_retained'],'crop',selection['crop_train_retained'])","print('Selection:',selection)")
  if c.cell_type=='markdown' and 'Retain only full training' in s:
   s='## 3. Stage the source training set and both validations\nUse all 156 crop-domain training images and the fixed 127 crop-domain validation images. Exclude full-image validation groups with possible overlap against crop training based on SIFT screening; this may remove unrelated images and may miss duplicates. Verify image and label hashes.'
  if c.cell_type=='code' and "blocked=set(selection['full_train_blocked_groups'])" in s:
   s=s.replace("blocked=set(selection['full_train_blocked_groups']);safe_crop=set(selection['crop_train_sha256']);", "blocked=set(selection['full_val_blocked_groups']);")
   a=s.index("    if row['split']=='train' and row['group'] not in blocked:"); b=s.index("    original=",a)
   s=s[:a]+"    if row['split']=='val' and row['group'] not in blocked:split='hard';counts['full_val']+=1\n    else:continue\n"+s[b:]
   s=s.replace("if row.split=='train' and row.image_sha256 in safe_crop:","if row.split=='train':")
   s=s.replace("{'full_train':97,'crop_train':30,'full_val':239,'crop_val':127}",f"{{'full_train':0,'crop_train':156,'full_val':{len(keep)},'crop_val':127}}")
  s=s.replace('The training set is deliberately small after conservative screening.','The training set consists of the original crop-domain training split.')
  c.source=s
 n.cells[0].source=n.cells[0].source.replace('yolo26s',arch)
 name=f'{num}_calculus_crop_dual_validation_{arch}.ipynb';stage=root/f'.venv/work/kaggle/calculus_crop_dual_{arch}';stage.mkdir(parents=True,exist_ok=True)
 nbformat.validate(n)
 for c in n.cells:
  if c.cell_type=='code' and not c.source.startswith('%'):compile(c.source,'notebook','exec')
 nbformat.write(n,root/'notebooks/calculus'/name);nbformat.write(n,stage/name)
 meta={'id':f'trihuynhviprovcl/ds-crop-dual-{arch}','title':f'DS Crop Dual {arch.upper()}','code_file':name,'language':'python','kernel_type':'notebook','is_private':True,'enable_gpu':True,'enable_internet':True,'machine_shape':'NvidiaTeslaT4','dataset_sources':['singh868/multi-class-oral-disease-detection-dataset/1','trihuynhviprovcl/ds-calculus-crop-benchmark/1'],'competition_sources':[],'kernel_sources':[]}
 (stage/'kernel-metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf8');print(name)
