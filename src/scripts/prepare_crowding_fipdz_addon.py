"""Package a conservative, training-only FIPDZ crowding add-on.

The script never reads FIPDZ validation or test image/label contents. It removes
cross-source duplicate candidates against GigiKita train/validation and removes
whole-image boxes that are extreme relative to the reference source.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

import pandas as pd


FIPDZ_SOURCE = "crowded_teeth_fipdz_v1"
GIGIKITA_SOURCE = "gigikita_discloration_v1"
EXPECTED_FIPDZ_TRAIN_IMAGES = 801
MAX_BOX_AREA = 0.55


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_yolo_label(payload: bytes, member: str) -> list[tuple[int, float, float, float, float]]:
    rows = []
    for line_no, line in enumerate(payload.decode("utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        parts = line.split()
        if len(parts) != 5:
            raise ValueError(f"Malformed YOLO row in {member}:{line_no}: {line!r}")
        cls, cx, cy, width, height = map(float, parts)
        if cls != 0 or not (0 <= cx <= 1 and 0 <= cy <= 1 and 0 < width <= 1 and 0 < height <= 1):
            raise ValueError(f"Unexpected class or normalized box in {member}:{line_no}")
        rows.append((int(cls), cx, cy, width, height))
    if not rows:
        raise ValueError(f"Expected a positive crowding label file: {member}")
    return rows


def build_addon(zip_path: Path, candidate_csv: Path, output: Path) -> dict:
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"Refusing to overwrite non-empty output directory: {output}")
    output.mkdir(parents=True, exist_ok=True)

    candidates = pd.read_csv(candidate_csv)
    cross = candidates[
        candidates["source_a"].eq(FIPDZ_SOURCE)
        & candidates["split_a"].eq("train")
        & candidates["source_b"].eq(GIGIKITA_SOURCE)
        & candidates["split_b"].isin(["train", "valid"])
    ]
    excluded = set(cross["image_a"].astype(str))

    # Exclude both members of any within-FIPDZ train near-duplicate candidate.
    within = candidates[
        candidates["source_a"].eq(FIPDZ_SOURCE)
        & candidates["split_a"].eq("train")
        & candidates["source_b"].eq(FIPDZ_SOURCE)
        & candidates["split_b"].eq("train")
    ]
    for row in within.itertuples(index=False):
        excluded.add(str(row.image_a))
        excluded.add(str(row.image_b))

    image_dir = output / "train" / "images"
    label_dir = output / "train" / "labels"
    image_dir.mkdir(parents=True, exist_ok=True)
    label_dir.mkdir(parents=True, exist_ok=True)

    rows: list[dict] = []
    area_distribution: list[float] = []
    exclusion_reasons: Counter[str] = Counter()

    with zipfile.ZipFile(zip_path) as archive:
        members = set(archive.namelist())
        image_members = sorted(
            name for name in members
            if name.startswith("train/images/")
            and PurePosixPath(name).suffix.lower() in {".jpg", ".jpeg", ".png"}
        )
        if len(image_members) != EXPECTED_FIPDZ_TRAIN_IMAGES:
            raise ValueError(f"Expected {EXPECTED_FIPDZ_TRAIN_IMAGES} train images, found {len(image_members)}")

        # Only train members are read below. No source val/test content is opened.
        for image_member in image_members:
            if image_member in excluded:
                exclusion_reasons["near_duplicate_candidate"] += 1
                continue

            original_stem = PurePosixPath(image_member).stem
            label_member = f"train/labels/{original_stem}.txt"
            if label_member not in members:
                raise FileNotFoundError(f"Missing source training label: {label_member}")
            image_bytes = archive.read(image_member)
            label_bytes = archive.read(label_member)
            boxes = parse_yolo_label(label_bytes, label_member)
            box_areas = [width * height for _, _, _, width, height in boxes]

            # Do not silently clip/rewrite an ambiguous annotation. Quarantine the
            # entire training image when its box covers most of the frame.
            if max(box_areas) > MAX_BOX_AREA:
                exclusion_reasons["extreme_frame_covering_box"] += 1
                continue

            safe_stem = "fipdz_" + original_stem
            image_name = safe_stem + PurePosixPath(image_member).suffix.lower()
            label_name = safe_stem + ".txt"
            image_path = image_dir / image_name
            label_path = label_dir / label_name
            image_path.write_bytes(image_bytes)
            label_path.write_bytes(label_bytes)

            area_distribution.extend(box_areas)
            rows.append(
                {
                    "image": f"train/images/{image_name}",
                    "label": f"train/labels/{label_name}",
                    "source_image": image_member,
                    "source_label": label_member,
                    "source_split_used": "train",
                    "boxes": len(boxes),
                    "image_sha256": sha256(image_bytes),
                    "label_sha256": sha256(label_bytes),
                    "max_box_area_fraction": max(box_areas),
                }
            )

    frame = pd.DataFrame(rows).sort_values("image").reset_index(drop=True)
    if len(frame) != 267:
        raise ValueError(f"Expected 267 screened add-on images, found {len(frame)}")
    if int(frame["boxes"].sum()) != 451:
        raise ValueError(f"Expected 451 retained boxes, found {int(frame['boxes'].sum())}")
    if frame["image_sha256"].duplicated().any():
        raise ValueError("Exact duplicate image bytes remain in add-on")
    if frame["label_sha256"].duplicated().any():
        raise ValueError("Exact duplicate label files remain in add-on")

    manifest_path = output / "addon_manifest.csv"
    frame.to_csv(manifest_path, index=False)
    manifest_sha = sha256(manifest_path.read_bytes())
    summary = {
        "dataset": "DentalSelfie FIPDZ Crowding Training Add-on v1",
        "source": "Crowded Teeth FIPDZ v1",
        "source_url": "https://universe.roboflow.com/dental-examination/crowded-teeth-fipdz-o7tqa/dataset/1",
        "source_license": "CC BY 4.0",
        "source_archive_sha256": sha256(zip_path.read_bytes()),
        "cross_source_candidate_manifest": str(candidate_csv),
        "cross_source_candidate_manifest_sha256": sha256(candidate_csv.read_bytes()),
        "source_test_opened": False,
        "source_validation_content_opened": False,
        "source_train_images": EXPECTED_FIPDZ_TRAIN_IMAGES,
        "near_duplicate_candidate_images_excluded": exclusion_reasons["near_duplicate_candidate"],
        "extreme_frame_covering_images_excluded": exclusion_reasons["extreme_frame_covering_box"],
        "pre_box_audit_candidate_images": 269,
        "retained_training_images": len(frame),
        "retained_positive_images": len(frame),
        "pre_box_audit_candidate_boxes": 454,
        "retained_boxes": int(frame["boxes"].sum()),
        "retained_class": "Crowded",
        "box_area_threshold_fraction_exclusive": MAX_BOX_AREA,
        "retained_box_area_quantiles": {
            str(q): float(pd.Series(area_distribution).quantile(q))
            for q in [0, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99, 1]
        },
        "addon_manifest_sha256": manifest_sha,
        "warning": "Positive-only training add-on. No validation/test files included. Near-duplicate screening is perceptual and does not prove patient independence. Source annotation scope is not clinically adjudicated.",
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (output / "data.yaml").write_text(
        "path: .\ntrain: train/images\nnc: 1\nnames: ['crowded']\n", encoding="utf-8"
    )
    (output / "README.md").write_text(
        "# DentalSelfie FIPDZ Crowding Training Add-on v1\n\n"
        "This package contains screened training images only from the FIPDZ Crowded Teeth dataset. "
        "It contains no validation or test files. Source: [Crowded Teeth FIPDZ v1]"
        "(https://universe.roboflow.com/dental-examination/crowded-teeth-fipdz-o7tqa/dataset/1), "
        "license CC BY 4.0. Attribution to the source project is retained.\n\n"
        "Cross-source perceptual-match candidates against the GigiKita source train/validation are excluded. "
        "A training image with a box covering more than 55% of the frame was quarantined without modifying "
        "its annotation. The add-on is positive-only, has 267 images and 451 boxes, and is intended only "
        "for a controlled training-data experiment. It is not an independent evaluation set. See "
        "`addon_manifest.csv` and `summary.json` for checksums and provenance.\n",
        encoding="utf-8",
    )
    (output / "dataset-metadata.json").write_text(
        json.dumps(
            {
                "title": "DentalSelfie FIPDZ Crowding Training Add-on v1",
                "id": "trihuynhviprovcl/dentalselfie-fipdz-crowding-train-addon-v1",
                "licenses": [{"name": "CC-BY-4.0"}],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", type=Path, default=Path("data/raw/alignment_external/crowded_teeth_fipdz_v1/original.zip"))
    parser.add_argument("--candidates", type=Path, default=Path("docs/reports/alignment/external_candidates_2026-11-18/dhash_candidate_pair_refinement.csv"))
    parser.add_argument("--output", type=Path, default=Path(".venv/work/kaggle/crowding_fipdz_train_addon_v1"))
    args = parser.parse_args()
    summary = build_addon(args.zip, args.candidates, args.output)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
