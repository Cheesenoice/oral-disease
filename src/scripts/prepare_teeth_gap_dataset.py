"""Prepare a source-specific, duplicate-aware spacing detection benchmark."""
from pathlib import Path
import hashlib
import io
import json
import re
import zipfile

import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / 'data/raw/alignment_external/teeth_gap_v1/original.zip'
REPORT = ROOT / 'docs/reports/alignment/teeth_gap_v1'
TARGET = ROOT / 'data/processed/teeth_gap_v1_screened2'
expected = '091923e87bbcd4aa5cd1eb93aa6ab0ee72ff3b522eb451c603ebb04d95abba98'
assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == expected
REPORT.mkdir(parents=True, exist_ok=True)


def perceptual_hash(image):
    gray = np.array(ImageOps.grayscale(image).resize((32, 32)), dtype=np.float32)
    frequencies = cv2.dct(gray)[:8, :8].flatten()[1:]
    return frequencies > np.median(frequencies)


records = []
with zipfile.ZipFile(ARCHIVE) as archive:
    names = set(archive.namelist())
    yaml = archive.read('data.yaml').decode('utf-8')
    assert "['others', 'spaced']" in yaml
    for split in ['train', 'valid']:
        for label in sorted(n for n in names if n.startswith(split + '/labels/') and n.endswith('.txt')):
            rows = [line.split() for line in archive.read(label).decode('utf-8').splitlines() if line.strip()]
            spaced = [row for row in rows if row[0] == '1']
            if not spaced:
                continue
            stem = Path(label).stem
            images = [f'{split}/images/{stem}{ext}' for ext in ['.jpg','.jpeg','.png'] if f'{split}/images/{stem}{ext}' in names]
            assert len(images) == 1, label
            raw = archive.read(images[0])
            with Image.open(io.BytesIO(raw)) as image:
                rgb = image.convert('RGB')
                hashes = [perceptual_hash(rgb), perceptual_hash(ImageOps.mirror(rgb)),
                          perceptual_hash(ImageOps.flip(rgb)), perceptual_hash(ImageOps.flip(ImageOps.mirror(rgb)))]
                sift = cv2.SIFT_create(nfeatures=400)
                features = []
                for variant in [rgb, ImageOps.mirror(rgb), ImageOps.flip(rgb), ImageOps.flip(ImageOps.mirror(rgb))]:
                    points, desc = sift.detectAndCompute(np.array(variant.convert('L').resize((512,512))), None)
                    features.append((points,desc))
            for row in spaced:
                assert len(row) == 5, label
                x,y,w,h = map(float,row[1:])
                assert w > 0 and h > 0 and x-w/2 >= -1e-5 and x+w/2 <= 1.00001 and y-h/2 >= -1e-5 and y+h/2 <= 1.00001, label
            records.append(dict(source_split=split, image=images[0], label=label, source_stem=stem.split('.rf.')[0],
                image_sha256=hashlib.sha256(raw).hexdigest(), boxes=len(spaced), hashes=hashes, features=features))

parents = list(range(len(records)))
def find(index):
    while parents[index] != index:
        parents[index] = parents[parents[index]]
        index = parents[index]
    return index
def union(a,b):
    parents[find(a)] = find(b)
edges = []
matcher = cv2.BFMatcher(cv2.NORM_L2)
for i, first in enumerate(records):
    for j in range(i+1,len(records)):
        second = records[j]
        distance = min(int(np.count_nonzero(first['hashes'][0] != candidate)) for candidate in second['hashes'])
        reasons = []
        if first['image_sha256'] == second['image_sha256']: reasons.append('sha256')
        if first['source_stem'] == second['source_stem']: reasons.append('source_name')
        if distance <= 4: reasons.append('phash_flip_candidate')
        a_points, a_desc = first['features'][0]
        if not reasons and a_desc is not None and len(a_desc) >= 8:
            for b_points, b_desc in second['features']:
                if b_desc is None or len(b_desc) < 8: continue
                good = [a for a,b in matcher.knnMatch(a_desc,b_desc,k=2) if a.distance < .72*b.distance]
                if len(good) < 15: continue
                a_xy = np.float32([a_points[m.queryIdx].pt for m in good])
                b_xy = np.float32([b_points[m.trainIdx].pt for m in good])
                _, mask = cv2.findHomography(a_xy,b_xy,cv2.RANSAC,5.0)
                if mask is not None and int(mask.sum()) >= 15 and int(mask.sum()) / len(good) >= .5:
                    reasons.append('sift_candidate')
                    break
        if reasons:
            union(i,j)
            edges.append(dict(left=i,right=j,distance=distance,reasons='|'.join(reasons)))
groups = sorted(set(find(i) for i in range(len(records))))
generator = np.random.default_rng(42)
generator.shuffle(groups)
valid_groups = set(groups[:max(1, round(len(groups) * .2))])
for index, row in enumerate(records):
    row['group'] = find(index)
    row['split'] = 'valid' if row['group'] in valid_groups else 'train'
assert set(r['group'] for r in records if r['split']=='train').isdisjoint(r['group'] for r in records if r['split']=='valid')
for folder in ['train/images','train/labels','valid/images','valid/labels']:
    (TARGET / folder).mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(ARCHIVE) as archive:
    for row in records:
        split = row['split']
        image_name = row['image_sha256'][:20] + Path(row['image']).suffix.lower()
        label_name = Path(image_name).stem + '.txt'
        label_lines = [line.split() for line in archive.read(row['label']).decode().splitlines() if line.strip() and line.split()[0]=='1']
        label_bytes = ('\n'.join('0 ' + ' '.join(line[1:]) for line in label_lines) + '\n').encode()
        (TARGET / split / 'images' / image_name).write_bytes(archive.read(row['image']))
        (TARGET / split / 'labels' / label_name).write_bytes(label_bytes)
        row['output_image'] = image_name
        row['label_sha256'] = hashlib.sha256(label_bytes).hexdigest()
        del row['hashes']
        del row['features']
frame = pd.DataFrame(records)
assert frame.output_image.is_unique, 'Duplicate byte-identical images require explicit deduplication'
frame.to_csv(REPORT/'manifest.csv',index=False)
pd.DataFrame(edges).to_csv(REPORT/'group_edges.csv',index=False)
summary = dict(source_sha256=expected, source_test_opened=False,
    class_mapping='source spaced (1) -> spacing (0); other source class ignored',
    scope='positive-only image sampling; no confirmed image-level negatives',
    grouping='source filename, exact bytes, pHash <=4, SIFT >=15 inliers and >=50% inlier ratio including flips; patient independence unknown',
    counts=frame.groupby('split').agg(images=('image','size'),boxes=('boxes','sum'),groups=('group','nunique')).to_dict('index'))
(REPORT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
(TARGET/'data.yaml').write_text('path: .\ntrain: train/images\nval: valid/images\nnames:\n  0: spacing\n')
print(json.dumps(summary,indent=2))
