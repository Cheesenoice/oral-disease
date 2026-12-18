"""Compare Android display cutoffs on development images only. Run from repo root."""
import csv
import hashlib
import json
import zipfile
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

app = Path("clinic-system/android-app")
exports = json.loads((app / "models/exports.json").read_text())
options = ort.SessionOptions()
options.intra_op_num_threads = 4
cv2.setNumThreads(1)


def predict(raw):
    im = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    h, w = im.shape[:2]
    scale = 640 / max(w, h)
    x, y = max(1, int(w*scale+.5)), max(1, int(h*scale+.5))
    left, top = (640-x)//2, (640-y)//2
    canvas = np.full((640,640,3),114,np.uint8)
    canvas[top:top+y,left:left+x] = cv2.resize(im,(x,y))
    tensor = canvas[:,:,::-1].transpose(2,0,1)[None].astype(np.float32)/255
    rows = session.run(None,{session.get_inputs()[0].name:tensor})[0][0]
    rows = rows[(rows[:,4]>=.25)&(rows[:,5]==0)&np.isfinite(rows).all(1)]
    rows[:,:4] = np.clip((rows[:,:4]-[left,top,left,top])/[x,y,x,y],0,1)
    return rows[(rows[:,2]>rows[:,0])&(rows[:,3]>rows[:,1])]


def measure(rows, labels):
    matches = []
    used = set()
    for x,y,r,b,s,_ in sorted(rows,key=lambda a:-a[4]):
        best = (0,-1)
        for i,(cx,cy,w,h) in enumerate(labels):
            if i in used:
                continue
            inter = max(0,min(r,cx+w/2)-max(x,cx-w/2))*max(0,min(b,cy+h/2)-max(y,cy-h/2))
            best = max(best,(inter/((r-x)*(b-y)+w*h-inter),i))
        if best[0]>=.5:
            used.add(best[1])
            matches.append(float(s))
    return len(labels), list(map(float,rows[:,4])), matches


result = {}
for name in ["calculus","gingiva"]:
    model = app / f"app/src/main/assets/{name}.onnx"
    assert hashlib.sha256(model.read_bytes()).hexdigest()==exports[name]["onnx_sha256"]
    session = ort.InferenceSession(str(model),options,providers=["CPUExecutionProvider"])
    gum = name=="gingiva"
    manifest = "gingivitis_mio/classifier_manifest" if gum else "calculus_grouped/pknu_manifest"
    source = Path("data/raw/gingivitis_mio" if gum else "data/raw/calculus_pknu_2023")
    pos, neg, boxed = [], [], []
    for row in csv.DictReader(Path(f"docs/reports/{manifest}.csv").open(encoding="utf-8-sig")):
        if row["split"]!="valid":
            continue
        member = row["source" if gum else "member"]
        archive = member.split("/")[0] if gum else row["label"]
        with zipfile.ZipFile(source/(archive+".zip")) as z:
            raw = z.read(member)
        assert hashlib.sha256(raw).hexdigest()==row["sha256"]
        (neg if row["label"] in ("healthy","normal") else pos).append(predict(raw)[:,4])
    print(name,len(neg),len(pos),flush=True)
    root = Path("data/processed/gum_binary_v1" if gum else "data/processed/calculus_oralhygiene_benchmark_v3/valid")
    for img in sorted((root/("images/val" if gum else "images")).glob("*")):
        if img.suffix.lower() not in (".jpg",".jpeg",".png"):
            continue
        label = root/("labels/val" if gum else "labels")/(img.stem+".txt")
        # Count identical annotation rows once, consistent with the detector loader.
        labels = [list(map(float,line.split()[1:])) for line in dict.fromkeys(label.read_text().splitlines()) if line.strip()]
        boxed.append(measure(predict(img.read_bytes()),labels))
    result[name] = {}
    for k in range(25,96,5):
        t = k/100
        stats = [sum(int(np.any(a>=t)) for a in neg),len(neg),sum(int((a>=t).sum()) for a in neg),
                 sum(int(np.any(a>=t)) for a in pos),len(pos),len(boxed),
                 sum(sum(v>=t for v in m) for _,_,m in boxed),sum(n for n,_,_ in boxed),
                 sum(sum(v>=t for v in a) for _,a,_ in boxed)]
        print(name,k,stats,flush=True)
        result[name][str(t)] = dict(zip("negative_alerts negatives negative_boxes positive_alerts positives annotated_images matched ground_truth predictions".split(),stats))
Path("docs/reports/android/alert_sweep.json").write_text(json.dumps(result,indent=2)+"\n")
