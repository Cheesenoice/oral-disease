"""Verify and report the fixed-split crowding WBF Kaggle output."""

from __future__ import annotations

import hashlib
import json
import shutil
import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
KERNEL_ID = "trihuynhviprovcl/ds-crowding-current-yolo26s-wbf-20261122"

EXPECTED_MANIFEST = "44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488"
EXPECTED_CHECKPOINTS = {
    "yolo26s_base_seed42": "296059d6710fce00674fc93813506a9c29600a8c51e6be2faf84a1c782454893",
    "yolo26s_fipdz_addon_seed42": "dadb715fa337c87093814733c5dd324e75306aeb52428c9536eec24460552753",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def percent(value: float) -> str:
    return f"{100 * value:.2f}%"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", type=int, choices=(1, 2), default=1)
    version = parser.parse_args().version
    source_root = (
        ROOT / ".venv/work/kaggle/crowding_wbf_20min_output"
        if version == 1
        else ROOT / f".venv/work/kaggle/crowding_wbf_v{version}_output"
    )
    dest = ROOT / f"data/runs/crowding_current_wbf_20261122_v{version}"
    report = (
        ROOT / "docs/reports/alignment/CROWDING_CURRENT_WBF_RESULTS_2026-11-22.md"
        if version == 1
        else ROOT / f"docs/reports/alignment/CROWDING_CURRENT_WBF_RESULTS_2026-11-22_V{version}.md"
    )
    kernel = f"{KERNEL_ID}/{version}"
    summaries = list(source_root.rglob("summary.json"))
    if len(summaries) != 1:
        raise FileNotFoundError(
            f"Expected exactly one Kaggle summary under {source_root}; found {summaries}"
        )
    source_summary = summaries[0]
    result = json.loads(source_summary.read_text(encoding="utf-8"))

    assert result["experiment"] == "crowding_current_yolo26s_vs_equal_weight_wbf"
    assert result["validation_manifest_sha256"] == EXPECTED_MANIFEST
    assert result["checkpoint_sha256"] == EXPECTED_CHECKPOINTS
    assert result["validation_images"] == 1357
    assert result["validation_boxes"] == 1093
    assert result["source_test_opened"] is False
    assert result["patient_independence_verified"] is False
    assert result["source_negative_labels_clinically_verified"] is False
    expected_conf = 0.01 if version == 1 else 0.001
    assert result["predict_settings"]["conf"] == expected_conf
    assert result["wbf"]["skip_box_thr"] == expected_conf

    arms = result["results"]
    expected_arms = {
        "yolo26s_base_seed42",
        "yolo26s_fipdz_addon_seed42",
        "wbf_base_plus_addon",
    }
    assert set(arms) == expected_arms, set(arms)
    for arm, metrics in arms.items():
        for key in ("map50", "map50_95", "model_inference_seconds", "fusion_seconds"):
            assert 0 <= metrics[key] if key.startswith("map") else metrics[key] >= 0, (arm, key, metrics[key])

    dest.mkdir(parents=True, exist_ok=True)
    for path in source_root.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(source_root)
        target = dest / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)

    artifact_hashes = {
        path.relative_to(dest).as_posix(): {
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
        }
        for path in dest.rglob("*")
        if path.is_file()
    }
    receipt = {
        "kernel": kernel,
        "status": "COMPLETE",
        "validation_manifest_sha256": EXPECTED_MANIFEST,
        "checkpoint_sha256": EXPECTED_CHECKPOINTS,
        "validation_images": 1357,
        "validation_boxes": 1093,
        "source_test_opened": False,
        "patient_independence_verified": False,
        "retrieved_files": artifact_hashes,
    }
    (dest / "download_receipt.json").write_text(
        json.dumps(receipt, indent=2), encoding="utf-8"
    )

    base = arms["yolo26s_base_seed42"]
    addon = arms["yolo26s_fipdz_addon_seed42"]
    ensemble = arms["wbf_base_plus_addon"]
    report_lines = [
        "# Crowding YOLO26s vs WBF - results (22 November 2026)",
        "",
        "## Fixed protocol",
        "",
        f"- Kaggle kernel: `{kernel}`",
        f"- Validation manifest SHA-256: `{EXPECTED_MANIFEST}`",
        f"- Validation: {result['validation_images']} images / {result['validation_boxes']} boxes; source test unopened.",
        "- Compare the frozen YOLO26s base, the screened FIPDZ train-only add-on, and their equal-weight WBF ensemble.",
        f"- One COCO evaluator. Each model call uses confidence floor {expected_conf}, Ultralytics IoU 0.70 and max_det 300; WBF uses IoU 0.55 and the same score floor. COCO summary uses its standard maxDets=100.",
        "- This development validation has been reused; patient independence and clinical completeness of source-negative annotations are unverified.",
        "",
        "## Results",
        "",
        "| Method | mAP50 | mAP50-95 | Model inference seconds | Fusion seconds | Predictions |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    labels = {
        "yolo26s_base_seed42": "YOLO26s base (seed 42)",
        "yolo26s_fipdz_addon_seed42": "YOLO26s + screened FIPDZ add-on",
        "wbf_base_plus_addon": "Equal-weight WBF ensemble",
    }
    for name, metrics in arms.items():
        report_lines.append(
            f"| {labels[name]} | {percent(metrics['map50'])} | {percent(metrics['map50_95'])} "
            f"| {metrics['model_inference_seconds']:.2f} | {metrics['fusion_seconds']:.2f} "
            f"| {metrics['predictions']} |"
        )

    report_lines += [
        "",
        "## Deltas versus the best single model",
        "",
        "| Metric | WBF minus FIPDZ add-on |",
        "|---|---:|",
        f"| mAP50 | {(ensemble['map50'] - addon['map50']) * 100:+.2f} percentage points |",
        f"| mAP50-95 | {(ensemble['map50_95'] - addon['map50_95']) * 100:+.2f} percentage points |",
        "",
        "## Protocol comparability note",
        "",
        "All three arms are directly comparable within this run. The previously reported 69.76% / 32.76% single-model headline came from Ultralytics validation; this notebook uses `pycocotools.COCOeval` with standard `maxDets=100`. Version 2 aligns the prediction score floor to 0.001, but the evaluator implementation still differs, so do not treat the values as numerically interchangeable.",
        "",
        "## Interpretation",
        "",
        "Keep the FIPDZ add-on checkpoint as the best single model unless the measured ensemble offers a useful full-validation gain. WBF is an inference pipeline using two checkpoints, not a newly trained model; its latency and any stricter-IoU loss must be reported alongside mAP50.",
        "",
        "This result describes the source-defined GigiKita validation only. It is not an independent patient-level or clinical estimate. Do not tune validation membership or claim the ensemble generalizes from this comparison.",
        "",
        "## Artifacts",
        "",
        f"- Kaggle output and SHA-256 receipt: [`data/runs/crowding_current_wbf_20261122_v{version}`](../../../data/runs/crowding_current_wbf_20261122_v{version}/)",
        "- Notebook: [`16_49_crowding_current_wbf_comparison.ipynb`](../../../notebooks/alignment/16_49_crowding_current_wbf_comparison.ipynb)",
    ]
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    print(f"Verified {len(artifact_hashes)} Kaggle output files.")
    print(f"Artifacts: {dest}")
    print(f"Report: {report}")


if __name__ == "__main__":
    main()
