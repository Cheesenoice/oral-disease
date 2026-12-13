"""Export the pinned caries detector and compare it to PyTorch on held-out validation images."""
import hashlib
import json
import shutil
from pathlib import Path

import cv2
import numpy as np
import onnxruntime
import torch
from ultralytics import YOLO
from ultralytics.data.augment import LetterBox
from ultralytics.utils.nms import non_max_suppression

APP = Path(__file__).resolve().parent
ROOT = APP.parent


def main():
    record = next(row for row in json.loads((APP / "models/manifest.json").read_text()) if row["label"] == "caries")
    checkpoint = APP / record["file"]
    if hashlib.sha256(checkpoint.read_bytes()).hexdigest() != record["sha256"]:
        raise ValueError("Caries checkpoint hash differs from the validated archive")
    model = YOLO(checkpoint)
    if model.names != {0: "visible_caries"} or model.model.end2end:
        raise ValueError("Unexpected caries checkpoint class map or head")
    graph = Path(model.export(format="onnx", imgsz=640, opset=17, simplify=False,
                              nms=True, conf=0.25, iou=0.7, max_det=300, device="cpu"))
    session = onnxruntime.InferenceSession(str(graph), providers=["CPUExecutionProvider"])
    model.model.eval()
    samples = sorted((ROOT / "data/processed/caries/dataset/images/val").glob("*.jpg"))[:5]
    if len(samples) < 5:
        raise FileNotFoundError("Recover the prepared caries validation dataset before exporting")
    report = []
    for path in samples:
        image = LetterBox((640, 640))(image=cv2.imread(str(path)))
        tensor = np.ascontiguousarray(image[:, :, ::-1].transpose(2, 0, 1)[None], dtype=np.float32) / 255
        with torch.inference_mode():
            raw = model.model(torch.from_numpy(tensor))
            reference = non_max_suppression(raw, conf_thres=0.25, iou_thres=0.7, nc=1)[0].numpy()
        output = session.run(None, {session.get_inputs()[0].name: tensor})[0]
        if output.shape != (1, 300, 6):
            raise ValueError(f"Unexpected Android output shape: {output.shape}")
        found = output[0][output[0, :, 4] >= 0.25]
        np.testing.assert_allclose(found[:, :4], reference[:, :4], atol=0.25, rtol=0)
        np.testing.assert_allclose(found[:, 4:], reference[:, 4:], atol=0.001, rtol=0)
        report.append({"image": path.name, "detections": len(found)})
    asset = APP / "app/src/main/assets/caries.onnx"
    asset.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(graph, asset)
    receipt = {
        "sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
        "input": [1, 3, 640, 640],
        "output": [1, 300, 6],
        "columns": ["x1", "y1", "x2", "y2", "confidence", "class"],
        "embedded_nms": {"iou": 0.7, "confidence": 0.25},
        "same_tensor_parity_examples": report,
    }
    (APP / "models/caries_export.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
