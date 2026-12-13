"""Create non-promoted QDQ INT8 ONNX candidates from train-only calibration images.

Run from the repository root with the project Python 3.11 environment:
    .venv/Scripts/python.exe clinic-system/android-app/quantize_models.py

The script never overwrites the FP32 APK assets. Quantized files and the detailed
receipt are written beneath the ignored .venv/work/android-quantization folder.
"""
from __future__ import annotations

import hashlib
import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np
import onnx
import onnxruntime as ort
from onnxruntime.quantization import (
    CalibrationDataReader,
    CalibrationMethod,
    QuantFormat,
    QuantType,
    quantize_static,
)
from ultralytics.data.augment import LetterBox

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "clinic-system/android-app"
EXPORTS = json.loads((APP / "models/exports.json").read_text(encoding="utf-8"))
DEMO = ROOT / "data/demo_images/images"
OUTPUT = ROOT / ".venv/work/android-quantization"
SEED = 42
SAMPLE_LIMIT = 128
DEMO_IMAGES = (
    "01_visible_caries.jpg",
    "02_gum_inflammation.jpg",
    "03_calculus.jpg",
    "04_crowding.jpg",
    "05_gap_or_spacing.jpg",
)

# Every path ends at a training split only. The crowding staging directory is
# the train partition used by the screened GigiKita + FIPDZ training package.
TRAIN_IMAGES = {
    "caries": ROOT / "data/processed/caries/dataset/images/train",
    "gingiva": ROOT / "data/processed/gum/dataset/images/train",
    "calculus": ROOT / "data/processed/calculus_oralhygiene_benchmark_v3/train/images",
    "crowding": ROOT / ".venv/work/kaggle/addon_wbf_input_check/crowding_fipdz_addon/train/images",
    "spacing": ROOT / "data/processed/teeth_gap_v1_screened2/train/images",
}
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def label_path(image: Path) -> Path:
    if image.parent.name == "images":  # split/images/<file> layout
        return image.parent.parent / "labels" / f"{image.stem}.txt"
    if image.parent.parent.name == "images":  # images/split/<file> layout
        return image.parent.parent.parent / "labels" / image.parent.name / f"{image.stem}.txt"
    raise ValueError(f"Unrecognized YOLO image layout: {image}")


def selected_train_images(label: str) -> tuple[list[Path], dict]:
    image_root = TRAIN_IMAGES[label]
    if not image_root.is_dir():
        raise FileNotFoundError(f"Train-only calibration source is missing for {label}: {image_root}")
    files = sorted(path for path in image_root.iterdir() if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES)
    if not files:
        raise ValueError(f"No calibration images found in {image_root}")

    positive, negative = [], []
    for image in files:
        annotation = label_path(image)
        (positive if annotation.is_file() and annotation.stat().st_size else negative).append(image)
    rng = np.random.default_rng(SEED)
    positive_target = min(len(positive), SAMPLE_LIMIT // 2)
    negative_target = min(len(negative), SAMPLE_LIMIT // 2)
    remaining = SAMPLE_LIMIT - positive_target - negative_target
    add_positive = min(remaining, len(positive) - positive_target)
    positive_target += add_positive
    remaining -= add_positive
    negative_target += min(remaining, len(negative) - negative_target)
    choose = lambda rows, count: [rows[i] for i in sorted(rng.choice(len(rows), count, replace=False))] if count else []
    selected = sorted(choose(positive, positive_target) + choose(negative, negative_target))
    receipt = {
        "source_directory": str(image_root.relative_to(ROOT)),
        "source_split": "train",
        "available_images": len(files),
        "available_positive_images": len(positive),
        "available_negative_images": len(negative),
        "selected_images": len(selected),
        "selected_positive_images": sum(path in positive for path in selected),
        "selected_negative_images": sum(path in negative for path in selected),
        "seed": SEED,
        "files": [{"path": str(path.relative_to(ROOT)), "sha256": sha256(path)} for path in selected],
    }
    return selected, receipt


def preprocess(path: Path, size: int) -> np.ndarray:
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Could not decode calibration image: {path}")
    padded = LetterBox((size, size))(image=image)
    tensor = padded[:, :, ::-1].transpose(2, 0, 1)[None]
    return np.ascontiguousarray(tensor, dtype=np.float32) / 255.0


class ImageReader(CalibrationDataReader):
    def __init__(self, input_name: str, paths: list[Path], size: int):
        self.input_name = input_name
        self.tensors = [preprocess(path, size) for path in paths]
        self.rewind()

    def get_next(self):
        try:
            return {self.input_name: next(self._iterator)}
        except StopIteration:
            return None

    def rewind(self):
        self._iterator = iter(self.tensors)


def detections(session: ort.InferenceSession, image: Path, size: int) -> np.ndarray:
    tensor = preprocess(image, size)
    input_name = session.get_inputs()[0].name
    output = session.run(None, {input_name: tensor})[0][0]
    output = output[np.isfinite(output).all(axis=1) & (output[:, 4] >= 0.25) & (output[:, 5] == 0)]
    return output[np.argsort(-output[:, 4])] if len(output) else output


def compare_outputs(fp32: Path, int8: Path, size: int) -> dict:
    sessions = [
        ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
        for path in (fp32, int8)
    ]
    rows = []
    for name in DEMO_IMAGES:
        image = DEMO / name
        base = detections(sessions[0], image, size)
        quant = detections(sessions[1], image, size)
        same_count = len(base) == len(quant)
        rows.append({
            "image": name,
            "fp32_detections": int(len(base)),
            "int8_detections": int(len(quant)),
            "same_count": same_count,
            "max_abs_box_error_px": float(np.max(np.abs(base[:, :4] - quant[:, :4]))) if same_count and len(base) else None,
            "max_abs_score_delta": float(np.max(np.abs(base[:, 4] - quant[:, 4]))) if same_count and len(base) else None,
        })
    return {"scope": "Approved demo output comparison only; not accuracy/AP validation.", "images": rows}


def benchmark_ms(graph: Path, size: int) -> dict:
    session = ort.InferenceSession(str(graph), providers=["CPUExecutionProvider"])
    input_name = session.get_inputs()[0].name
    tensor = preprocess(DEMO / DEMO_IMAGES[0], size)
    for _ in range(3):
        session.run(None, {input_name: tensor})
    elapsed = []
    for _ in range(15):
        start = time.perf_counter()
        session.run(None, {input_name: tensor})
        elapsed.append((time.perf_counter() - start) * 1000)
    return {
        "provider": "CPUExecutionProvider",
        "iterations": len(elapsed),
        "median_ms": float(np.median(elapsed)),
        "p95_ms": float(np.percentile(elapsed, 95)),
        "device_scope": "Developer workstation only; not Android performance evidence.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--labels", nargs="*", choices=list(TRAIN_IMAGES), default=list(TRAIN_IMAGES))
    args = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    receipt = {
        "method": "Static post-training INT8 QDQ, signed symmetric S8S8, per-channel Conv weights, MinMax calibration",
        "onnxruntime": ort.__version__,
        "seed": SEED,
        "sample_limit_per_model": SAMPLE_LIMIT,
        "calibration_scope": "Train partitions only; project test splits are not opened; approved demo photos are used only for output comparison and timing.",
        "models": {},
    }

    for label in args.labels:
        record = EXPORTS[label]
        graph = APP / "models/exports" / f"{label}.onnx"
        if not graph.is_file():
            graph = APP / "app/src/main/assets" / f"{label}.onnx"
        if sha256(graph) != record["onnx_sha256"]:
            raise ValueError(f"FP32 ONNX hash mismatch for {label}: {graph}")

        size = int(record["imgsz"])
        paths, calibration = selected_train_images(label)
        session = ort.InferenceSession(str(graph), providers=["CPUExecutionProvider"])
        reader = ImageReader(session.get_inputs()[0].name, paths, size)
        output = OUTPUT / f"{label}_int8_qdq.onnx"
        started = time.perf_counter()
        quantize_static(
            model_input=str(graph),
            model_output=str(output),
            calibration_data_reader=reader,
            quant_format=QuantFormat.QDQ,
            op_types_to_quantize=["Conv"],
            per_channel=True,
            reduce_range=False,
            activation_type=QuantType.QInt8,
            weight_type=QuantType.QInt8,
            calibrate_method=CalibrationMethod.MinMax,
            extra_options={"ActivationSymmetric": True, "WeightSymmetric": True},
        )
        onnx.checker.check_model(str(output))
        quant_session = ort.InferenceSession(str(output), providers=["CPUExecutionProvider"])
        receipt["models"][label] = {
            "source_fp32_sha256": record["onnx_sha256"],
            "input_size": size,
            "calibration": calibration,
            "quantized_file": str(output.relative_to(ROOT)),
            "quantized_sha256": sha256(output),
            "fp32_bytes": graph.stat().st_size,
            "int8_bytes": output.stat().st_size,
            "size_reduction_ratio": 1 - output.stat().st_size / graph.stat().st_size,
            "quantization_seconds": time.perf_counter() - started,
            "providers": {"fp32": session.get_providers(), "int8": quant_session.get_providers()},
            "demo_output_comparison": compare_outputs(graph, output, size),
            "workstation_timing_fp32": benchmark_ms(graph, size),
            "workstation_timing_int8": benchmark_ms(output, size),
            "promotion": "Not promoted; requires fixed-validation AP comparison and Android device benchmark.",
        }
        print(json.dumps({label: receipt["models"][label]}, ensure_ascii=False))

    (OUTPUT / "receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
