"""Perceptual-overlap screen for OCCLSAL versus locked visible-alignment data.

Only train/valid image members and train/valid COCO annotation files are read.
The Dental source test partition is not opened or used.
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


ROOT = Path.cwd()
BASE_ZIP = ROOT / "data/raw/alignment/Dental.v1-dataset-version-2.yolov8.zip"
OCCLSAL_ZIP = ROOT / "data/raw/alignment_roboflow/OCCLSAL_ORTHO_AI_v3.coco.zip"
OUT = ROOT / "docs/reports/alignment/occls_spacing_overlap"
OUT.mkdir(parents=True, exist_ok=True)
cv2.setNumThreads(1)


def image_hashes(payload: bytes) -> tuple[str, int, int]:
    with Image.open(io.BytesIO(payload)) as opened:
        image = ImageOps.exif_transpose(opened).convert("RGB")
        width, height = image.size
        gray = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2GRAY)
        resized = cv2.resize(gray, (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32)
        low = cv2.dct(resized)[:8, :8].ravel()[1:]
        phash = np.packbits(low > np.median(low))
        flipped = cv2.flip(gray, 1)
        resized_flip = cv2.resize(flipped, (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32)
        low_flip = cv2.dct(resized_flip)[:8, :8].ravel()[1:]
        phash_flip = np.packbits(low_flip > np.median(low_flip))
    # Store both hashes packed into two 64-bit integers.
    return hashlib.sha256(payload).hexdigest(), int.from_bytes(phash.tobytes(), "big"), int.from_bytes(phash_flip.tobytes(), "big")


def hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def hamming_array(values: np.ndarray, value: int, byte_lut: np.ndarray) -> np.ndarray:
    difference = np.bitwise_xor(values, np.uint64(value))
    distance = np.zeros(len(values), dtype=np.uint8)
    for shift in range(0, 64, 8):
        distance += byte_lut[((difference >> shift) & 0xFF).astype(np.uint8)]
    return distance


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def oriented_sift_match(a_bytes: bytes, b_bytes: bytes) -> dict:
    def variants(data: bytes):
        image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)
        if image is None:
            raise ValueError("Could not decode candidate image")
        return [image, cv2.flip(image, 1)]

    detector = cv2.SIFT_create(nfeatures=1600)
    matcher = cv2.BFMatcher(cv2.NORM_L2)
    best = {"ratio_matches": 0, "homography_inliers": 0, "inlier_fraction": 0.0}
    for image_a in variants(a_bytes):
        kp_a, des_a = detector.detectAndCompute(image_a, None)
        if des_a is None or len(kp_a) < 4:
            continue
        for image_b in variants(b_bytes):
            kp_b, des_b = detector.detectAndCompute(image_b, None)
            if des_b is None or len(kp_b) < 4:
                continue
            pairs = matcher.knnMatch(des_a, des_b, k=2)
            good = [m for m, n in pairs if m.distance < 0.75 * n.distance]
            inliers = 0
            if len(good) >= 4:
                points_a = np.float32([kp_a[m.queryIdx].pt for m in good])
                points_b = np.float32([kp_b[m.trainIdx].pt for m in good])
                _, mask = cv2.findHomography(points_a, points_b, cv2.RANSAC, 5.0)
                inliers = int(mask.sum()) if mask is not None else 0
            fraction = inliers / len(good) if good else 0.0
            if (inliers, len(good)) > (best["homography_inliers"], best["ratio_matches"]):
                best = {"ratio_matches": len(good), "homography_inliers": inliers, "inlier_fraction": fraction}
    return best


def read_coco_metadata(archive: zipfile.ZipFile, split: str) -> tuple[dict, dict]:
    data = json.loads(archive.read(f"{split}/_annotations.coco.json"))
    category_by_id = {int(item["id"]): item["name"] for item in data["categories"]}
    image_by_id = {int(item["id"]): item for item in data["images"]}
    return data, {"category_by_id": category_by_id, "image_by_id": image_by_id}


def main() -> None:
    # Read only base train/valid image members. Never open test image contents.
    base_records = []
    with zipfile.ZipFile(BASE_ZIP) as base:
        base_names = [
            name for name in base.namelist()
            if name.lower().endswith((".jpg", ".jpeg", ".png"))
            and name.split("/", 1)[0] in {"train", "valid"}
            and "/images/" in name.lower()
        ]
        for index, name in enumerate(base_names, start=1):
            payload = base.read(name)
            digest, phash, phash_flip = image_hashes(payload)
            base_records.append({"source": "visible_v2", "split": name.split("/", 1)[0], "image": name,
                                 "sha256": digest, "phash": phash, "phash_flip": phash_flip})
            if index % 3000 == 0:
                print(f"Hashed visible source train/valid {index}/{len(base_names)}", flush=True)

    if len(base_records) != 15511:
        raise ValueError(f"Expected 15,511 source train/valid images, got {len(base_records)}")
    base_hashes = np.asarray([record["phash"] for record in base_records], dtype=np.uint64)
    base_flips = np.asarray([record["phash_flip"] for record in base_records], dtype=np.uint64)
    lut = np.asarray([i.bit_count() for i in range(256)], dtype=np.uint8)

    occ_records = []
    occ_boxes = []
    occ_meta = {}
    with zipfile.ZipFile(OCCLSAL_ZIP) as occ:
        for split in ("train", "valid"):
            coco, lookup = read_coco_metadata(occ, split)
            if split == "train":
                occ_meta = {"licenses": coco.get("licenses"), "info": coco.get("info"),
                            "categories": lookup["category_by_id"]}
            target_names = {"Spacing", "Midline diastema"}
            ids = {category_id for category_id, name in lookup["category_by_id"].items() if name in target_names}
            by_image: dict[int, list[dict]] = {}
            for ann in coco["annotations"]:
                if int(ann["category_id"]) in ids:
                    by_image.setdefault(int(ann["image_id"]), []).append(ann)
            for image in coco["images"]:
                name = f"{split}/{image['file_name']}"
                payload = occ.read(name)
                digest, phash, phash_flip = image_hashes(payload)
                image_boxes = by_image.get(int(image["id"]), [])
                occ_records.append({"source": "occls", "split": split, "image": name,
                                    "sha256": digest, "phash": phash, "phash_flip": phash_flip,
                                    "target_boxes": len(image_boxes),
                                    "spacing_boxes": sum(int(a["category_id"]) == next(k for k,v in lookup["category_by_id"].items() if v == "Spacing") for a in image_boxes),
                                    "diastema_boxes": sum(int(a["category_id"]) == next(k for k,v in lookup["category_by_id"].items() if v == "Midline diastema") for a in image_boxes)})
                for ann in image_boxes:
                    occ_boxes.append({"split": split, "image": name,
                                      "category": lookup["category_by_id"][int(ann["category_id"])],
                                      "bbox_xywh": ann["bbox"], "area": ann.get("area")})

    exact_hash_to_base = {}
    for record in base_records:
        exact_hash_to_base.setdefault(record["sha256"], []).append(record)

    matches = []
    for occ in occ_records:
        # Compare both normal/flipped hashes to handle mirrored intraoral photos.
        distances = np.minimum(hamming_array(base_hashes, occ["phash"], lut),
                               hamming_array(base_hashes, occ["phash_flip"], lut))
        distances = np.minimum(distances, hamming_array(base_flips, occ["phash"], lut))
        distances = np.minimum(distances, hamming_array(base_flips, occ["phash_flip"], lut))
        candidate_ids = np.where(distances <= 6)[0]
        exact = exact_hash_to_base.get(occ["sha256"], [])
        if exact and not len(candidate_ids):
            candidate_ids = np.asarray([base_records.index(exact[0])])
        for idx in candidate_ids:
            base = base_records[int(idx)]
            pair = {"occls_split": occ["split"], "occls_image": occ["image"],
                    "occls_sha256": occ["sha256"], "occls_target_boxes": occ["target_boxes"],
                    "visible_split": base["split"], "visible_image": base["image"],
                    "visible_sha256": base["sha256"], "phash_hamming": int(distances[int(idx)]),
                    "exact_bytes": occ["sha256"] == base["sha256"]}
            matches.append(pair)

    # Refine only pHash candidates with local feature matching; each source is train/valid only.
    refined = []
    with zipfile.ZipFile(BASE_ZIP) as base, zipfile.ZipFile(OCCLSAL_ZIP) as occ:
        for index, pair in enumerate(matches, start=1):
            a = occ.read(pair["occls_image"])
            b = base.read(pair["visible_image"])
            pair.update(oriented_sift_match(a, b))
            pair["review_tier"] = (
                "exact_bytes" if pair["exact_bytes"] else
                "strong_visual_match_candidate" if pair["homography_inliers"] >= 15 and pair["inlier_fraction"] >= 0.5 else
                "pHash_candidate_only"
            )
            refined.append(pair)
            if index % 50 == 0:
                print(f"Refined pHash candidates {index}/{len(matches)}", flush=True)

    pd.DataFrame(occ_records).drop(columns=["phash", "phash_flip"]).to_csv(OUT / "occls_train_valid_manifest.csv", index=False)
    pd.DataFrame(occ_boxes).to_csv(OUT / "occls_spacing_diastema_boxes.csv", index=False)
    pd.DataFrame(refined).to_csv(OUT / "occls_visible_overlap_candidates.csv", index=False)

    summary = {
        "base_archive_sha256": file_sha256(BASE_ZIP),
        "occ_archive_sha256": file_sha256(OCCLSAL_ZIP),
        "base_train_valid_images_read": len(base_records),
        "base_test_images_opened": False,
        "occls_train_images": sum(r["split"] == "train" for r in occ_records),
        "occls_valid_images": sum(r["split"] == "valid" for r in occ_records),
        "occls_test_images_opened": False,
        "occls_target_boxes": {split: sum(r["target_boxes"] for r in occ_records if r["split"] == split) for split in ["train", "valid"]},
        "occls_positive_images": {split: sum(r["target_boxes"] > 0 for r in occ_records if r["split"] == split) for split in ["train", "valid"]},
        "candidate_pairs_phash_le_6": len(matches),
        "candidate_images_occls": len({p["occls_image"] for p in refined}),
        "candidate_counts_by_occls_split": pd.Series([p["occls_split"] for p in refined]).value_counts().to_dict(),
        "candidate_counts_by_review_tier": pd.Series([p["review_tier"] for p in refined]).value_counts().to_dict(),
        "occls_metadata": occ_meta,
        "target_label_mapping": {"Spacing": 0, "Midline diastema": 0},
        "note": "pHash/SIFT matches are candidates, not patient-identity adjudications; target source annotations are not clinically verified.",
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    print(json.dumps(summary, indent=2, default=str), flush=True)


if __name__ == "__main__":
    main()
