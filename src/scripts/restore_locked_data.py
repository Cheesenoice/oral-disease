"""Rebuild D1/D2 from original archives and the saved, approved annotation audit."""
from pathlib import Path
import argparse
import json
import pandas as pd

from dentalselfie.acquire import digest
from dentalselfie.research import extract_sources, prepare_task, validate_prepared


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extracted", action="store_true",
                        help="Use already extracted source files and verify the retained image/label hashes")
    args = parser.parse_args()
    root = Path.cwd().resolve()
    evidence = root / "docs/reports/data_preparation"
    audit = evidence / "audit_records.jsonl"
    if not args.extracted:
        archives = json.loads((root / "docs/handoff/originals.json").read_bytes())
        for name in ("data/raw/caries/Dataset.zip", "data/raw/gum/Dataset.rar"):
            if digest(root / name) != archives[name]["sha256"]:
                raise ValueError(f"Unexpected source archive: {name}")
        print(extract_sources(root))
    records = pd.read_json(audit, lines=True)
    selected = records[records.eligible].copy()
    frames = []
    for task in ("caries", "gum"):
        if not (root / f"data/manifests/{task}.lock.json").is_file():
            raise FileNotFoundError(f"Restore the {task} lock from Git before running this script")
        frames.append(prepare_task(root, task, selected, audit))
    pairs = pd.read_csv(evidence / "duplicate_candidates.csv")
    print(validate_prepared(root, pd.concat(frames, ignore_index=True), pairs))


if __name__ == "__main__":
    main()
