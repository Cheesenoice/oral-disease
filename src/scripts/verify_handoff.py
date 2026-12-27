"""Check a research checkout, without loading pickle files or contacting services."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = Path("clinic-system/android-app")
LABELS = {"caries", "gingiva", "calculus", "crowding", "spacing"}


def read(path):
    return json.loads((ROOT / path).read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", action="store_true", help="also check selected Git LFS files")
    parser.add_argument("--originals", type=Path, help="directory containing the restored data/raw tree")
    parser.add_argument("--archive", action="store_true", help="check the original training paths too")
    args = parser.parse_args()
    failures = []
    checked = 0

    def check(path, expected, base=ROOT):
        nonlocal checked
        full = base / path
        checked += 1
        if not full.is_file():
            failures.append(f"missing: {path}")
            return
        with full.open("rb") as f:
            if f.read(40).startswith(b"version https://git-lfs.github.com/spec"):
                failures.append(f"Git LFS pointer only: {path}")
                return
            f.seek(0)
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                failures.append(f"SHA-256 mismatch: {path}")

    releases = read(APP / "models/manifest.json")
    graphs = read(APP / "models/exports.json")
    if len(releases) != 5 or {r["label"] for r in releases} != LABELS or set(graphs) != LABELS:
        raise SystemExit("Unexpected label set")
    for r in releases:
        label = r["label"]
        graph = graphs[label]
        if (graph["source_sha256"], graph["source"], graph["imgsz"]) != (
            r["sha256"], r["file"], r["proposed_export_size"]
        ):
            failures.append(f"export provenance mismatch: {label}")
        check(APP / f"app/src/main/assets/{label}.onnx", graph["onnx_sha256"])
        if args.weights:
            check(APP / r["file"], r["sha256"])
        if args.archive:
            check(r["archive"], r["sha256"])
    if args.weights:
        for p, digest in read("docs/handoff/transfer.json").items():
            check(p, digest)
    for task in ("caries", "gum"):
        lock = read(f"data/manifests/{task}.lock.json")
        if task == "caries":
            check("src/configs/label_mappings.json", lock["settings"]["mapping_sha256"])
            check("docs/reports/data_preparation/audit_records.jsonl", lock["settings"]["audit_sha256"])
        for stage, key in (("normalized", "manifest_sha256"), ("splits", "splits_sha256")):
            check(f"data/manifests/{task}.{stage}.csv", lock[key])
    for path, digest in read("docs/handoff/inputs.json").items():
        check(path, digest)
    for row in read("docs/handoff/kaggle.json")["runs"]:
        if row["notebook"] and not (ROOT / row["notebook"]).is_file():
            failures.append(f"missing notebook: {row['notebook']}")
    if args.originals:
        for path, item in read("docs/handoff/originals.json").items():
            check(path, item["sha256"], args.originals)
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"Verified {checked} SHA-256 checks and the local Kaggle notebook references.")


if __name__ == "__main__":
    main()
