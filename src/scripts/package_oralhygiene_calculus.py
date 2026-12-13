"""Package screened public-source crops for a Kaggle experiment."""
from pathlib import Path
import json
import zipfile

root = Path(__file__).resolve().parents[2]
source = root / 'data/processed/calculus_oralhygiene_v1'
stage = root / '.venv/work/kaggle/calculus_oralhygiene_dataset'
stage.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(stage / 'screened_calculus.zip', 'w', compression=zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(source.rglob('*')):
        if path.is_file():
            archive.write(path, path.relative_to(source).as_posix())
metadata = {
    'title': 'DentalSelfie Screened Calculus 20261119',
    'id': 'trihuynhviprovcl/dentalselfie-calculus-oralhygiene-screened',
    'licenses': [{'name': 'CC-BY-4.0'}],
    'subtitle': 'Screened positive calculus crops for an experimental training augmentation',
    'description': 'Derived from Roboflow oralhygienedetection/oralhygienedetection2-pqbvd version 1, whose export declares CC BY 4.0. Includes train and validation source crops screened against a separate project validation set; no source test image or label is included. Screening cannot prove patient independence. Source ZIP integrity verification previously read test bytes. Original attribution and per-image provenance are in manifest.json.'
}
(stage / 'dataset-metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
print(stage)
