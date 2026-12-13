"""Index the public MetaDent Hugging Face rows API without downloading images."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / ".venv/work/metadent_index_audit"
PARTS = WORK / "parts"
SUMMARY = ROOT / "docs/reports/alignment/metadent_public_index_audit_2026-11-24.json"
DATASET = "dengwenhui/MetaDent"
TOTAL_ROWS = 60_669
PAGE_SIZE = 100
BASE_URL = "https://datasets-server.huggingface.co/rows"


def fetch_page(offset: int) -> list[dict]:
    query = urlencode(
        {
            "dataset": DATASET,
            "config": "default",
            "split": "train",
            "offset": offset,
            "length": min(PAGE_SIZE, TOTAL_ROWS - offset),
        }
    )
    url = f"{BASE_URL}?{query}"
    for attempt in range(5):
        try:
            with urlopen(url, timeout=35) as response:
                payload = json.load(response)
            if payload.get("num_rows_total") != TOTAL_ROWS:
                raise RuntimeError(f"Unexpected total at offset {offset}: {payload.get('num_rows_total')}")
            # Keep only metadata; cached asset URLs contain expiring signed query strings.
            rows = []
            for wrapped in payload["rows"]:
                row = wrapped["row"]
                rows.append(
                    {
                        "row_idx": wrapped["row_idx"],
                        "filename": row["filename"],
                        "source": row["source"],
                        "height": row["height"],
                        "width": row["width"],
                        "image_type": row["image_type"],
                        "contains_eye": row["contains_eye"],
                        "contains_nose": row["contains_nose"],
                    }
                )
            return rows
        except (HTTPError, URLError, TimeoutError, RuntimeError, ValueError, KeyError) as error:
            if attempt == 4:
                raise RuntimeError(f"Failed page at offset {offset}: {error}") from error
            time.sleep(2 ** attempt)
    raise AssertionError("Unreachable retry state")


def main() -> None:
    PARTS.mkdir(parents=True, exist_ok=True)
    offsets = list(range(0, TOTAL_ROWS, PAGE_SIZE))
    missing = []
    for offset in offsets:
        part = PARTS / f"{offset:06d}.json"
        if not part.exists():
            missing.append(offset)

    failures = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = {pool.submit(fetch_page, offset): offset for offset in missing}
        for index, future in enumerate(as_completed(jobs), start=1):
            offset = jobs[future]
            try:
                rows = future.result()
                (PARTS / f"{offset:06d}.json").write_text(json.dumps(rows), encoding="utf-8")
            except Exception as error:  # preserve failure evidence for a resumable retry
                failures.append({"offset": offset, "error": str(error)})
            if index % 25 == 0 or index == len(jobs):
                print(f"Fetched {index}/{len(jobs)} pages; failures={len(failures)}", flush=True)

    all_rows = []
    for offset in offsets:
        part = PARTS / f"{offset:06d}.json"
        if part.exists():
            all_rows.extend(json.loads(part.read_text(encoding="utf-8")))
        else:
            failures.append({"offset": offset, "error": "missing page"})

    by_source: dict[str, int] = {}
    for row in all_rows:
        by_source[row["source"]] = by_source.get(row["source"], 0) + 1
    ds1 = [row for row in all_rows if row["source"] == "DS1"]
    summary = {
        "dataset": DATASET,
        "dataset_revision": "5de373b30fdd82703524927d67aa2db50c802409",
        "rows_indexed": len(all_rows),
        "expected_rows": TOTAL_ROWS,
        "source_counts": by_source,
        "ds1_rows": len(ds1),
        "ds1_image_type_counts": _counts(ds1, "image_type"),
        "ds1_contains_eye": sum(bool(row["contains_eye"]) for row in ds1),
        "ds1_contains_nose": sum(bool(row["contains_nose"]) for row in ds1),
        "ds1_dimensions": {
            "min_width": min((row["width"] for row in ds1), default=None),
            "max_width": max((row["width"] for row in ds1), default=None),
            "min_height": min((row["height"] for row in ds1), default=None),
            "max_height": max((row["height"] for row in ds1), default=None),
        },
        "failures": failures,
        "images_downloaded": False,
        "source_test_opened": False,
    }
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if failures or len(all_rows) != TOTAL_ROWS:
        raise SystemExit(2)


def _counts(rows: list[dict], key: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        value = str(row[key])
        counts[value] = counts.get(value, 0) + 1
    return counts


if __name__ == "__main__":
    main()
