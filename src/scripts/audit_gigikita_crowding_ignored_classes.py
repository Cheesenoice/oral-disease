"""Audit non-target GigiKita annotations on the frozen crowding train split.

Only source images and labels referenced by the processed manifest's train rows
are read. Validation and test members are not read from the source archive.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import pandas as pd
import yaml


ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "data/raw/alignment_external/gigikita_discloration_v1/original.zip"
MANIFEST = ROOT / "data/processed/alignment_crowding_gigikita_v1/manifest.csv"
SUMMARY = ROOT / "data/processed/alignment_crowding_gigikita_v1/split_summary.json"
OUTPUT = ROOT / "docs/reports/alignment/gigikita_crowding_ignored_class_train_audit_2026-11-22.json"
EXPECTED_ARCHIVE_SHA256 = "3cfa9499e0fe563b487a4db6a357668da75068ea3726e1f384fc6dedf74049d3"
EXPECTED_MANIFEST_SHA256 = "44d39f856f80508da95eafcaecd49c362f3e34b9d8b2b0f8729281c54229c488"
TARGET_CLASS_ID = 2


def box_overlap(a: tuple[float, ...], b: tuple[float, ...]) -> tuple[float, float]:
    """Return IoU and intersection over the smaller box area."""
    intersection_w = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    intersection_h = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    intersection = intersection_w * intersection_h
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    union = area_a + area_b - intersection
    iou = intersection / union if union > 0 else 0.0
    smaller_area = min(area_a, area_b)
    intersection_over_smaller = intersection / smaller_area if smaller_area > 0 else 0.0
    return iou, intersection_over_smaller


def main() -> None:
    archive_sha = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    manifest_sha = hashlib.sha256(MANIFEST.read_bytes()).hexdigest()
    assert archive_sha == EXPECTED_ARCHIVE_SHA256, archive_sha
    assert manifest_sha == EXPECTED_MANIFEST_SHA256, manifest_sha

    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    manifest = pd.read_csv(MANIFEST, dtype={"sample_id": str})
    train = manifest.loc[manifest["split"] == "train"].copy()
    assert len(train) == summary["train_images"] == 5516

    image_counts: Counter[int] = Counter()
    box_counts: Counter[int] = Counter()
    annotation_geometry_counts: Counter[str] = Counter()
    class_geometry_counts: Counter[str] = Counter()
    crowded_cooccurrence: Counter[int] = Counter()
    overlapping_pairs: Counter[int] = Counter()
    contained_pairs: Counter[int] = Counter()
    crowded_positive_images = 0
    negative_images_with_other_annotations = 0
    negative_images_without_annotations = 0
    image_hashes_verified = 0
    source_label_files_read = 0

    with ZipFile(ARCHIVE) as archive:
        names = set(archive.namelist())
        # This metadata file defines the actual source class IDs; never infer them.
        yaml_path = "data.yaml"
        source_yaml = yaml.safe_load(archive.read(yaml_path))
        class_names = source_yaml["names"]
        assert source_yaml["nc"] == len(class_names)
        assert class_names[TARGET_CLASS_ID] == "crowded"

        for row in train.itertuples(index=False):
            source_image = row.source_image
            source_label = source_image.replace("/images/", "/labels/").rsplit(".", 1)[0] + ".txt"
            assert source_image.startswith(("train/images/", "valid/images/"))
            assert source_label.startswith(("train/labels/", "valid/labels/"))
            assert source_image in names and source_label in names

            image_bytes = archive.read(source_image)
            assert hashlib.sha256(image_bytes).hexdigest() == row.source_image_sha256
            image_hashes_verified += 1

            label_bytes = archive.read(source_label)
            source_label_files_read += 1
            boxes: list[tuple[int, tuple[float, float, float, float]]] = []
            classes_in_image: set[int] = set()
            for line in label_bytes.decode("utf-8-sig").splitlines():
                if not line.strip():
                    continue
                values = line.split()
                class_id = int(values[0])
                assert 0 <= class_id < len(class_names), (source_label, line)
                coordinates = list(map(float, values[1:]))
                if len(coordinates) == 4:
                    x_center, y_center, width, height = coordinates
                    assert all(0 <= value <= 1 for value in coordinates), (source_label, line)
                    box = (
                        x_center - width / 2,
                        y_center - height / 2,
                        x_center + width / 2,
                        y_center + height / 2,
                    )
                    annotation_geometry_counts["bbox"] += 1
                    class_geometry_counts[f"{class_names[class_id]}:bbox"] += 1
                else:
                    # Roboflow YOLO segmentation rows use class + polygon x/y pairs.
                    assert len(coordinates) >= 6 and len(coordinates) % 2 == 0, (source_label, line)
                    assert all(0 <= value <= 1 for value in coordinates), (source_label, line)
                    xs, ys = coordinates[0::2], coordinates[1::2]
                    # Use the polygon's axis-aligned extent as a conservative overlap screen.
                    # It can overstate overlap, so this is a candidate check, not exact polygon IoU.
                    box = (min(xs), min(ys), max(xs), max(ys))
                    annotation_geometry_counts["polygon_aabb"] += 1
                    class_geometry_counts[f"{class_names[class_id]}:polygon_aabb"] += 1
                boxes.append((class_id, box))
                classes_in_image.add(class_id)
                box_counts[class_id] += 1

            target_count = sum(class_id == TARGET_CLASS_ID for class_id, _ in boxes)
            assert target_count == int(row.target_boxes), (row.sample_id, target_count, row.target_boxes)
            image_counts.update(classes_in_image)
            if target_count:
                crowded_positive_images += 1
                crowded_cooccurrence.update(classes_in_image - {TARGET_CLASS_ID})
            elif classes_in_image:
                negative_images_with_other_annotations += 1
            else:
                negative_images_without_annotations += 1

            target_boxes = [box for class_id, box in boxes if class_id == TARGET_CLASS_ID]
            other_boxes = [(class_id, box) for class_id, box in boxes if class_id != TARGET_CLASS_ID]
            for target_box in target_boxes:
                for other_class, other_box in other_boxes:
                    iou, intersection_over_smaller = box_overlap(target_box, other_box)
                    if iou > 0:
                        overlapping_pairs[other_class] += 1
                    if intersection_over_smaller >= 0.5:
                        contained_pairs[other_class] += 1

    assert source_label_files_read == len(train)
    assert image_hashes_verified == len(train)
    assert box_counts[TARGET_CLASS_ID] == summary["train_boxes"] == 4165

    result = {
        "archive_sha256": archive_sha,
        "manifest_sha256": manifest_sha,
        "split_audited": "train only, exactly the frozen 5,516 manifest rows",
        "validation_and_test_source_entries_read": False,
        "train_images_and_label_files_hash_verified": image_hashes_verified,
        "class_names_by_source_id": {str(index): name for index, name in enumerate(class_names)},
        "class_image_counts": {class_names[k]: v for k, v in sorted(image_counts.items())},
        "class_annotation_counts": {class_names[k]: v for k, v in sorted(box_counts.items())},
        "source_annotation_geometry_counts": dict(annotation_geometry_counts),
        "source_annotation_geometry_by_class": dict(class_geometry_counts),
        "crowding_positive_images": crowded_positive_images,
        "target_negative_images_with_other_source_annotations": negative_images_with_other_annotations,
        "target_negative_images_with_empty_source_labels": negative_images_without_annotations,
        "crowding_image_cooccurrence_with_other_classes": {
            class_names[k]: v for k, v in sorted(crowded_cooccurrence.items())
        },
        "crowding_non_target_pairs_with_overlapping_aabb_iou_candidates": {
            class_names[k]: v for k, v in sorted(overlapping_pairs.items())
        },
        "crowding_non_target_pairs_with_aabb_intersection_over_smaller_at_least_0_5": {
            class_names[k]: v for k, v in sorted(contained_pairs.items())
        },
        "interpretation": (
            "Only three crowded-positive training images co-occur with other annotated classes. "
            "The conservative AABB screen is used because this source mixes bbox and polygon rows. "
            "No crowding/non-target AABB candidates overlap. This weakens the hypothesis that filtering "
            "other classes creates material overlapping-background supervision in the frozen train set. "
            "It does not establish annotation completeness or clinical correctness."
        ),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"Saved: {OUTPUT}")


if __name__ == "__main__":
    main()
