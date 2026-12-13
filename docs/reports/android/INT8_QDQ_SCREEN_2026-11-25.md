# INT8 QDQ Deployment Screen - 25 November 2026

## Question

Can static post-training INT8 quantization reduce the five Android detector graphs without changing useful outputs or improving CPU inference time?

## Method

The experiment used ONNX Runtime 1.24.4 static QDQ quantization: signed symmetric S8S8, per-channel Conv weights, MinMax calibration. It quantized Conv operations only. Calibration samples were selected deterministically (seed 42, up to 128 per model) from the training partitions listed below. No validation or test images were used for calibration. Five approved demo photos were used only for output comparison and local workstation timing.

The script is [`clinic-system/android-app/quantize_models.py`](../../../clinic-system/android-app/quantize_models.py). Candidate graphs and full hash/sample receipts are deliberately under the ignored `.venv/work/android-quantization/` folder; the APK continues to use the pinned FP32 graphs.

## Results

| Label | FP32 ONNX | INT8 candidate | Size reduction | Demo detection-count mismatches | Desktop CPU median, FP32 -> INT8 |
|---|---:|---:|---:|---:|---:|
| Caries | 9.84 MB | 3.07 MB | 68.8% | 0 / 5 | 16.0 -> 39.2 ms |
| Gingival appearance | 12.27 MB | 3.50 MB | 71.5% | 0 / 5 | 32.9 -> 51.5 ms |
| Calculus | 38.14 MB | 10.28 MB | 73.0% | 4 / 5 | 51.1 -> 89.5 ms |
| Crowding | 38.11 MB | 10.25 MB | 73.1% | 2 / 5 | 72.5 -> 72.4 ms |
| Spacing | 38.14 MB | 10.28 MB | 73.0% | 1 / 5 | 68.0 -> 108.0 ms |

Calibration used 128 images for caries (100 positive, 28 negative), gingival appearance (128 positive), calculus (128 positive), and crowding (64 positive, 64 negative); spacing had 119 available positive training images. Some source training sets contain no annotated negatives, which is recorded rather than repaired by inventing labels.

## Decision

**Do not promote any INT8 candidate into the APK.** All candidates reduced graph size, but most were slower on the developer workstation CPU. Calculus, crowding and spacing changed detection counts on demo examples. These five examples are a smoke comparison, not a representative accuracy evaluation; no AP or accuracy conclusion follows from them. Desktop timings are not Android measurements.

The current APK therefore remains the larger FP32 build. A future quantized build requires fixed-validation AP/recall comparison for every label and measurement on the actual target Android device. In particular, the current evidence does not support promising a smaller-and-faster app.

## Reproduction

From the repository root, run:

```powershell
./.venv/Scripts/python.exe clinic-system/android-app/quantize_models.py
```

The script verifies each pinned FP32 ONNX hash, records hashes for selected train images and candidate graphs, and never overwrites APK assets. `receipt.json` contains the full per-image output and timing records.
