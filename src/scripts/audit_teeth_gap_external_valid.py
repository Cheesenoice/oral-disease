"""Screen teeth-gap source validation images for overlap with project development images.

The source test split is never opened. This script reports hash and perceptual-hash
evidence only; absence of a match does not establish patient independence.
"""
from __future__ import annotations

import hashlib
import io
import json
import zipfile
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
ADDON_ROOT = ROOT / "data/processed/teeth_gap_v1_screened2"
ADDON_MANIFEST = ROOT / "docs/reports/alignment/teeth_gap_v1/manifest.csv"
ADDON_ARCHIVE = ROOT / "data/raw/alignment_external/teeth_gap_v1/original.zip"
BASE_ARCHIVE = ROOT / "data/raw/alignment/Dental.v1-dataset-version-2.yolov8.zip"
BASE_MANIFEST = ROOT / "data/manifests/alignment_visible_v2_manifest.csv"
OUT = ROOT / "data/runs/teeth_gap_external_valid_overlap_20261123"
EXPECTED_ADDON_ARCHIVE_SHA = "091923e87bbcd4aa5cd1eb93aa6ab0ee72ff3b522eb451c603ebb04d95abba98"
EXPECTED_BASE_MANIFEST_SHA = "38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b"
EXPECTED_ADDON_MANIFEST_SHA = "9c413bc2f2e811c22fb3e31f46f7ce584840fca75c5d6b99372ce17f1cb94036"


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def hashes(raw: bytes) -> tuple[int, int]:
    with Image.open(io.BytesIO(raw)) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        vals = []
        for view in (image, ImageOps.mirror(image)):
            gray = np.asarray(view.convert("L").resize((32, 32)), dtype=np.float32)
            coeff = cv2.dct(gray)[:8, :8].ravel()[1:]
            bits = coeff > np.median(coeff)
            value = 0
            for bit in bits:
                value = (value << 1) | int(bit)
            vals.append(value)
    return vals[0], vals[1]


def main() -> None:
    assert sha256(ADDON_ARCHIVE.read_bytes()) == EXPECTED_ADDON_ARCHIVE_SHA
    assert sha256(BASE_MANIFEST.read_bytes()) == EXPECTED_BASE_MANIFEST_SHA
    addon_manifest = pd.read_csv(ADDON_MANIFEST, dtype={"output_image": str})
    assert sha256(ADDON_MANIFEST.read_bytes()) == EXPECTED_ADDON_MANIFEST_SHA
    source_valid = addon_manifest.loc[addon_manifest["split"].eq("valid")].copy()
    source_train = addon_manifest.loc[addon_manifest["split"].eq("train")].copy()
    assert len(source_valid) == 22 and source_valid["group"].nunique() == 14
    assert len(source_train) == 119 and source_train["group"].nunique() == 57
    assert not addon_manifest["source_split"].eq("test").any()

    base_manifest = pd.read_csv(BASE_MANIFEST, dtype={"sample_id": str})
    base_rows = base_manifest.loc[base_manifest["split"].isin(["train", "valid"])]
    by_sha = {r.image_sha256: r for r in base_rows.itertuples(index=False)}
    base_hashes: list[dict[str, object]] = []
    with zipfile.ZipFile(BASE_ARCHIVE) as archive:
        for member in archive.infolist():
            if member.is_dir() or not member.filename.startswith(("train/images/", "valid/images/")):
                continue
            raw = archive.read(member)
            digest = sha256(raw)
            row = by_sha.get(digest)
            if row is not None:
                normal, mirrored = hashes(raw)
                base_hashes.append({
                    "sample_id": row.sample_id,
                    "split": row.split,
                    "sha256": digest,
                    "normal": normal,
                    "mirrored": mirrored,
                    "archive_path": member.filename,
                })
    assert len(base_hashes) == 15511

    train_hashes: list[dict[str, object]] = []
    for row in source_train.itertuples(index=False):
        path = ADDON_ROOT / "train/images" / row.output_image
        raw = path.read_bytes()
        assert sha256(raw) == row.image_sha256
        normal, mirrored = hashes(raw)
        train_hashes.append({"group": row.group, "normal": normal, "mirrored": mirrored})

    rows: list[dict[str, object]] = []
    for row in source_valid.itertuples(index=False):
        path = ADDON_ROOT / "valid/images" / row.output_image
        raw = path.read_bytes()
        assert sha256(raw) == row.image_sha256
        normal, mirrored = hashes(raw)
        all_refs = [("project", ref) for ref in base_hashes]
        all_refs += [("addon_train", ref) for ref in train_hashes]
        best = (65, None, None)
        for kind, ref in all_refs:
            distance = min(
                (normal ^ int(ref["normal"])).bit_count(),
                (normal ^ int(ref["mirrored"])).bit_count(),
                (mirrored ^ int(ref["normal"])).bit_count(),
                (mirrored ^ int(ref["mirrored"])).bit_count(),
            )
            if distance < best[0]:
                best = (distance, kind, ref)
        rows.append({
            "source_image": row.output_image,
            "source_group": row.group,
            "source_boxes": row.boxes,
            "source_positive_only": True,
            "sha256": row.image_sha256,
            "nearest_split": best[1] if best[2] else "",
            "nearest_ref": (best[2].get("sample_id", best[2].get("group", "")) if best[2] else ""),
            "phash_flip_hamming": best[0],
            "review_candidate_le_5": best[0] <= 5,
        })

    matches = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    matches.to_csv(OUT / "external_valid_matches.csv", index=False)
    summary = {
        "source_archive_sha256": EXPECTED_ADDON_ARCHIVE_SHA,
        "addon_manifest_sha256": EXPECTED_ADDON_MANIFEST_SHA,
        "base_manifest_sha256": EXPECTED_BASE_MANIFEST_SHA,
        "source_valid_images": len(source_valid),
        "source_valid_groups": int(source_valid.group.nunique()),
        "source_valid_boxes": int(source_valid.boxes.sum()),
        "source_train_images": len(source_train),
        "source_train_groups": int(source_train.group.nunique()),
        "base_train_valid_images_screened": len(base_hashes),
        "source_train_images_screened": len(train_hashes),
        "minimum_flip_aware_phash_distance": int(matches.phash_flip_hamming.min()),
        "pairs_le_5": int(matches.review_candidate_le_5.sum()),
        "source_test_opened": False,
        "patient_independence_verified": False,
        "limitations": [
            "Source validation contains only positive images; it cannot measure image-level specificity.",
            "pHash screening is not proof of patient independence or absence of all near-duplicates.",
            "Source labels have not been clinically adjudicated.",
            "Do not pool this positive-only cohort with the locked primary validation mAP.",
        ],
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
