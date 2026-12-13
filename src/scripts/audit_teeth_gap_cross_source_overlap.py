"""Screen train-only teeth-gap add-on images against locked visible-alignment train/val."""
from __future__ import annotations

import hashlib
import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
ADDON_MANIFEST = ROOT / "docs/reports/alignment/teeth_gap_v1/manifest.csv"
ADDON_ROOT = ROOT / "data/processed/teeth_gap_v1_screened2"
BASE_ARCHIVE = ROOT / "data/raw/alignment/Dental.v1-dataset-version-2.yolov8.zip"
BASE_MANIFEST = ROOT / "data/manifests/alignment_visible_v2_manifest.csv"
REPORT = ROOT / "docs/reports/alignment/teeth_gap_cross_source_overlap_2026-11-23"
EXPECTED_BASE_SHA = "38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b"
EXPECTED_ADDON_SHA = "091923e87bbcd4aa5cd1eb93aa6ab0ee72ff3b522eb451c603ebb04d95abba98"


def phash(raw: bytes) -> int:
    with Image.open(io.BytesIO(raw)) as image:
        image = ImageOps.exif_transpose(image).convert("L").resize((32, 32))
        array = np.asarray(image, dtype=np.float32)
    dct = np.asarray(Image.fromarray(array).convert("L"))  # preserve a deterministic uint8 source
    import cv2

    coeff = cv2.dct(dct.astype(np.float32))[:8, :8].ravel()[1:]
    bits = coeff > np.median(coeff)
    value = 0
    for bit in bits:
        value = (value << 1) | int(bit)
    return value


def flip_aware_hashes(raw: bytes) -> tuple[int, int]:
    with Image.open(io.BytesIO(raw)) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        normal = image.copy()
        mirrored = ImageOps.mirror(image)
        return phash_bytes(normal), phash_bytes(mirrored)


def phash_bytes(image: Image.Image) -> int:
    import cv2

    gray = np.asarray(image.convert("L").resize((32, 32)), dtype=np.float32)
    coeff = cv2.dct(gray)[:8, :8].ravel()[1:]
    bits = coeff > np.median(coeff)
    value = 0
    for bit in bits:
        value = (value << 1) | int(bit)
    return value


def main() -> None:
    import cv2  # noqa: F401 - validates image decoder/runtime availability

    assert hashlib.sha256(BASE_MANIFEST.read_bytes()).hexdigest() == EXPECTED_BASE_SHA
    addon_manifest = pd.read_csv(ADDON_MANIFEST, dtype={"output_image": str})
    assert hashlib.sha256((ROOT / "data/raw/alignment_external/teeth_gap_v1/original.zip").read_bytes()).hexdigest() == EXPECTED_ADDON_SHA
    addon = addon_manifest.loc[addon_manifest["split"] == "train"].copy()
    assert len(addon) == 119 and addon["group"].nunique() == 57 and int(addon["boxes"].sum()) == 216

    base_records: list[dict[str, object]] = []
    base_manifest = pd.read_csv(BASE_MANIFEST, dtype={"sample_id": str})
    expected_rows = base_manifest.loc[base_manifest["split"].isin(["train", "valid"])]
    expected_by_hash = {row.image_sha256: row for row in expected_rows.itertuples()}
    with zipfile.ZipFile(BASE_ARCHIVE) as archive:
        for member in archive.infolist():
            if member.is_dir() or not member.filename.startswith(("train/images/", "valid/images/")):
                continue
            raw = archive.read(member)
            digest = hashlib.sha256(raw).hexdigest()
            row = expected_by_hash.get(digest)
            if row is None:
                continue
            normal_hash, mirrored_hash = flip_aware_hashes(raw)
            base_records.append({
                "sample_id": row.sample_id,
                "split": row.split,
                "archive_path": member.filename,
                "sha256": digest,
                "phash": normal_hash,
                "phash_flip": mirrored_hash,
            })

    assert len(base_records) == len(expected_rows) == 15511, len(base_records)
    records = []
    for row in addon.itertuples():
        source_path = ADDON_ROOT / "train/images" / row.output_image
        raw = source_path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        assert digest == row.image_sha256, row.output_image
        normal_hash, mirrored_hash = flip_aware_hashes(raw)
        best_distance = 64
        best_match = None
        for base in base_records:
            distance = min((normal_hash ^ int(base["phash"])).bit_count(),
                           (normal_hash ^ int(base["phash_flip"])).bit_count(),
                           (mirrored_hash ^ int(base["phash"])).bit_count(),
                           (mirrored_hash ^ int(base["phash_flip"])).bit_count())
            if distance < best_distance:
                best_distance = distance
                best_match = base
        records.append({
            "addon_image": row.output_image,
            "addon_sha256": digest,
            "addon_group": row.group,
            "addon_source_split": row.source_split,
            "boxes": row.boxes,
            "nearest_base_phash_distance": best_distance,
            "nearest_base_split": best_match["split"] if best_match else "",
            "nearest_base_sample": best_match["sample_id"] if best_match else "",
            "nearest_base_path": best_match["archive_path"] if best_match else "",
            "overlap_status": "quarantine_candidate" if best_distance <= 5 else "no_phash_candidate",
        })

    result = pd.DataFrame(records)
    group_summary = result.groupby("addon_group").agg(
        images=("addon_image", "size"), boxes=("boxes", "sum"),
        min_distance=("nearest_base_phash_distance", "min"),
    ).reset_index()
    group_summary["overlap_status"] = np.where(group_summary["min_distance"] <= 5,
                                                "quarantine_candidate", "no_phash_candidate")
    REPORT.mkdir(parents=True, exist_ok=True)
    result.to_csv(REPORT / "train_image_matches.csv", index=False)
    group_summary.to_csv(REPORT / "train_group_decisions.csv", index=False)
    summary = {
        "addon_manifest_sha256": hashlib.sha256(ADDON_MANIFEST.read_bytes()).hexdigest(),
        "addon_source_archive_sha256": EXPECTED_ADDON_SHA,
        "base_manifest_sha256": EXPECTED_BASE_SHA,
        "base_source_archive_sha256": hashlib.sha256(BASE_ARCHIVE.read_bytes()).hexdigest(),
        "addon_train_images": len(result),
        "addon_train_groups": int(group_summary.shape[0]),
        "addon_train_boxes": int(result["boxes"].sum()),
        "base_train_valid_images_screened": len(base_records),
        "base_source_test_opened": False,
        "candidate_image_pairs_distance_le_5": int((result["nearest_base_phash_distance"] <= 5).sum()),
        "candidate_groups_distance_le_5": int((group_summary["min_distance"] <= 5).sum()),
        "candidate_groups_by_nearest_base_split": group_summary.loc[group_summary["min_distance"] <= 5].groupby("min_distance").size().to_dict(),
        "method": "exact SHA-256 provenance plus flip-aware 63-bit pHash nearest-neighbor screen; pHash <= 5 is a conservative review/exclusion candidate, not proof of duplication",
        "limitations": ["No source test was opened.", "No patient IDs are verified.", "No pHash match does not prove independence.", "No label semantics or clinical correctness were reviewed by this script."],
    }
    (REPORT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
