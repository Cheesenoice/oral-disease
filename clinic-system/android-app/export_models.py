"""Export pinned dental specialists to fixed-size FP32 ONNX and check parity.

Run with the project Python 3.11 environment from the repository root:
    .venv/Scripts/python.exe clinic-system/android-app/export_models.py

The script only writes deployable assets after the source checkpoint hash,
class map, ONNX shape and PyTorch/ONNX prediction parity checks pass.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort
import torch
from ultralytics import YOLO
from ultralytics.data.augment import LetterBox

APP = Path(__file__).resolve().parent
ROOT = APP.parent.parent
MANIFEST = APP / "models/manifest.json"
DEMO = ROOT / "data/demo_images/images"
EXPORT_DIR = APP / "models/exports"
ASSETS = APP / "app/src/main/assets"
SAMPLES = (
    "01_visible_caries.jpg",
    "02_gum_inflammation.jpg",
    "03_calculus.jpg",
    "04_crowding.jpg",
    "05_gap_or_spacing.jpg",
)
EXPECTED_NAMES = {
    "caries": {0: "visible_caries"},
    "gingiva": {0: "visible_gingival_inflammation"},
    "calculus": {0: "calculus"},
    "crowding": {0: "crowded"},
    "spacing": {0: "gap_or_spacing"},
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def paired_predictions(model: YOLO, graph: Path, sample: Path, size: int) -> dict:
    image = cv2.imread(str(sample), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Could not decode parity image: {sample}")
    padded = LetterBox((size, size))(image=image)
    tensor = np.ascontiguousarray(padded[:, :, ::-1].transpose(2, 0, 1)[None], dtype=np.float32) / 255.0

    # Reference model and the exported graph receive the exact same preprocessed tensor.
    model.model.eval()
    with torch.inference_mode():
        raw = model.model(torch.from_numpy(tensor))
        reference_raw = raw[0] if isinstance(raw, (tuple, list)) else raw
        if isinstance(reference_raw, (tuple, list)):
            reference_raw = reference_raw[0]
        # Use the export's embedded NMS parameters and the same Ultralytics decoder.
        from ultralytics.utils.nms import non_max_suppression

        ref = non_max_suppression(reference_raw, conf_thres=0.25, iou_thres=0.7, nc=1, max_det=300)[0]
        ref = ref.detach().cpu().numpy()

    session = ort.InferenceSession(str(graph), providers=["CPUExecutionProvider"])
    inp = session.get_inputs()[0]
    out = session.run(None, {inp.name: tensor})[0]
    if out.ndim != 3 or out.shape[0] != 1 or out.shape[2] != 6:
        raise ValueError(f"Unexpected NMS output {out.shape}; expected [1,N,6]")
    pred = out[0]
    pred = pred[np.isfinite(pred).all(axis=1) & (pred[:, 4] >= 0.25) & (pred[:, 5] == 0)]
    ref = ref[np.isfinite(ref).all(axis=1) & (ref[:, 4] >= 0.25)]

    # Match detections by score order. Both paths use the same NMS implementation/settings.
    pred = pred[np.argsort(-pred[:, 4])] if len(pred) else pred
    ref = ref[np.argsort(-ref[:, 4])] if len(ref) else ref
    if pred.shape != ref.shape:
        raise AssertionError(f"Detection count/shape mismatch: ONNX={pred.shape}, PyTorch={ref.shape}")
    if len(pred):
        np.testing.assert_allclose(pred[:, :4], ref[:, :4], atol=0.35, rtol=0)
        np.testing.assert_allclose(pred[:, 4:], ref[:, 4:], atol=0.002, rtol=0)
    return {"image": sample.name, "detections": int(len(pred)), "max_abs_box_error_px": float(np.max(np.abs(pred[:, :4] - ref[:, :4]))) if len(pred) else 0.0}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--labels", nargs="*", choices=list(EXPECTED_NAMES), default=list(EXPECTED_NAMES))
    parser.add_argument("--skip-export", action="store_true", help="Parity-check existing graphs only")
    args = parser.parse_args()
    records = json.loads(MANIFEST.read_text(encoding="utf-8"))
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    receipts = {}
    for record in records:
        label = record["label"]
        if label not in args.labels:
            continue
        source = APP / record["file"]
        if source.stat().st_size != record["bytes"] or sha256(source) != record["sha256"]:
            raise ValueError(f"Pinned checkpoint integrity failure: {source}")
        size = int(record["proposed_export_size"])
        model = YOLO(str(source))
        if model.names != EXPECTED_NAMES[label] or getattr(model.model, "end2end", False):
            raise ValueError(f"Unexpected class map/head for {label}: {model.names}")
        graph = EXPORT_DIR / f"{label}.onnx"
        if not args.skip_export:
            exported = Path(model.export(format="onnx", imgsz=size, opset=17, simplify=False,
                                         nms=True, conf=0.25, iou=0.7, max_det=300,
                                         dynamic=False, half=False, device="cpu"))
            shutil.copyfile(exported, graph)
        if not graph.is_file():
            raise FileNotFoundError(f"Missing ONNX graph: {graph}")
        parity = [paired_predictions(model, graph, DEMO / name, size) for name in SAMPLES]
        session = ort.InferenceSession(str(graph), providers=["CPUExecutionProvider"])
        input_shape = [int(dim) if isinstance(dim, (int, np.integer)) else str(dim) for dim in session.get_inputs()[0].shape]
        output_shape = [int(dim) if isinstance(dim, (int, np.integer)) else str(dim) for dim in session.get_outputs()[0].shape]
        expected = [1, 3, size, size]
        if input_shape != expected:
            raise ValueError(f"Unexpected {label} input: {input_shape} != {expected}")
        asset = ASSETS / f"{label}.onnx"
        shutil.copyfile(graph, asset)
        receipts[label] = {
            "source": record["file"], "source_sha256": record["sha256"],
            "class_name": EXPECTED_NAMES[label][0], "imgsz": size,
            "format": "ONNX FP32", "input": input_shape, "output": output_shape,
            "nms": {"embedded": True, "confidence": 0.25, "iou": 0.7, "max_det": 300},
            "onnx_sha256": sha256(asset), "onnx_bytes": asset.stat().st_size,
            "parity_scope": "Output equivalence only on five approved demo images; not an accuracy evaluation.",
            "parity": {"approved_demo_images": parity, "image_count": len(parity)},
        }
        print(json.dumps({label: receipts[label]}, ensure_ascii=False))
    receipt_path = APP / "models/exports.json"
    previous = {}
    if receipt_path.exists():
        previous = json.loads(receipt_path.read_text(encoding="utf-8"))
    previous.update(receipts)
    receipt_path.write_text(json.dumps(previous, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
