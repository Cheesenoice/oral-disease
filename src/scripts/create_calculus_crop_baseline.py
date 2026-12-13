"""Create a close-up source-specific calculus pilot detector."""
from pathlib import Path
import hashlib
import json
import nbformat

root=Path(__file__).resolve().parents[2]
source=root/'notebooks/alignment/16_27_teeth_gap_yolo11s_baseline.ipynb'
notebook=nbformat.read(source,4)
manifest=(root/'docs/reports/calculus_oralhygiene_benchmark/screened_manifest.csv').read_bytes()
digest=hashlib.sha256(manifest).hexdigest()
old='9c413bc2f2e811c22fb3e31f46f7ce584840fca75c5d6b99372ce17f1cb94036'
notebook.cells[0].source='''# 14.22 - Close-up calculus source-specific detector

Fine-tune a detector on a grouped positive-only close-up benchmark. Validation contains 127 augmented images from 12 visual groups; the source reports calculus boxes on close crops. Treat the result as an exploratory crop-level metric, distinct from the original 239 full-image validation and from phone-image performance. Patient identities are unverified. Source test bytes were previously read during ZIP integrity checking but are excluded from this experiment.'''
notebook.cells[3].source='## 2. Verify grouped crop data\nCheck the frozen manifest, image counts and absent source test directory.'
notebook.cells[4].source=(notebook.cells[4].source.replace(old,digest)
    .replace('teeth_gap_grouped.zip','calculus_crop_benchmark.zip')
    .replace("Path('/tmp/teeth_gap_v1')","Path('/tmp/calculus_crop_benchmark')")
    .replace("summary['source_test_opened'] is False", "summary['source_test_used'] is False")
    .replace("[('train',119),('valid',22)]", "[('train',156),('valid',127)]"))
notebook.cells[5].source='## 3. Inspect close-up source labels\nVerify original image and label checksums and display sample calculus boxes.'
notebook.cells[7].source='## 4. Train YOLO11s on close-up crops\nUse COCO initialization, 640 px inputs and an epoch-boundary guard. Validation examples are grouped separately.'
notebook.cells[8].source=(notebook.cells[8].source.replace('teeth_gap_data.yaml','calculus_crop_data.yaml')
    .replace('  0: spacing','  0: calculus').replace("name='teeth_gap_yolo11s'","name='calculus_crop_yolo11s'"))
notebook.cells[9].source='## 5. Re-evaluate the best checkpoint\nReport crop-domain metrics with the number of independent visual groups and source limitations.'
notebook.cells[10].source=(notebook.cells[10].source.replace('runs/teeth_gap_yolo11s','runs/calculus_crop_yolo11s')
    .replace("model='yolo11s'","model='yolo11s-calculus-crops'")
    .replace('validation_images=22, validation_boxes=35','validation_images=127, validation_boxes=127, validation_groups=12'))
notebook.cells.extend([
    nbformat.v4.new_markdown_cell('''## 6. Inspect detection recall by visual group
At confidence 0.25 and IoU 0.5, match each image's single annotated box to a prediction. Summarize recall by visual group to make repeated validation views visible. These are localization diagnostics rather than independent patient-level accuracy.'''),
    nbformat.v4.new_code_cell('''import numpy as np
detector=YOLO(str(best))
group_rows=[]
for row in frame[frame.split=='valid'].itertuples():
    path=data_root/'valid/images'/row.output_image
    label=data_root/'valid/labels'/(Path(row.output_image).stem+'.txt')
    with Image.open(path) as im: width,height=im.size
    values=label.read_text().strip().split(); assert len(values)==5
    _,cx,cy,w,h=map(float,values)
    truth=np.array([(cx-w/2)*width,(cy-h/2)*height,(cx+w/2)*width,(cy+h/2)*height])
    prediction=detector.predict(source=str(path),imgsz=640,device=0,conf=.25,verbose=False)[0]
    found=False
    for box in prediction.boxes.xyxy.cpu().numpy():
        intersection=np.maximum(0,np.minimum(box[2:],truth[2:])-np.maximum(box[:2],truth[:2])).prod()
        union=np.maximum(0,box[2:]-box[:2]).prod()+np.maximum(0,truth[2:]-truth[:2]).prod()-intersection
        if union and intersection/union>=.5: found=True; break
    group_rows.append(dict(group=row.group,found=found))
groups=pd.DataFrame(group_rows).groupby('group').agg(images=('found','size'),matched=('found','sum'))
groups['recall']=groups.matched/groups.images
display(groups.sort_values('recall'))
groups.to_csv('/kaggle/working/group_recall.csv')
print('Groups:',len(groups),'mean group recall:',float(groups.recall.mean()))''')])
name='14_22_calculus_crop_yolo11s.ipynb'
stage=root/'.venv/work/kaggle/calculus_crop_baseline';stage.mkdir(parents=True,exist_ok=True)
nbformat.write(notebook,root/'notebooks/calculus'/name);nbformat.write(notebook,stage/name)
metadata=dict(id='trihuynhviprovcl/ds-calculus-crop-yolo11s',title='DS Calculus Crop YOLO11s',code_file=name,
    language='python',kernel_type='notebook',is_private=False,enable_gpu=True,enable_internet=True,machine_shape='NvidiaTeslaT4',
    dataset_sources=['trihuynhviprovcl/ds-calculus-crop-benchmark/1'],competition_sources=[],kernel_sources=[])
(stage/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
print(name,digest)
