from pathlib import Path
import json,nbformat
root=Path.cwd();base=nbformat.read(root/'notebooks/gingivitis/15_11_gum_weak_mio.ipynb',4)
for num,variant in [('15_12','balanced'),('15_13','consensus')]:
 n=nbformat.from_dict(base)
 n.cells[0].source=f'''# {num.replace('_','.')} - Weak gingivitis detection: {variant}\n\nCompare a substantive data/weak-supervision change to notebook 15.11 on the same D2 region validation and MIO image-level validation. The {variant} approach {'oversamples MIO healthy training images fourfold to reduce the positive/negative source imbalance; copies are not new people.' if variant=='balanced' else 'retains only pseudo boxes agreed by independently initialized YOLOv8n and YOLOv8s teachers at IoU >= 0.5; agreement does not establish correct clinical localization.'} Pseudo boxes are not expert annotations. MIO has no validation boxes, patient independence is unverified, and both validations have been repeatedly used for model development.'''
 if variant=='balanced':
  n.cells[7].source+='\n\nThe next cell also oversamples healthy training images fourfold; validation images are unchanged.'
  n.cells[8].source+='''\n# Oversampling changes the training distribution, not the number of unique subjects.\nfor row in mio[(mio.label=='healthy')&(mio.split=='train')].itertuples():\n    name=f'mio_{row.Index:04d}_{row.sha256[:20]}.jpg';source_image=target/'images/train'/name;source_label=target/'labels/train'/(Path(name).stem+'.txt')\n    assert source_image.exists() and source_label.exists()\n    for repeat in range(3):\n        new=f'oversample_{repeat}_'+name\n        shutil.copyfile(source_image,target/'images/train'/new);shutil.copyfile(source_label,target/'labels/train'/(Path(new).stem+'.txt'))\ncounts['healthy_training_entries']=counts['healthy_train']*4\nprint('Healthy unique images:',counts['healthy_train'],'training entries:',counts['healthy_training_entries'])'''
 else:
  n.cells[7].source+='\n\nTwo verified teachers are used for pseudo-box agreement; neither is an expert annotation.'
  txt=n.cells[8].source;needle='teacher=YOLO(str(teacher_files[0]))';assert needle in txt
  txt=txt.replace(needle,needle+'''\nsecond_hash='dc076d918c83473894a1edbbea8dc50c2ce8f1f2775ae286ae3e50ef25fbfa0f'\nsecond_files=[p for p in Path('/kaggle/input').rglob('best.pt') if hashlib.sha256(p.read_bytes()).hexdigest()==second_hash]\nassert len(second_files)==1,second_files\nteacher2=YOLO(str(second_files[0]))''')
  old="""output=teacher.predict(image,imgsz=640,device=0,conf=.5,max_det=5,verbose=False)[0]\n                boxes=output.boxes.xywhn.cpu().numpy()\n                lines=[]\n                for x,y,w,h in boxes:\n                    if w>0 and h>0 and x-w/2>=0 and y-h/2>=0 and x+w/2<=1 and y+h/2<=1:lines.append(f'0 {x:.8f} {y:.8f} {w:.8f} {h:.8f}')"""
  new="""out1=teacher.predict(image,imgsz=640,device=0,conf=.5,max_det=5,verbose=False)[0]\n                out2=teacher2.predict(image,imgsz=640,device=0,conf=.5,max_det=5,verbose=False)[0]\n                boxes1=out1.boxes.xyxyn.cpu().numpy();boxes2=out2.boxes.xyxyn.cpu().numpy();lines=[]\n                for box in boxes1:\n                    x1,y1,x2,y2=box;area=max(0,x2-x1)*max(0,y2-y1);best_iou=0.\n                    for other in boxes2:\n                        ox1,oy1,ox2,oy2=other;intersection=max(0,min(x2,ox2)-max(x1,ox1))*max(0,min(y2,oy2)-max(y1,oy1));union=area+max(0,ox2-ox1)*max(0,oy2-oy1)-intersection\n                        if union>0:best_iou=max(best_iou,intersection/union)\n                    if best_iou>=.5 and 0<=x1<x2<=1 and 0<=y1<y2<=1:\n                        x,y,w,h=(x1+x2)/2,(y1+y2)/2,x2-x1,y2-y1;lines.append(f'0 {x:.8f} {y:.8f} {w:.8f} {h:.8f}')"""
  assert old in txt; n.cells[8].source=txt.replace(old,new)
 n.cells[9].source=f'''## 4. Train the {variant} weak-supervision variant\nUse true D2 boxes and MIO image-level labels. Pseudo boxes are training signals, not ground truth. Keep the same frozen validation cohorts.'''
 n.cells[10].source=n.cells[10].source.replace('gum_weak_mio',f'gum_weak_{variant}')
 n.cells[12].source=n.cells[12].source.replace('gum_weak_mio',f'gum_weak_{variant}')
 name=f'{num}_gum_weak_{variant}.ipynb';stage=root/f'.venv/work/kaggle/gum_weak_{variant}';stage.mkdir(parents=True,exist_ok=True)
 nbformat.validate(n)
 for c in n.cells:
  if c.cell_type=='code' and not c.source.startswith('%'): compile(c.source,'notebook','exec')
 nbformat.write(n,root/'notebooks/gingivitis'/name);nbformat.write(n,stage/name)
 sources=['trihuynhviprovcl/dentalselfie-gum-binary-v8n-20261117/4']
 if variant=='consensus': sources.append('trihuynhviprovcl/dentalselfie-gum-binary-v8s-20261117/3')
 meta={'id':f'trihuynhviprovcl/ds-gum-weak-{variant}','title':f'DS Gum Weak {variant.title()}','code_file':name,'language':'python','kernel_type':'notebook','is_private':True,'enable_gpu':True,'enable_internet':True,'machine_shape':'NvidiaTeslaT4','dataset_sources':['trihuynhviprovcl/dentalselfie-gum-binary-v1/1'],'competition_sources':[],'kernel_sources':sources}
 (stage/'kernel-metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8');print(name)
