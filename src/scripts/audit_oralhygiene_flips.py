"""Screen unflagged source groups for flipped matches to locked validation."""
from pathlib import Path
import io
import zipfile

import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
source = ROOT / 'data/raw/oralhygienedetection2_v1/original.zip'
output = ROOT / 'docs/reports/calculus_oralhygiene_audit'
frame = pd.read_csv(output / 'positive_image_audit.csv').fillna({'validation_match': ''})
flagged = set(frame.loc[frame.validation_inliers >= 8, 'source_stem'])
remaining = frame[~frame.source_stem.isin(flagged)]
sift = cv2.SIFT_create(nfeatures=400)
matcher = cv2.BFMatcher(cv2.NORM_L2)


def extract(image):
    pixels = np.asarray(image.convert('L').resize((512, 512)))
    return sift.detectAndCompute(pixels, None)


reference = []
for path in sorted((ROOT / 'data/runs/calculus_v3/calculus_data/images/val').iterdir()):
    with Image.open(path) as image:
        points, desc = extract(image)
    if desc is not None and len(desc) >= 8:
        reference.append((path.name, points, desc))

results = []
with zipfile.ZipFile(source) as archive:
    for index, row in enumerate(remaining.itertuples(), 1):
        image = Image.open(io.BytesIO(archive.read(row.image))).convert('RGB')
        transforms = [('horizontal', ImageOps.mirror(image)),
                      ('vertical', ImageOps.flip(image)),
                      ('both', ImageOps.flip(ImageOps.mirror(image)))]
        best = (0, '', '')
        for mode, transformed in transforms:
            points, desc = extract(transformed)
            if desc is None or len(desc) < 8:
                continue
            for name, ref_points, ref_desc in reference:
                knn = matcher.knnMatch(desc, ref_desc, k=2)
                good = [first for first, second in knn if first.distance < .72 * second.distance]
                if len(good) < 8:
                    continue
                source_points = np.float32([points[m.queryIdx].pt for m in good])
                target_points = np.float32([ref_points[m.trainIdx].pt for m in good])
                _, inliers = cv2.findHomography(source_points, target_points, cv2.RANSAC, 5.0)
                count = int(inliers.sum()) if inliers is not None else 0
                if count > best[0]:
                    best = (count, name, mode)
        results.append(dict(image=row.image, source_stem=row.source_stem,
                            flip_inliers=best[0], flip_match=best[1], transform=best[2]))
        if index % 20 == 0:
            print('Checked flipped variants', index, '/', len(remaining), flush=True)
results = pd.DataFrame(results)
results.to_csv(output / 'flip_matches.csv', index=False)
new_flagged = set(results.loc[results.flip_inliers >= 8, 'source_stem'])
retained = remaining[~remaining.source_stem.isin(new_flagged)]
print({'previously_unflagged_images': len(remaining), 'new_flagged_source_names': len(new_flagged),
       'remaining_images': len(retained), 'remaining_names': retained.source_stem.nunique()})
