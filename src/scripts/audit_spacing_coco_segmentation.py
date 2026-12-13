"""Audit a Roboflow COCO instance-segmentation archive for spacing/diastema.

Only annotation/image members under the train split are opened. Source test
content is never read. The generated boxes are audit candidates, not approved
training labels; target-absent images are not assumed to be verified negatives.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
import zipfile

from PIL import Image, ImageDraw, ImageOps


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ARCHIVE = ROOT / "data/raw/alignment_external/clinical_photos_final_v8/original.zip"
DEFAULT_REPORT = ROOT / "docs/reports/alignment/clinical_photos_final_v8_audit"
BASE_ARCHIVE = ROOT / "data/raw/alignment/Dental.v1-dataset-version-2.yolov8.zip"
BASE_MANIFEST = ROOT / "data/manifests/alignment_visible_v2_manifest.csv"
TARGET_CLASS = "diastema"
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def dhash(image: Image.Image) -> int:
    gray = ImageOps.grayscale(image).resize((9, 8), Image.Resampling.LANCZOS)
    px = list(gray.getdata())
    value = 0
    for y in range(8):
        for x in range(8):
            value = (value << 1) | int(px[y * 9 + x] > px[y * 9 + x + 1])
    return value


def safe_member(name: str) -> str:
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name:
        raise ValueError(f"Unsafe archive path: {name}")
    return path.as_posix()


def split_of(name: str) -> str:
    parts = PurePosixPath(name).parts
    return parts[0].casefold() if parts else ""


def polygon_points(segmentation, width: int, height: int):
    """Return validated polygon point arrays; RLE is deliberately not guessed."""
    if not isinstance(segmentation, list) or not segmentation:
        return None, "non_polygon_or_empty_segmentation"
    polygons = []
    for polygon in segmentation:
        if not isinstance(polygon, list) or len(polygon) < 6 or len(polygon) % 2:
            return None, "malformed_polygon"
        values = [float(v) for v in polygon]
        if not all(math.isfinite(v) for v in values):
            return None, "non_finite_polygon"
        pts = list(zip(values[0::2], values[1::2]))
        if any(x < 0 or y < 0 or x > width or y > height for x, y in pts):
            return None, "polygon_out_of_bounds"
        polygons.append(pts)
    return polygons, None


def bounds_and_area(polygons):
    xs = [x for poly in polygons for x, _ in poly]
    ys = [y for poly in polygons for _, y in poly]
    x1, x2, y1, y2 = min(xs), max(xs), min(ys), max(ys)
    if x2 <= x1 or y2 <= y1:
        raise ValueError("degenerate polygon extent")
    # Sum polygon shoelace areas; this is a geometry diagnostic, not mask QA.
    area = 0.0
    for poly in polygons:
        area += abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1]
                        - poly[(i + 1) % len(poly)][0] * poly[i][1]
                        for i in range(len(poly)))) / 2
    return (x1, y1, x2, y2), area


def box_iou(a, b) -> float:
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    inter = max(0.0, min(ax2, bx2) - max(ax1, bx1)) * max(0.0, min(ay2, by2) - max(ay1, by1))
    area_a = max(0.0, ax2-ax1) * max(0.0, ay2-ay1)
    area_b = max(0.0, bx2-bx1) * max(0.0, by2-by1)
    return inter / max(area_a + area_b - inter, 1e-12)


def locked_valid_hashes() -> set[str]:
    if not BASE_MANIFEST.is_file():
        raise FileNotFoundError(BASE_MANIFEST)
    hashes = set()
    with BASE_MANIFEST.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            if row.get("split") == "valid" and row.get("image_sha256"):
                hashes.add(row["image_sha256"].casefold())
    return hashes


def load_locked_valid_dhashes() -> set[int]:
    """Decode only the existing project VALID images, never its test images."""
    if not BASE_ARCHIVE.is_file():
        raise FileNotFoundError(BASE_ARCHIVE)
    manifest = []
    with BASE_MANIFEST.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            if row.get("split") == "valid":
                manifest.append(row)
    expected = {row["image_sha256"].casefold() for row in manifest}
    found = set()
    hashes = set()
    with zipfile.ZipFile(BASE_ARCHIVE) as archive:
        for info in archive.infolist():
            name = safe_member(info.filename)
            if info.is_dir() or split_of(name) != "valid" or "/images/" not in name:
                continue
            raw = archive.read(name)
            digest = sha256(raw)
            if digest not in expected:
                continue
            with Image.open(io.BytesIO(raw)) as opened:
                hashes.add(dhash(ImageOps.exif_transpose(opened).convert("RGB")))
            found.add(digest)
    if found != expected or len(hashes) == 0:
        raise RuntimeError(f"Locked validation archive integrity mismatch: found {len(found)}/{len(expected)}")
    return hashes


def audit(archive_path: Path, report_dir: Path) -> dict:
    if report_dir.exists():
        raise FileExistsError(f"Refusing to overwrite audit outputs: {report_dir}")
    exact_valid_hashes = locked_valid_hashes()
    valid_dhashes = load_locked_valid_dhashes()
    report_dir.mkdir(parents=True)
    all_infos = []
    with zipfile.ZipFile(archive_path) as archive:
        all_infos = archive.infolist()
        safe_names = [safe_member(i.filename) for i in all_infos if not i.is_dir()]
        train_annotations = [n for n in safe_names if split_of(n) == "train"
                             and PurePosixPath(n).name.casefold() == "_annotations.coco.json"]
        if len(train_annotations) != 1:
            raise ValueError(f"Expected one train COCO annotation file, found {train_annotations}")
        annotation_path = train_annotations[0]
        data = json.loads(archive.read(annotation_path))
        categories = {int(c["id"]): str(c["name"]).strip() for c in data.get("categories", [])}
        targets = {cid for cid, name in categories.items() if name.casefold() == TARGET_CLASS}
        if len(targets) != 1:
            raise ValueError(f"Expected exactly one '{TARGET_CLASS}' category; got {targets}, {categories}")
        target_id = next(iter(targets))
        images = {int(x["id"]): x for x in data.get("images", [])}
        if not images:
            raise ValueError("No images in train COCO annotations")
        target_by_image = defaultdict(list)
        all_class_counts = Counter()
        unknown_image_annotations = 0
        for ann in data.get("annotations", []):
            cid = int(ann.get("category_id", -1))
            all_class_counts[categories.get(cid, f"UNKNOWN_{cid}")] += 1
            if cid == target_id:
                if int(ann.get("image_id", -1)) not in images:
                    unknown_image_annotations += 1
                else:
                    target_by_image[int(ann["image_id"])].append(ann)

        train_members = {n for n in safe_names if split_of(n) == "train"}
        records, box_rows, errors, review_images = [], [], [], []
        exact_overlaps = []
        phash_candidates = []
        target_images = 0
        target_instances = 0
        for image_id, meta in images.items():
            relative = safe_member(str(meta["file_name"]))
            if split_of(relative) == "train":
                member = relative
            else:
                member = f"{PurePosixPath(annotation_path).parent.as_posix()}/{relative}"
            if member not in train_members:
                errors.append({"image_id": image_id, "file": relative, "issue": "train_image_member_missing"})
                continue
            raw = archive.read(member)
            digest = sha256(raw)
            try:
                with Image.open(io.BytesIO(raw)) as opened:
                    image = ImageOps.exif_transpose(opened).convert("RGB")
                    image.load()
                width, height = image.size
                if (width, height) != (int(meta["width"]), int(meta["height"])):
                    errors.append({"image_id": image_id, "file": relative, "issue": "coco_image_dimensions_mismatch"})
            except Exception as exc:
                records.append({"image_id": image_id, "file_name": relative, "sha256": digest,
                                "width": None, "height": None, "dhash64": "", "diastema_instances": 0,
                                "image_annotation_status": f"decode_error:{type(exc).__name__}",
                                "exact_locked_validation_overlap": digest in exact_valid_hashes,
                                "nearest_valid_dhash_distance": ""})
                continue

            d_hash = dhash(image)
            annotations = target_by_image.get(image_id, [])
            valid_annotations = []
            for ann in annotations:
                polygons, polygon_error = polygon_points(ann.get("segmentation"), width, height)
                if polygon_error:
                    errors.append({"image_id": image_id, "file": relative, "annotation_id": ann.get("id"),
                                   "issue": polygon_error})
                    continue
                try:
                    mask_box, raster_area = bounds_and_area(polygons)
                    x, y, w, h = map(float, ann["bbox"])
                    coco_box = (x, y, x+w, y+h)
                    if not all(map(math.isfinite, coco_box)) or w <= 0 or h <= 0:
                        raise ValueError("invalid_coco_bbox")
                    if x < 0 or y < 0 or x+w > width or y+h > height:
                        raise ValueError("coco_bbox_out_of_bounds")
                    ann["candidate_bbox_xyxy"] = mask_box
                    ann["mask_bbox_iou_with_coco_bbox"] = box_iou(mask_box, coco_box)
                    ann["polygon_area_px2"] = raster_area
                    ann["coco_bbox_xyxy"] = coco_box
                    valid_annotations.append(ann)
                    box_rows.append({
                        "image_id": image_id, "file_name": relative, "annotation_id": ann.get("id"),
                        "category": TARGET_CLASS, "mask_bbox_x1": mask_box[0], "mask_bbox_y1": mask_box[1],
                        "mask_bbox_x2": mask_box[2], "mask_bbox_y2": mask_box[3],
                        "coco_bbox_x1": coco_box[0], "coco_bbox_y1": coco_box[1],
                        "coco_bbox_x2": coco_box[2], "coco_bbox_y2": coco_box[3],
                        "mask_bbox_iou_with_coco_bbox": ann["mask_bbox_iou_with_coco_bbox"],
                        "polygon_area_px2": raster_area, "sha256": digest,
                        "source_split": "train", "approved_for_training": False,
                    })
                except Exception as exc:
                    errors.append({"image_id": image_id, "file": relative, "annotation_id": ann.get("id"),
                                   "issue": f"invalid_geometry:{exc}"})

            if valid_annotations:
                target_images += 1
                target_instances += len(valid_annotations)
                review_images.append((digest, relative, member, valid_annotations))
            if digest in exact_valid_hashes:
                exact_overlaps.append({"image_id": image_id, "file_name": relative, "sha256": digest})
            best_distance = min((d_hash ^ candidate).bit_count() for candidate in valid_dhashes) if valid_dhashes else 64
            if best_distance <= 5:
                phash_candidates.append({"image_id": image_id, "file_name": relative, "sha256": digest,
                                         "dhash_hamming_distance": best_distance,
                                         "match_type": "manual_review_candidate_not_confirmed_duplicate"})
            records.append({
                "image_id": image_id, "file_name": relative, "sha256": digest,
                "width": width, "height": height, "dhash64": f"{d_hash:016x}",
                "diastema_instances": len(valid_annotations),
                "image_annotation_status": "positive_mask_present" if valid_annotations else "target_absence_unverified",
                "exact_locked_validation_overlap": digest in exact_valid_hashes,
                "nearest_valid_dhash_distance": best_distance,
            })

        # Deterministic review sheets, capped at 48 positives to keep artifacts compact.
        selected = sorted(review_images, key=lambda x: x[0])[:48]
        for start in range(0, len(selected), 12):
            batch = selected[start:start+12]
            cols = 3
            rows_n = math.ceil(len(batch) / cols)
            from PIL import ImageDraw
            thumbs = []
            for _, name, member, anns in batch:
                raw = archive.read(member)
                with Image.open(io.BytesIO(raw)) as opened:
                    image = ImageOps.exif_transpose(opened).convert("RGB")
                    image.load()
                draw = ImageDraw.Draw(image)
                for ann in anns:
                    for poly in (ann["segmentation"] if isinstance(ann["segmentation"], list) else []):
                        points = list(zip(poly[0::2], poly[1::2]))
                        if len(points) >= 3:
                            draw.line(points + [points[0]], fill=(0, 255, 60), width=max(2, round(image.width / 350)))
                    x1, y1, x2, y2 = ann["candidate_bbox_xyxy"]
                    draw.rectangle((x1, y1, x2, y2), outline=(255, 40, 40), width=max(2, round(image.width / 300)))
                image.thumbnail((480, 360))
                thumbs.append((name, image.copy()))
            sheet = Image.new("RGB", (cols*500, rows_n*400), "white")
            draw = ImageDraw.Draw(sheet)
            for i, (name, image) in enumerate(thumbs):
                x, y = (i % cols)*500, (i // cols)*400
                sheet.paste(image, (x, y+24))
                draw.text((x+4, y+4), name[:72], fill="black")
            sheet.save(report_dir / f"diastema_mask_review_{start//12+1:02d}.jpg", quality=90)

        # Record file counts only from the ZIP central directory; never read non-train data.
        split_inventory = Counter(split_of(safe_member(i.filename)) for i in all_infos if not i.is_dir())
        summary = {
            "source": "Roboflow clinical photos final v8",
            "source_url": "https://universe.roboflow.com/periodontal-and-restorative-therapy-in-a-periodontitis-stage-iv-grade-c-case/clinical-photos-final/dataset/8",
            "license_page_claim": "CC BY 4.0",
            "archive_sha256": file_sha256(archive_path),
            "train_annotations_member": annotation_path,
            "archive_split_member_counts_metadata_only": dict(split_inventory),
            "classes": categories,
            "train_image_count": len(images),
            "decoded_train_images": len(records),
            "train_diastema_positive_images": target_images,
            "valid_diastema_instances": target_instances,
            "all_train_class_annotation_counts": dict(all_class_counts),
            "diastema_annotations_with_unresolved_image_ids": unknown_image_annotations,
            "exact_locked_477_validation_overlaps": exact_overlaps,
            "dhash_distance_le_5_candidates_against_locked_477": phash_candidates,
            "geometry_or_decode_errors": errors,
            "locked_validation_dhash_count": len(valid_dhashes),
            "source_test_content_opened": False,
            "candidate_boxes_are_training_approved": False,
            "negative_images_verified": False,
            "limitations": [
                "Archive structure and polygon geometry do not validate clinical semantics.",
                "Target-absent annotations are not assumed to be verified negatives.",
                "dHash distance <=5 is a review candidate, not proof of a duplicate.",
                "Project validation has been reused for development and remains development evidence only.",
            ],
        }

    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    with (report_dir / "train_image_manifest.csv").open("w", newline="", encoding="utf-8") as stream:
        fields = ["image_id", "file_name", "sha256", "width", "height", "dhash64",
                  "diastema_instances", "image_annotation_status", "exact_locked_validation_overlap",
                  "nearest_valid_dhash_distance"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
    with (report_dir / "diastema_mask_boxes.csv").open("w", newline="", encoding="utf-8") as stream:
        fields = list(box_rows[0]) if box_rows else ["image_id", "file_name", "annotation_id"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(box_rows)
    if phash_candidates:
        with (report_dir / "validation_dhash_review_candidates.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(phash_candidates[0]))
            writer.writeheader()
            writer.writerows(phash_candidates)
    if exact_overlaps:
        with (report_dir / "exact_validation_overlaps.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(exact_overlaps[0]))
            writer.writeheader()
            writer.writerows(exact_overlaps)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--report-dir", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    if not args.archive.is_file():
        parser.error(f"Candidate archive is missing: {args.archive}")
    summary = audit(args.archive, args.report_dir)
    print(json.dumps({k: summary[k] for k in (
        "archive_sha256", "train_image_count", "train_diastema_positive_images",
        "valid_diastema_instances", "exact_locked_477_validation_overlaps",
        "geometry_or_decode_errors", "source_test_content_opened",
    )}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
