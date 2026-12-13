"""Audit a third-party calculus source against the frozen validation split."""
from pathlib import Path
import hashlib
import io
import json
import zipfile
from collections import Counter

import cv2
import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / 'data/raw/oralhygienedetection2_v1/original.zip'
VALIDATION = ROOT / 'data/runs/calculus_v3/calculus_data/images/val'
OUTPUT = ROOT / 'docs/reports/calculus_oralhygiene_audit'
OUTPUT.mkdir(parents=True, exist_ok=True)
expected = 'c5a70f07bcced8901335cd0940b4f07bc4a92c6025b376f45f07aef25bd33eae'
assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == expected
sift = cv2.SIFT_create(nfeatures=400)
matcher = cv2.BFMatcher(cv2.NORM_L2)


def descriptors(image):
    gray = np.asarray(image.convert('L').resize((512, 512)))
    return sift.detectAndCompute(gray, None)


reference = []
for path in sorted(VALIDATION.iterdir()):
    with Image.open(path) as image:
        points, feature = descriptors(image)
    if feature is not None and len(feature) >= 8:
        reference.append((path.name, points, feature))

records = []
with zipfile.ZipFile(ARCHIVE) as archive:
    names = set(archive.namelist())
    schema = archive.read('data.yaml').decode('utf-8')
    assert "['calculus', 'debris', 'plaque']" in schema
    for split in ['train', 'valid']:
        labels = sorted(name for name in names if name.startswith(split + '/labels/') and name.endswith('.txt'))
        for label in labels:
            lines = [line.split() for line in archive.read(label).decode('utf-8').splitlines() if line.strip()]
            calculus = [line for line in lines if line[0] == '0']
            if not calculus:
                continue
            stem = Path(label).stem
            matches = [f'{split}/images/{stem}{ext}' for ext in ['.jpg', '.jpeg', '.png'] if f'{split}/images/{stem}{ext}' in names]
            assert len(matches) == 1, label
            raw = archive.read(matches[0])
            with Image.open(io.BytesIO(raw)) as image:
                width, height = image.size
                keypoints, feature = descriptors(image)
            for row in calculus:
                coords = list(map(float, row[1:]))
                assert len(coords) == 4 and all(0 <= n <= 1 for n in coords), label
                assert coords[2] > 0 and coords[3] > 0, label
            best = (0, '', 0)
            if feature is not None and len(feature) >= 8:
                for name, ref_points, ref_feature in reference:
                    matches_knn = matcher.knnMatch(feature, ref_feature, k=2)
                    good = [first for first, second in matches_knn if first.distance < .72 * second.distance]
                    if len(good) < 8:
                        continue
                    source_points = np.float32([keypoints[m.queryIdx].pt for m in good])
                    target_points = np.float32([ref_points[m.trainIdx].pt for m in good])
                    _, inliers = cv2.findHomography(source_points, target_points, cv2.RANSAC, 5.0)
                    count = int(inliers.sum()) if inliers is not None else 0
                    if count > best[0]:
                        best = (count, name, len(good))
            records.append(dict(split=split, image=matches[0], label=label, source_stem=stem.split('.rf.')[0],
                image_sha256=hashlib.sha256(raw).hexdigest(), width=width, height=height,
                calculus_boxes=len(calculus), validation_inliers=best[0], validation_match=best[1], good_matches=best[2]))
            if len(records) % 50 == 0:
                print('Compared', len(records), 'positive images', flush=True)

frame = pd.DataFrame(records)
frame.to_csv(OUTPUT / 'positive_image_audit.csv', index=False)
summary = dict(source_sha256=expected, source_test_opened=False,
    images_by_split=dict(Counter(frame.split)), unique_source_names_by_split=frame.groupby('split').source_stem.nunique().to_dict(),
    validation_sift_candidates=int((frame.validation_inliers >= 8).sum()),
    unflagged=int((frame.validation_inliers < 8).sum()), reference_images=len(reference))
(OUTPUT / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
print(json.dumps(summary, indent=2))
