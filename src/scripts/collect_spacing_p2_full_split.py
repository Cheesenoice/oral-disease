"""Verify and collect the completed matched spacing YOLOv8s/P2 Kaggle run."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / ".venv/work/kaggle/spacing_p2_latest_output/spacing_p2_artifacts"
SOURCE_SMOKE = ROOT / ".venv/work/kaggle/spacing_p2_latest_output/smoke_logs"
DEST = ROOT / "data/runs/spacing_p2_full_split_20261122_v1"
REPORT = ROOT / "docs/reports/alignment/SPACING_P2_FULL_SPLIT_RESULTS_2026-11-22.md"
EXPECTED_MANIFEST = "38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b"
EXPECTED_WEIGHTS = {
    "standard": "1d459139d1ab88e8f1d98004a3da323ebe4fbbb871a8f1484b46765e72fc0cd2",
    "p2": "7c6f42a1796d87f0fcf42db15c5e0b0666b8b81d2649b85c1795ac4d941911c8",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def pct(value: float) -> str:
    return f"{100 * value:.2f}%"


def main() -> None:
    summary_path = SOURCE / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert summary["experiment"] == "matched_yolov8s_standard_vs_p2_architecture_comparison"
    assert summary["manifest_sha256"] == EXPECTED_MANIFEST
    assert summary["source_test_opened"] is False
    assert summary["train_images"] == 15030 and summary["train_target_boxes"] == 8223
    assert summary["primary_validation_images"] == 477
    assert summary["primary_validation_boxes"] == 215
    assert summary["sensitivity_images"] == 473
    assert summary["patient_independence_verified"] is False
    assert summary["negative_labels_clinically_verified"] is False

    metrics = {(row["arm"], row["cohort"]): row for row in summary["metrics"]}
    assert len(metrics) == 4
    for arm, folder in (("YOLOv8s standard", "standard"), ("YOLOv8s-P2", "p2")):
        worker = json.loads((SOURCE / folder / "worker_summary.json").read_text(encoding="utf-8"))
        weight_path = SOURCE / folder / "best.pt"
        actual_hash = sha256(weight_path)
        assert actual_hash == EXPECTED_WEIGHTS[folder] == worker["checkpoint_sha256"]
        assert worker["arm"] == folder

    primary_std = metrics[("YOLOv8s standard", "full_primary")]
    primary_p2 = metrics[("YOLOv8s-P2", "full_primary")]
    delta = {
        key: (primary_p2[key] - primary_std[key]) * 100
        for key in ("metrics/mAP50(B)", "metrics/mAP50-95(B)", "metrics/precision(B)", "metrics/recall(B)")
    }
    assert abs(delta["metrics/mAP50(B)"] - summary["p2_minus_standard_primary_delta"]["metrics/mAP50(B)"] * 100) < 1e-8
    assert abs(delta["metrics/mAP50-95(B)"] - summary["p2_minus_standard_primary_delta"]["metrics/mAP50-95(B)"] * 100) < 1e-8

    DEST.mkdir(parents=True, exist_ok=True)
    selected = [summary_path]
    for folder in ("standard", "p2"):
        selected.extend((SOURCE / folder / name) for name in (
            "best.pt", "results.csv", "results.png", "args.yaml", "worker_summary.json",
            f"{folder}_full.log",
        ))
    selected.extend(SOURCE_SMOKE.glob("*.log"))
    for source in selected:
        assert source.is_file(), source
        target = DEST / source.relative_to(SOURCE.parent)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)

    receipt = {
        "kernel": "trihuynhviprovcl/ds-spacing-yolov8s-p2-full-split",
        "status": "COMPLETE",
        "manifest_sha256": EXPECTED_MANIFEST,
        "source_test_opened": False,
        "checkpoint_sha256": EXPECTED_WEIGHTS,
        "validation": {"primary_images": 477, "primary_boxes": 215, "sensitivity_images": 473},
        "collected_files": {
            path.relative_to(DEST).as_posix(): {"bytes": path.stat().st_size, "sha256": sha256(path)}
            for path in DEST.rglob("*") if path.is_file()
        },
    }
    (DEST / "download_receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")

    sens_std = metrics[("YOLOv8s standard", "known_pairs_excluded_secondary")]
    sens_p2 = metrics[("YOLOv8s-P2", "known_pairs_excluded_secondary")]
    rows = [
        "# Spacing YOLOv8s standard vs P2 - full split results (22 November 2026)",
        "",
        "## Protocol and data provenance",
        "",
        "- Kaggle kernel: `trihuynhviprovcl/ds-spacing-yolov8s-p2-full-split` (completed latest version).",
        f"- Locked manifest SHA-256: `{EXPECTED_MANIFEST}`; source test was not opened.",
        "- Source manifest: 15,034 train / 477 validation images. Four known train counterparts (2 target boxes) were removed before training, leaving 15,030 train images / 8,223 target boxes; primary validation remains 477 images / 215 target boxes.",
        "- Secondary sensitivity cohort: 473 validation images, excluding four known validation counterpart images; it is a subset of the same development validation, not an independent test.",
        "- No patient IDs are available. Patient independence and clinical correctness/completeness of source-negative labels are unverified. Validation has been reused during model development.",
        "",
        "## Matched architecture comparison",
        "",
        "Both arms used the same YOLOv8s pretrained initialization, seed 42, image size 960, batch 8 per T4 GPU, AdamW, augmentation and training recipe. The P2 arm adds a stride-4 detection head (strides 4/8/16/32); the standard arm uses the default YOLOv8 detection heads. The 8-hour epoch-boundary guard stopped the runs at 41 standard / 42 P2 epochs, below the 50-epoch cap. Parallel training time in the saved summary is 8.182 hours. Both best checkpoints were re-evaluated with the same Ultralytics 8.4.183 evaluator/settings on both cohorts.",
        "",
        "| Cohort | Model | Images | Precision | Recall | mAP50 | mAP50-95 |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for cohort, label, count in (
        ("full_primary", "Primary fixed validation", 477),
        ("known_pairs_excluded_secondary", "Known-pair sensitivity subset", 473),
    ):
        for arm, name in (("YOLOv8s standard", "YOLOv8s standard"), ("YOLOv8s-P2", "YOLOv8s-P2")):
            row = metrics[(arm, cohort)]
            rows.append(
                f"| {label} | {name} | {count} | {pct(row['metrics/precision(B)'])} | {pct(row['metrics/recall(B)'])} | {pct(row['metrics/mAP50(B)'])} | {pct(row['metrics/mAP50-95(B)'])} |"
            )
    rows += [
        "",
        "## Effect of the P2 head on primary validation",
        "",
        "| Metric | P2 minus standard |",
        "|---|---:|",
        f"| Precision | {delta['metrics/precision(B)']:+.2f} pp |",
        f"| Recall | {delta['metrics/recall(B)']:+.2f} pp |",
        f"| mAP50 | {delta['metrics/mAP50(B)']:+.2f} pp |",
        f"| mAP50-95 | {delta['metrics/mAP50-95(B)']:+.2f} pp |",
        "",
        "On the sensitivity subset, P2 minus standard is "
        f"{(sens_p2['metrics/mAP50(B)']-sens_std['metrics/mAP50(B)'])*100:+.2f} pp mAP50 and "
        f"{(sens_p2['metrics/mAP50-95(B)']-sens_std['metrics/mAP50-95(B)'])*100:+.2f} pp mAP50-95, the same direction as the primary cohort.",
        "",
        "## Decision and limits",
        "",
        "Do not promote the P2 head: on the unchanged 477-image primary cohort it is lower by 4.33 pp mAP50 and 0.85 pp mAP50-95. It raises recall by 2.63 pp but loses 7.52 pp precision. The result is a negative architecture ablation, not evidence that all P2 designs fail.",
        "",
        "The current project reference remains YOLO11s@640 at 55.10% mAP50 / 22.62% mAP50-95 on the same full validation (see `SPACING_PAPER_RECIPE_RESULTS_2026-11-22.md`). The standard YOLOv8s@960 arm scored 53.48% / 20.95%, and P2 scored 49.15% / 20.10%; the higher-resolution P2 architecture did not beat the existing reference. These are research-set metrics, not clinical or patient-independent performance.",
        "",
        "## Artifacts",
        "",
        "- Collected checkpoints, training curves/logs, summary and SHA receipt: [`data/runs/spacing_p2_full_split_20261122_v1`](../../../data/runs/spacing_p2_full_split_20261122_v1/)",
        "- Notebook: [`16_47_spacing_yolov8_p2_full_split.ipynb`](../../../notebooks/alignment/16_47_spacing_yolov8_p2_full_split.ipynb)",
    ]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"Verified checkpoint hashes: {EXPECTED_WEIGHTS}")
    print(f"Collected {len(receipt['collected_files'])} files under {DEST}")
    print(f"Report: {REPORT}")


if __name__ == "__main__":
    main()
