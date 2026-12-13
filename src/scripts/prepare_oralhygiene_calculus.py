"""Prepare screened positive calculus crops as an additive training candidate."""
from pathlib import Path
import hashlib
import json
import zipfile

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / 'data/raw/oralhygienedetection2_v1/original.zip'
AUDIT = ROOT / 'docs/reports/calculus_oralhygiene_audit'
TARGET = ROOT / 'data/processed/calculus_oralhygiene_v1'
SOURCE_HASH = 'c5a70f07bcced8901335cd0940b4f07bc4a92c6025b376f45f07aef25bd33eae'
assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == SOURCE_HASH
data = pd.read_csv(AUDIT / 'positive_image_audit.csv')
flips = pd.read_csv(AUDIT / 'flip_matches.csv')
excluded = set(data.loc[data.validation_inliers >= 8, 'source_stem'])
excluded |= set(flips.loc[flips.flip_inliers >= 8, 'source_stem'])
selected = data[~data.source_stem.isin(excluded)].copy()
assert len(selected) == 66 and selected.source_stem.nunique() == 19
for folder in ['images/train', 'labels/train']:
    (TARGET / folder).mkdir(parents=True, exist_ok=True)
records = []
with zipfile.ZipFile(ARCHIVE) as archive:
    for row in selected.itertuples():
        raw_image = archive.read(row.image)
        labels = []
        for line in archive.read(row.label).decode('utf-8').splitlines():
            parts = line.split()
            if not parts or parts[0] != '0':
                continue
            assert len(parts) == 5, row.label
            x, y, width, height = map(float, parts[1:])
            assert width > 0 and height > 0
            assert x - width/2 >= -1e-5 and x + width/2 <= 1.00001, row.label
            assert y - height/2 >= -1e-5 and y + height/2 <= 1.00001, row.label
            labels.append(' '.join(parts))
        assert labels, row.label
        name = 'oh_' + Path(row.image).stem + '_' + row.split
        image_name = name + Path(row.image).suffix.lower()
        label_name = name + '.txt'
        label_bytes = ('\n'.join(labels) + '\n').encode('utf-8')
        (TARGET / 'images/train' / image_name).write_bytes(raw_image)
        (TARGET / 'labels/train' / label_name).write_bytes(label_bytes)
        records.append(dict(source_image=row.image, source_label=row.label, source_stem=row.source_stem,
            image_name=image_name, label_name=label_name, image_sha256=hashlib.sha256(raw_image).hexdigest(),
            label_sha256=hashlib.sha256(label_bytes).hexdigest(), boxes=len(labels), source_split=row.split))
assert len({row['image_name'] for row in records}) == len(records)
manifest = dict(source='oralhygienedetection/oralhygienedetection2-pqbvd/1', source_sha256=SOURCE_HASH,
    selection='exclude source-name groups with >=8 SIFT-RANSAC inliers against frozen validation, including flipped variants',
    caveat='Similarity filtering cannot establish absence of overlap or validate clinical labels.',
    source_test_used_for_training=False, source_test_bytes_read_during_prior_zip_integrity_check=True,
    train_images=len(records), source_names=selected.source_stem.nunique(), records=records)
payload = json.dumps(manifest, indent=2, sort_keys=True).encode('utf-8')
(TARGET / 'manifest.json').write_bytes(payload)
print({'images': len(records), 'source_names': manifest['source_names'],
       'manifest_sha256': hashlib.sha256(payload).hexdigest(), 'path': str(TARGET)})
