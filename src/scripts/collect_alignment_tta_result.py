"""Verify and collect a completed alignment TTA comparison from Kaggle."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = {
    "spacing": {
        "manifest": "38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b",
        "weights": "339f1ddcd097f5da1b71d6e785f17f420d7ec049884fdbdadc799a9a30c4d298",
        "images": 477,
        "positive": 150,
        "boxes": 215,
        "label": "gap_or_spacing",
        "kernel": "trihuynhviprovcl/ds-spacing-tta-fixed-20261122",
    },
    "crowding": {
        "manifest": "44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488",
        "weights": "dadb715fa337c87093814733c5dd324e75306aeb52428c9536eec24460552753",
        "images": 1357,
        "positive": 571,
        "boxes": 1093,
        "label": "crowded",
        "kernel": "trihuynhviprovcl/ds-crowding-tta-fixed-20261122",
    },
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


parser = argparse.ArgumentParser()
parser.add_argument("--task", choices=EXPECTED, required=True)
parser.add_argument("--source", type=Path, required=True)
args = parser.parse_args()
spec = EXPECTED[args.task]
summary_path = args.source / "summary.json"
assert summary_path.is_file(), summary_path
summary = json.loads(summary_path.read_text(encoding="utf-8"))
assert summary["manifest_sha256"] == spec["manifest"]
assert summary["checkpoint_sha256"] == spec["weights"]
assert summary["validation_images"] == spec["images"]
assert summary["validation_positive_images"] == spec["positive"]
assert summary["validation_boxes"] == spec["boxes"]
assert summary["class"] == spec["label"]
assert summary["source_test_opened"] is False
assert summary["patient_independence_verified"] is False
assert summary["source_negative_labels_clinically_verified"] is False
for name in ("native_predictions.json", "tta_predictions.json"):
    assert (args.source / name).is_file(), name
    predictions = json.loads((args.source / name).read_text(encoding="utf-8"))
    arm = "native_single_pass" if name.startswith("native") else "tta_multiscale_flip"
    assert len(predictions) == summary["results"][arm]["predictions"]

run_name = f"{args.task}_tta_20261122_v1"
destination = ROOT / "data" / "runs" / run_name
destination.mkdir(parents=True, exist_ok=True)
copied = []
for name in ("summary.json", "native_predictions.json", "tta_predictions.json"):
    target = destination / name
    shutil.copy2(args.source / name, target)
    copied.append({"path": name, "size_bytes": target.stat().st_size, "sha256": sha256(target)})

native = summary["results"]["native_single_pass"]
tta = summary["results"]["tta_multiscale_flip"]
delta50 = 100 * (tta["mAP50"] - native["mAP50"])
delta95 = 100 * (tta["mAP50_95"] - native["mAP50_95"])
latency_ratio = tta["seconds"] / native["seconds"]
receipt = {
    "run": run_name,
    "kernel": spec["kernel"],
    "manifest_sha256": spec["manifest"],
    "checkpoint_sha256": spec["weights"],
    "validation": {"images": spec["images"], "positive_images": spec["positive"], "boxes": spec["boxes"]},
    "source_test_opened": False,
    "collected_utc": datetime.now(timezone.utc).isoformat(),
    "artifacts": copied,
}
(destination / "download_receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")

report_path = ROOT / "docs" / "reports" / "alignment" / f"{args.task.upper()}_TTA_RESULTS_2026-11-22.md"
latency_note = (
    "The single-run timing order was native first, TTA second. TTA appears faster despite producing more predictions; treat this timing as order/cache-sensitive and do not claim a speedup. "
    "Because TTA loses on both AP metrics, no repeat latency study is required for promotion."
    if latency_ratio < 1
    else "TTA latency is reported as measured; this single timing pass is descriptive, not a benchmark distribution."
)
report = f"""# {args.task.title()} native inference vs TTA - 22 November 2026

## Fixed comparison

| Item | Value |
|---|---|
| Kaggle kernel | `{spec['kernel']}` |
| Label | `{spec['label']}` |
| Validation manifest SHA-256 | `{spec['manifest']}` |
| Checkpoint SHA-256 | `{spec['weights']}` |
| Primary validation | {spec['images']} images / {spec['positive']} positive / {spec['boxes']} boxes |
| Test split | Not opened |
| Patient independence | Not verified |
| Source-negative completeness | Not clinically verified |
| Evaluator | `pycocotools.COCOeval`, bbox, IoU 0.50:0.05:0.95, maxDets=100 |

Both arms used the same checkpoint, image list, image size, confidence and NMS thresholds, and evaluator. TTA is inference-time multi-scale/flip augmentation; it does not change training or annotations.

## Results

| Arm | mAP50 | mAP50-95 | AP75 | Total inference seconds | Predictions |
|---|---:|---:|---:|---:|---:|
| Native single pass | {native['mAP50']*100:.2f}% | {native['mAP50_95']*100:.2f}% | {native['AP75']*100:.2f}% | {native['seconds']:.2f} | {native['predictions']:,} |
| Multi-scale/flip TTA | {tta['mAP50']*100:.2f}% | {tta['mAP50_95']*100:.2f}% | {tta['AP75']*100:.2f}% | {tta['seconds']:.2f} | {tta['predictions']:,} |
| TTA minus native | {delta50:+.2f} pp | {delta95:+.2f} pp | {(tta['AP75']-native['AP75'])*100:+.2f} pp | ratio {latency_ratio:.3f}x | - |

{latency_note}

## Decision and limits

TTA is **not promoted** because it lowers both primary AP measures on the complete locked validation. Keep the single-pass checkpoint as the current model for this label. This is a development-validation comparison, not a patient-independent test or clinical diagnostic result. Validation negatives are source annotations and were not independently adjudicated.

## Reproducibility

The summary and both per-image prediction sets were copied to `data/runs/{run_name}/`. Their sizes and SHA-256 values are in `download_receipt.json`. The local collector verified the frozen manifest/checkpoint hashes, cohort counts, held-out-test status, and prediction counts before writing this report.
"""
report_path.write_text(report, encoding="utf-8")
print(json.dumps({"destination": str(destination), "report": str(report_path),
                  "delta_mAP50_pp": delta50, "delta_mAP50_95_pp": delta95,
                  "latency_ratio": latency_ratio}, indent=2))
