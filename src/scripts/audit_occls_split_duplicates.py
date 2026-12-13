"""Find exact/perceptual duplicates within OCCLSAL train/validation images."""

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
ARCHIVE = ROOT / "data/raw/alignment_roboflow/OCCLSAL_ORTHO_AI_v3.coco.zip"
OUT = ROOT / "docs/reports/alignment/occls_spacing_overlap"
OUT.mkdir(parents=True, exist_ok=True)
cv2.setNumThreads(1)


def descriptor(payload: bytes) -> tuple[str, int, int]:
    with Image.open(io.BytesIO(payload)) as opened:
        image = ImageOps.exif_transpose(opened).convert("RGB")
        gray = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2GRAY)
        hashes = []
        for view in (gray, cv2.flip(gray, 1)):
            small = cv2.resize(view, (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32)
            dct = cv2.dct(small)[:8, :8].ravel()[1:]
            hashes.append(int.from_bytes(np.packbits(dct > np.median(dct)).tobytes(), "big"))
    return hashlib.sha256(payload).hexdigest(), hashes[0], hashes[1]


def sift_compare(zipfile_obj: zipfile.ZipFile, image_a: str, image_b: str) -> dict:
    detector = cv2.SIFT_create(nfeatures=1600)
    matcher = cv2.BFMatcher(cv2.NORM_L2)

    def read_variants(name: str):
        image = cv2.imdecode(np.frombuffer(zipfile_obj.read(name), np.uint8), cv2.IMREAD_GRAYSCALE)
        if image is None:
            raise ValueError(name)
        return [image, cv2.flip(image, 1)]

    variants_a, variants_b = read_variants(image_a), read_variants(image_b)
    best = (0, 0, 0.0)
    for a in variants_a:
        kp_a, des_a = detector.detectAndCompute(a, None)
        if des_a is None or len(kp_a) < 4:
            continue
        for b in variants_b:
            kp_b, des_b = detector.detectAndCompute(b, None)
            if des_b is None or len(kp_b) < 4:
                continue
            pairs = matcher.knnMatch(des_a, des_b, k=2)
            good = [m for m, n in pairs if m.distance < 0.75 * n.distance]
            inliers = 0
            if len(good) >= 4:
                pa = np.float32([kp_a[m.queryIdx].pt for m in good])
                pb = np.float32([kp_b[m.trainIdx].pt for m in good])
                _, mask = cv2.findHomography(pa, pb, cv2.RANSAC, 5.0)
                inliers = int(mask.sum()) if mask is not None else 0
            candidate = (inliers, len(good), inliers / len(good) if good else 0.0)
            if candidate[:2] > best[:2]:
                best = candidate
    return {"sift_inliers": best[0], "sift_ratio_matches": best[1], "sift_inlier_fraction": best[2]}


def main() -> None:
    records = []
    with zipfile.ZipFile(ARCHIVE) as archive:
        data_by_split = {}
        for split in ("train", "valid"):
            data = json.loads(archive.read(f"{split}/_annotations.coco.json"))
            data_by_split[split] = data
            for image in data["images"]:
                name = f"{split}/{image['file_name']}"
                digest, ph, ph_flip = descriptor(archive.read(name))
                records.append({"split": split, "image": name, "sha256": digest, "phash": ph, "phash_flip": ph_flip})

        candidates = []
        exact_pairs = []
        for i, first in enumerate(records):
            for second in records[i + 1:]:
                if first["sha256"] == second["sha256"]:
                    exact_pairs.append({"split_a": first["split"], "image_a": first["image"],
                                        "split_b": second["split"], "image_b": second["image"],
                                        "phash_distance": 0, "exact_bytes": True})
                    continue
                distance = min(
                    (first["phash"] ^ second["phash"]).bit_count(),
                    (first["phash"] ^ second["phash_flip"]).bit_count(),
                    (first["phash_flip"] ^ second["phash"]).bit_count(),
                    (first["phash_flip"] ^ second["phash_flip"]).bit_count(),
                )
                if distance <= 6:
                    candidates.append({"split_a": first["split"], "image_a": first["image"],
                                       "split_b": second["split"], "image_b": second["image"],
                                       "phash_distance": distance, "exact_bytes": False})

        refined = exact_pairs + candidates
        for index, pair in enumerate(refined, start=1):
            if pair["exact_bytes"]:
                pair["review_tier"] = "exact_bytes"
            elif pair["split_a"] != "train" or pair["split_b"] != "train":
                pair.update(sift_compare(archive, pair["image_a"], pair["image_b"]))
                pair["review_tier"] = (
                    "strong_visual_match_candidate"
                    if pair["sift_inliers"] >= 15 and pair["sift_inlier_fraction"] >= 0.5
                    else "pHash_candidate_only"
                )
            else:
                # Within-train pHash collisions are numerous in similar oral
                # photographs; use source lineage and exact hashes instead.
                pair["review_tier"] = "within_train_phash_only"
            if index % 50 == 0:
                print(f"Refined relevant candidates {index}/{len(refined)}", flush=True)

    frame = pd.DataFrame(refined)
    frame.to_csv(OUT / "occls_internal_duplicate_candidates.csv", index=False)
    summary = {
        "train_images": sum(r["split"] == "train" for r in records),
        "valid_images": sum(r["split"] == "valid" for r in records),
        "test_opened": False,
        "exact_pairs": len(exact_pairs),
        "phash_pairs_le_6": len(candidates),
        "pair_counts_by_split": {
            f"{key[0]}_{key[1]}": int(value)
            for key, value in frame.groupby(["split_a", "split_b"]).size().items()
        } if len(frame) else {},
        "review_tier_counts": frame.review_tier.value_counts().to_dict() if len(frame) else {},
        "sift_refinement_run": True,
        "note": "SIFT is run for cross-split and validation-internal pHash candidates only. The many within-train pHash collisions are not treated as duplicates; exact hashes and source filename lineage are used for train de-duplication. This does not establish patient IDs or prove that no other visual overlap exists.",
    }
    (OUT / "occls_internal_duplicate_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
