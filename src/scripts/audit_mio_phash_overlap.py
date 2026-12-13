"""Compare healthy MIO photos against locked D2 validation with pHash."""
from pathlib import Path
import io
import zipfile
import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[2]
REPORT=ROOT/'docs/reports/gingivitis_mio'
frame=pd.read_csv(REPORT/'healthy_manifest.csv')
def fingerprint(image):
    gray=np.asarray(ImageOps.grayscale(image).resize((32,32)),dtype=np.float32)
    values=cv2.dct(gray)[:8,:8].flatten()[1:]
    return values>np.median(values)
paths=sorted((ROOT/'data/processed/gum_binary_v1/images/val').iterdir())
ref=np.stack([fingerprint(Image.open(path)) for path in paths])
rows=[]
with zipfile.ZipFile(ROOT/'data/raw/gingivitis_mio/SANO.zip') as archive:
    for index,row in enumerate(frame.itertuples(),1):
        image=ImageOps.exif_transpose(Image.open(io.BytesIO(archive.read(row.source)))).convert('RGB')
        distances=np.minimum(np.count_nonzero(ref!=fingerprint(image),axis=1),
                             np.count_nonzero(ref!=fingerprint(ImageOps.mirror(image)),axis=1))
        closest=int(np.argmin(distances))
        rows.append(dict(source=row.source,split=row.split,distance=int(distances[closest]),match=paths[closest].name))
        if index%50==0: print('Processed',index,'/',len(frame),flush=True)
result=pd.DataFrame(rows)
result.to_csv(REPORT/'gum_validation_phash.csv',index=False)
print('pHash candidates <=4:',int((result.distance<=4).sum()))
