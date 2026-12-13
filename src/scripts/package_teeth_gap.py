"""Package grouped spacing training and validation images for Kaggle."""
from pathlib import Path
import hashlib
import json
import zipfile

root = Path(__file__).resolve().parents[2]
source = root / 'data/processed/teeth_gap_v1_screened2'
report = root / 'docs/reports/alignment/teeth_gap_v1'
stage = root / '.venv/work/kaggle/teeth_gap_v1'
stage.mkdir(parents=True,exist_ok=True)
manifest = (report/'manifest.csv').read_bytes()
summary = (report/'summary.json').read_bytes()
with zipfile.ZipFile(stage/'teeth_gap_grouped.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(source.rglob('*')):
        if path.is_file(): archive.write(path,path.relative_to(source).as_posix())
    archive.writestr('manifest.csv',manifest)
    archive.writestr('summary.json',summary)
metadata = dict(title='DentalSelfie Teeth Gap 20261119',
    id='trihuynhviprovcl/dentalselfie-teeth-gap-20261119',
    licenses=[{'name':'CC-BY-4.0'}],
    subtitle='Grouped positive-only spacing data for a source-specific research experiment',
    description='Derived from Roboflow random-dznie/teeth_gap dataset version 1, declared CC BY 4.0. Contains only source train and valid positive images with grouped split, normalized spacing labels and provenance manifest. Source test is excluded. Patient independence and clinical accuracy are not established.')
(stage/'dataset-metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
print('Manifest SHA256:',hashlib.sha256(manifest).hexdigest())
print(stage)
