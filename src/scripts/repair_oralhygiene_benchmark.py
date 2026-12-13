"""Remove train groups flagged against the fixed crop benchmark validation."""
from pathlib import Path
import hashlib
import json
import shutil
import pandas as pd

root=Path(__file__).resolve().parents[2]
report=root/'docs/reports/calculus_oralhygiene_benchmark'
source=root/'data/processed/calculus_oralhygiene_benchmark_v2'
target=root/'data/processed/calculus_oralhygiene_benchmark_v3'
frame=pd.read_csv(report/'manifest.csv')
edges=pd.read_csv(report/'cross_split_sift_candidates.csv')
excluded=set(edges.train_group)
selected=frame[(frame.split=='valid') | ~frame.group.isin(excluded)].copy()
for split in ['train','valid']:
    for folder in ['images','labels']:
        (target/split/folder).mkdir(parents=True,exist_ok=True)
for row in selected.itertuples():
    image=source/row.split/'images'/row.output_image
    label=source/row.split/'labels'/(Path(row.output_image).stem+'.txt')
    assert hashlib.sha256(image.read_bytes()).hexdigest()==row.image_sha256
    assert hashlib.sha256(label.read_bytes()).hexdigest()==row.label_sha256
    shutil.copyfile(image,target/row.split/'images'/image.name)
    shutil.copyfile(label,target/row.split/'labels'/label.name)
assert len(list((target/'train/images').iterdir()))==156
assert len(list((target/'valid/images').iterdir()))==127
assert set(selected[selected.split=='train'].group).isdisjoint(set(selected[selected.split=='valid'].group))
selected.to_csv(report/'screened_manifest.csv',index=False)
summary=dict(source='oralhygienedetection2 v1',positive_only=True,
    source_test_used=False,source_test_bytes_read_during_integrity_check=True,
    exclusion='Removed every train group linked to validation by SIFT candidates; false positives possible.',
    patient_independence='unverified',
    counts=selected.groupby('split').agg(images=('output_image','size'),boxes=('boxes','sum'),groups=('group','nunique')).to_dict('index'))
(report/'screened_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
(target/'data.yaml').write_text('path: .\ntrain: train/images\nval: valid/images\nnames:\n  0: calculus\n')
print(json.dumps(summary,indent=2))
