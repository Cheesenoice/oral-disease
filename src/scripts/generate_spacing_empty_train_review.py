"""Create a reproducible train-only visual audit of target-empty spacing labels.

The output is a review aid, not a relabeling operation. It never reads validation
or test images and does not alter the source archive or project manifests.
"""
from __future__ import annotations

import csv
import ast
import hashlib
import json
import random
import zipfile
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "data/raw/alignment/Dental.v1-dataset-version-2.yolov8.zip"
MANIFEST = ROOT / "data/manifests/alignment_visible_v2_manifest.csv"
OUTPUT = ROOT / "docs/reports/alignment/spacing_train_empty_review_20261124"
EXPECTED_ARCHIVE_SHA256 = "5ba4fc0888d5ef007e3ae826ca7bbd12c254e77ddf7cf66babe48d1d4597e2b6"
EXPECTED_MANIFEST_SHA256 = "38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b"
SEED = 20261124
PER_STRATUM = 24
CELL_W, CELL_H = 320, 360
COLS, ROWS = 3, 4


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def target_class_ids(zf: zipfile.ZipFile) -> tuple[str, str]:
    """Read class IDs from the source's ordered YAML class list."""
    yaml_path = next((n for n in zf.namelist() if n.lower().endswith("data.yaml")), None)
    if yaml_path is None:
        raise FileNotFoundError("Source archive does not contain data.yaml")
    text = zf.read(yaml_path).decode("utf-8", errors="replace")
    names_line = next((line.strip() for line in text.splitlines() if line.strip().startswith("names:")), None)
    if names_line is None:
        raise ValueError("Could not parse source class names")
    names = ast.literal_eval(names_line.split(":", 1)[1].strip())
    if names[6] != "gap_or_spacing" or names[8] != "malposition_present":
        raise ValueError(f"Unexpected source class schema: spacing={names[6]!r}, malposition={names[8]!r}")
    return "6", "8"


def read_yolo_boxes(raw: bytes, class_ids: tuple[str, str]) -> list[tuple[str, float, float, float, float]]:
    boxes = []
    for line in raw.decode("utf-8").splitlines():
        fields = line.split()
        if not fields:
            continue
        if len(fields) != 5:
            raise ValueError(f"Malformed YOLO row: {line!r}")
        cls, xc, yc, bw, bh = fields
        if cls not in class_ids:
            continue
        vals = tuple(map(float, (xc, yc, bw, bh)))
        if not all(0.0 <= v <= 1.0 for v in vals):
            raise ValueError(f"Non-normalized box: {line!r}")
        boxes.append((cls, *vals))
    return boxes


def select_group_distinct(frame: pd.DataFrame, seed: int, n: int) -> pd.DataFrame:
    rng = random.Random(seed)
    rows = list(frame.to_dict("records"))
    rng.shuffle(rows)
    chosen, groups = [], set()
    for row in rows:
        group = str(row["group_id_sha256_20"])
        if group in groups:
            continue
        chosen.append(row)
        groups.add(group)
        if len(chosen) == n:
            break
    if len(chosen) != n:
        raise ValueError(f"Only found {len(chosen)} distinct groups; required {n}")
    return pd.DataFrame(chosen)


def render_cell(zf: zipfile.ZipFile, row: dict, source_paths: dict, gap_cls: str, mal_cls: str) -> Image.Image:
    image_raw = zf.read(source_paths["image_member"])
    if sha256_bytes(image_raw) != row["image_sha256"]:
        raise ValueError(f"Image hash mismatch: {row['sample_id']}")
    # Source IDs differ from the normalized 0/1 labels in the frozen manifest.
    label_raw = zf.read(source_paths["label_member"])
    with Image.open(__import__("io").BytesIO(image_raw)) as im:
        im = im.convert("RGB")
        w, h = im.size
        canvas = Image.new("RGB", (CELL_W, CELL_H), "white")
        preview = ImageOps.contain(im, (CELL_W - 12, CELL_H - 58))
        left = (CELL_W - preview.width) // 2
        top = 6
        canvas.paste(preview, (left, top))
        sx, sy = preview.width / w, preview.height / h
        draw = ImageDraw.Draw(canvas)
        for cls, xc, yc, bw, bh in read_yolo_boxes(label_raw, (gap_cls, mal_cls)):
            x1 = left + (xc - bw / 2) * w * sx
            y1 = top + (yc - bh / 2) * h * sy
            x2 = left + (xc + bw / 2) * w * sx
            y2 = top + (yc + bh / 2) * h * sy
            color = (220, 40, 40) if cls == gap_cls else (0, 145, 220)
            draw.rectangle((x1, y1, x2, y2), outline=color, width=3)
        text_y = CELL_H - 48
        draw.text((6, text_y), f"{row['audit_stratum']} | {row['sample_id']}", fill="black")
        draw.text(
            (6, text_y + 18),
            f"spacing=0; malposition={int(row['malposition_boxes'])}; train only",
            fill="black",
        )
        return canvas


def main() -> None:
    if sha256_file(ARCHIVE) != EXPECTED_ARCHIVE_SHA256:
        raise ValueError("Source archive checksum mismatch")
    if sha256_file(MANIFEST) != EXPECTED_MANIFEST_SHA256:
        raise ValueError("Frozen manifest checksum mismatch")
    manifest = pd.read_csv(MANIFEST, dtype={"sample_id": str})
    train = manifest.loc[manifest["split"].eq("train")].copy()
    assert len(train) == 15034
    assert not manifest.loc[~manifest["split"].eq("train")].empty
    has_other = train.loc[
        train["gap_or_spacing_boxes"].eq(0) & train["malposition_boxes"].gt(0)
    ]
    fully_empty = train.loc[train["target_boxes"].eq(0)]
    a = select_group_distinct(has_other, SEED, PER_STRATUM)
    b = select_group_distinct(fully_empty, SEED + 1, PER_STRATUM)
    a["audit_stratum"] = "spacing_empty_malposition_present"
    b["audit_stratum"] = "all_project_targets_empty"
    selected = pd.concat([a, b], ignore_index=True)
    assert len(selected) == 2 * PER_STRATUM
    assert selected["sample_id"].is_unique
    assert selected["group_id_sha256_20"].is_unique
    assert selected["split"].eq("train").all()

    OUTPUT.mkdir(parents=True, exist_ok=True)
    records = []
    with zipfile.ZipFile(ARCHIVE) as zf:
        gap_cls, mal_cls = target_class_ids(zf)
        # Build a hash index from TRAIN paths only. Validation and test images
        # are not read or inspected by this train-only review.
        source_by_hash = {}
        for member in zf.namelist():
            normalized = member.replace("\\", "/")
            if "/train/images/" not in f"/{normalized}" or not normalized.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                continue
            image_raw = zf.read(member)
            digest = sha256_bytes(image_raw)
            label_member = normalized.replace("/images/", "/labels/", 1)
            label_member = str(Path(label_member).with_suffix(".txt")).replace("\\", "/")
            if label_member not in zf.namelist():
                raise FileNotFoundError(f"No label paired with {member}")
            source_by_hash.setdefault(digest, []).append({"image_member": member, "label_member": label_member})
        if sum(len(items) for items in source_by_hash.values()) != 15034:
            raise ValueError("Source train file count changed from the frozen audit")
        missing = [r["sample_id"] for r in train.to_dict("records") if r["image_sha256"] not in source_by_hash]
        if missing:
            raise ValueError(f"Frozen train manifest has {len(missing)} image contents missing from source train")
        for row in selected.to_dict("records"):
            matches = []
            for paths in source_by_hash[row["image_sha256"]]:
                boxes = read_yolo_boxes(zf.read(paths["label_member"]), (gap_cls, mal_cls))
                gap_count = sum(cls == gap_cls for cls, *_ in boxes)
                mal_count = sum(cls == mal_cls for cls, *_ in boxes)
                if gap_count == int(row["gap_or_spacing_boxes"]) and mal_count == int(row["malposition_boxes"]):
                    matches.append(paths)
            if not matches:
                raise ValueError(f"No source label agrees with frozen target counts: {row['sample_id']}")
            paths = matches[0]
            row["source_image_member"] = paths["image_member"]
            row["source_label_member"] = paths["label_member"]
            records.append(row)
        for page_start in range(0, len(records), COLS * ROWS):
            page = Image.new("RGB", (COLS * CELL_W, ROWS * CELL_H), "#e9edf2")
            batch = records[page_start : page_start + COLS * ROWS]
            for offset, row in enumerate(batch):
                cell = render_cell(zf, row, {"image_member": row["source_image_member"], "label_member": row["source_label_member"]}, gap_cls, mal_cls)
                x = (offset % COLS) * CELL_W
                y = (offset // COLS) * CELL_H
                page.paste(cell, (x, y))
            page_number = page_start // (COLS * ROWS) + 1
            page.save(OUTPUT / f"train_empty_review_{page_number:02d}.jpg", quality=90)

    selection_path = OUTPUT / "selection_manifest.csv"
    pd.DataFrame(records)[
        ["sample_id", "group_id_sha256_20", "split", "audit_stratum", "image", "label",
         "image_sha256", "label_sha256", "gap_or_spacing_boxes", "malposition_boxes", "target_boxes",
         "source_image_member", "source_label_member"]
    ].to_csv(selection_path, index=False)
    summary = {
        "purpose": "blind train-only visual triage for possible missing spacing labels",
        "seed": SEED,
        "source_archive_sha256": EXPECTED_ARCHIVE_SHA256,
        "source_archive_note": "The archive-container SHA differs from an older workspace note; the frozen manifest's 15034 train image bytes are individually matched against this archive, and selected source label counts are checked against the frozen manifest.",
        "frozen_manifest_sha256": EXPECTED_MANIFEST_SHA256,
        "selected_images": len(records),
        "selected_distinct_groups": int(selected["group_id_sha256_20"].nunique()),
        "source_train_exact_duplicate_groups": 5,
        "selection": {
            "spacing_empty_malposition_present": PER_STRATUM,
            "all_project_targets_empty": PER_STRATUM,
        },
        "split_guard": "all selected rows are from train; validation and test were not opened",
        "annotations_changed": False,
        "clinical_adjudication": False,
        "review_sheet_count": (len(records) + COLS * ROWS - 1) // (COLS * ROWS),
        "selection_manifest_sha256": sha256_file(selection_path),
        "caveat": "empty source labels are unverified; this sample is a triage aid, not an error-rate estimate",
    }
    (OUTPUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
