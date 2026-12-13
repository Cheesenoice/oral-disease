"""Package the screened close-up calculus benchmark for Kaggle."""
from pathlib import Path
import hashlib
import json
import zipfile

root=Path(__file__).resolve().parents[2]
source=root/'data/processed/calculus_oralhygiene_benchmark_v3'
report=root/'docs/reports/calculus_oralhygiene_benchmark'
stage=root/'.venv/work/kaggle/calculus_crop_benchmark'
stage.mkdir(parents=True,exist_ok=True)
manifest=(report/'screened_manifest.csv').read_bytes()
with zipfile.ZipFile(stage/'calculus_crop_benchmark.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(source.rglob('*')):
        if path.is_file(): archive.write(path,path.relative_to(source).as_posix())
    archive.writestr('manifest.csv',manifest)
    archive.write(report/'screened_summary.json','summary.json')
metadata=dict(id='trihuynhviprovcl/ds-calculus-crop-benchmark',title='DS Calculus Crop Benchmark',
    licenses=[{'name':'CC-BY-4.0'}],subtitle='Grouped positive-only close-up calculus detection pilot',
    description='Derived from oralhygienedetection/oralhygienedetection2-pqbvd v1, which declares CC BY 4.0. Source train and validation images only. Groups are screened for cross-split SIFT matches. Validation contains 127 augmented views from 12 groups; patient independence and clinical labels are not established. Source test bytes were read during archive integrity checking, and no source test image or label is included.')
(stage/'dataset-metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
print('manifest sha256',hashlib.sha256(manifest).hexdigest())
print(stage)
