"""Reconstruct and evaluate matched validation examples without reading test images."""
import csv
import hashlib
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from ultralytics import YOLO, __version__

HERE = Path(__file__).resolve().parent
WORK = HERE.parent / ".venv/work/kaggle"
WEIGHTS = WORK / "nwd_artifact_verify_v2/spacing_nwd"
OUT = HERE.parent / ".venv/work/ieee-pairs"
OUT.mkdir(exist_ok=True)
HASH = lambda raw: hashlib.sha256(raw).hexdigest()


def main():
    receipt = json.loads((WEIGHTS / "comparison.json").read_bytes())
    manifest = WORK / "spacing_manifest_only/manifest.csv"
    assert HASH(manifest.read_bytes()) == receipt["spacing_manifest_sha256"]
    with manifest.open(newline="", encoding="utf-8") as stream:
        rows = sorted((r for r in csv.DictReader(stream) if r["split"] == "valid"),
                      key=lambda r: r["sample_id"])
    assert len(rows) == 477
    eligible = [r for r in rows if int(r["gap_or_spacing_boxes"]) > 0][:40]
    by_hash = {r["image_sha256"]: r for r in eligible}
    archive = HERE.parent / "data/raw/alignment/Dental.v1-dataset-version-2.yolov8.zip"
    cases = {}
    with ZipFile(archive) as z:
        for name in sorted(z.namelist()):
            if not name.startswith("valid/images/"):
                continue
            raw = z.read(name)
            row = by_hash.get(HASH(raw))
            if row is None:
                continue
            label = name.replace("/images/", "/labels/").rsplit(".", 1)[0] + ".txt"
            mapped = []
            for line in z.read(label).decode().splitlines():
                cls, *coords = line.split()
                if cls in ("6", "8"):
                    mapped.append(" ".join([{"6": "0", "8": "1"}[cls], *coords]))
            converted = "".join(s + "\n" for s in mapped).encode()
            assert HASH(converted) == row["label_sha256"], row["sample_id"]
            w, h = Image.open(BytesIO(raw)).size
            boxes = []
            for line in mapped:
                cls, cx, cy, bw, bh = map(float, line.split())
                if cls == 0:
                    boxes.append([(cx-bw/2)*w, (cy-bh/2)*h, (cx+bw/2)*w, (cy+bh/2)*h])
            assert len(boxes) == int(row["gap_or_spacing_boxes"])
            case = row["sample_id"]
            (OUT / f"{case}.jpg").write_bytes(raw)
            cases[case] = {"reference": boxes, "image_sha256": row["image_sha256"],
                           "label_sha256": row["label_sha256"]}
    assert len(cases) == 40
    assert __version__ == "8.4.183"
    runtime = {}
    paths = [str(OUT / f"{case}.jpg") for case in sorted(cases)]
    for arm in ("ciou_control", "ciou_nwd"):
        path = WEIGHTS / f"{arm}_best.pt"
        assert HASH(path.read_bytes()) == receipt["arms"][arm]["checkpoint_sha256"]
        model = YOLO(path)
        results = model.predict(paths, imgsz=640, conf=0.25, iou=0.7, device="cpu",
                                max_det=100, verbose=False, stream=True, batch=4)
        for result in results:
            runtime[arm] = bool(model.predictor.model.end2end)
            cases[Path(result.path).stem][arm] = result.boxes.data.cpu().tolist()
    (OUT / "runtime.json").write_text(json.dumps(runtime), encoding="utf-8")
    (OUT / "predictions.json").write_text(json.dumps(cases, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

