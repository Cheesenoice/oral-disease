from pathlib import Path
import nbformat,json,hashlib
root=Path.cwd(); extra=(root/'docs/reports/calculus_grouped/dual_domain_training_selection.json').read_text(encoding='utf8');extra_hash=hashlib.sha256(extra.encode()).hexdigest()
for num,arch,base in [('14_43','yolo26s','14_42_calculus_crop_dual_validation_yolo26s.ipynb'),('14_44','yolo11s','14_41_calculus_crop_dual_validation_yolo11m.ipynb')]:
 n=nbformat.read(root/'notebooks/calculus'/base,as_version=4)
 for c in n.cells:
  s=c.source.replace('14.42','14.43').replace('14.41','14.44').replace('yolo11m',arch)
  s=s.replace('The crop training source is screened against the hard validation using approximate SIFT matching and visual groups','Crop training is screened against hard validation, and original full-image training is screened against close-up validation, using approximate SIFT matching and visual groups')
  s=s.replace('Use all 156 crop-domain training images and the fixed 127 crop-domain validation images.', 'Use all 156 crop-domain training images and 97 full-image training photos screened against the fixed 127 crop validation images.')
  s=s.replace('The training set consists of the original crop-domain training split.','The training set mixes crop-domain training images with screened full-image training photographs; annotation granularity differs between sources.')
  if c.cell_type=='code' and 'selection_payload=' in s:
   s+=f"\nfull_train_selection_payload={extra!r}\nassert hashlib.sha256(full_train_selection_payload.encode()).hexdigest()=='{extra_hash}'\nfull_train_selection=json.loads(full_train_selection_payload)"
  if c.cell_type=='code' and "blocked=set(selection['full_val_blocked_groups'])" in s:
   s=s.replace("if row['split']=='val' and row['group'] not in blocked:split='hard';counts['full_val']+=1", "if row['split']=='train' and row['group'] not in set(full_train_selection['full_train_blocked_groups']):split='train';counts['full_train']+=1\n    elif row['split']=='val' and row['group'] not in blocked:split='hard';counts['full_val']+=1")
   s=s.replace("{'full_train':0,'crop_train':156,'full_val':26,'crop_val':127}","{'full_train':97,'crop_train':156,'full_val':26,'crop_val':127}")
  if c.cell_type=='code' and "'selection_sha256':" in s:s=s.replace("'selection_sha256':","'full_train_selection_sha256':hashlib.sha256(full_train_selection_payload.encode()).hexdigest(),'selection_sha256':")
  c.source=s
 name=f'{num}_calculus_mixed_dual_validation_{arch}.ipynb';stage=root/f'.venv/work/kaggle/calculus_mixed_dual_{arch}';stage.mkdir(parents=True,exist_ok=True);nbformat.validate(n)
 for c in n.cells:
  if c.cell_type=='code' and not c.source.startswith('%'):compile(c.source,'notebook','exec')
 nbformat.write(n,root/'notebooks/calculus'/name);nbformat.write(n,stage/name)
 meta={'id':f'trihuynhviprovcl/ds-mixed-dual-{arch}','title':f'DS Mixed Dual {arch.upper()}','code_file':name,'language':'python','kernel_type':'notebook','is_private':True,'enable_gpu':True,'enable_internet':True,'machine_shape':'NvidiaTeslaT4','dataset_sources':['singh868/multi-class-oral-disease-detection-dataset/1','trihuynhviprovcl/ds-calculus-crop-benchmark/1'],'competition_sources':[],'kernel_sources':[]};(stage/'kernel-metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf8');print(name)

