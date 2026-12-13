"""Evaluate a fixed crowding checkpoint on FIPDZ's source validation split.

This is a descriptive source-split metric only. FIPDZ validation has known
dHash/SIFT overlap candidates with the GigiKita training source, visibly
different box scope, and positives only. It is not independent external
validation. The test split is deliberately never extracted or read.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import shutil
import zipfile
from pathlib import Path, PurePosixPath

import yaml
from ultralytics import YOLO


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ARCHIVE = ROOT / "data/raw/alignment_external/crowded_teeth_fipdz_v1/original.zip"
DEFAULT_WEIGHTS = ROOT / "data/runs/alignment_gigikita_crowding_yolo11m_v1/best.pt"
WORK = ROOT / ".venv/work/crowding_fipdz_source_validation"
OUTPUT = ROOT / "docs/reports/alignment/crowding_fipdz_source_validation.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def prepare_validation(archive: Path, destination: Path) -> tuple[Path, list[dict]]:
    """Extract only valid images/labels. Never read test file contents."""
    if destination.exists():
        shutil.rmtree(destination)
    images_dir = destination / "valid/images"
    labels_dir = destination / "valid/labels"
    images_dir.mkdir(parents=True)
    labels_dir.mkdir(parents=True)
    manifest: list[dict] = []

    with zipfile.ZipFile(archive) as source:
        for member in source.infolist():
            path = PurePosixPath(member.filename)
            if path.is_absolute() or ".." in path.parts or member.is_dir():
                continue
            parts = path.parts
            if len(parts) != 3 or parts[0] != "valid" or parts[1] not in {"images", "labels"}:
                continue
            output = destination.joinpath(*parts)
            output.parent.mkdir(parents=True, exist_ok=True)
            with source.open(member) as reader, output.open("wb") as writer:
                shutil.copyfileobj(reader, writer)
            if parts[1] == "images":
                manifest.append(
                    {
                        "name": path.name,
                        "sha256": sha256(output),
                        "bytes": output.stat().st_size,
                    }
                )

    image_names = {p.stem for p in images_dir.iterdir() if p.is_file()}
    label_names = {p.stem for p in labels_dir.iterdir() if p.is_file()}
    if image_names != label_names:
        raise ValueError(
            f"Image/label pairing mismatch: images={len(image_names)}, labels={len(label_names)}"
        )
    if len(image_names) != 147:
        raise ValueError(f"Expected FIPDZ source validation count 147; found {len(image_names)}")

    data_yaml = destination / "fipdz_val.yaml"
    data_yaml.write_text(
        yaml.safe_dump(
            {
                "path": str(destination),
                "train": "valid/images",
                "val": "valid/images",
                "nc": 1,
                "names": ["crowded"],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return data_yaml, manifest


def make_overlap_screened_subset(destination: Path, excluded_names: set[str]) -> tuple[Path, int, int]:
    """Copy the remaining FIPDZ validation files after excluding cross-train candidates."""
    images_source = destination / "valid/images"
    labels_source = destination / "valid/labels"
    subset = destination / "screened_valid"
    images_target = subset / "images"
    labels_target = subset / "labels"
    images_target.mkdir(parents=True, exist_ok=True)
    labels_target.mkdir(parents=True, exist_ok=True)
    image_count = 0
    box_count = 0
    for image in sorted(images_source.iterdir()):
        if not image.is_file() or image.name in excluded_names:
            continue
        label = labels_source / f"{image.stem}.txt"
        if not label.is_file():
            raise FileNotFoundError(f"Missing label for {image.name}")
        shutil.copyfile(image, images_target / image.name)
        shutil.copyfile(label, labels_target / label.name)
        image_count += 1
        box_count += sum(bool(line.split()) for line in label.read_text(encoding="utf-8").splitlines())

    if image_count != 69:
        raise ValueError(f"Expected 69 images after excluding 78 overlap candidates; found {image_count}")
    data_yaml = subset / "fipdz_screened_val.yaml"
    data_yaml.write_text(
        yaml.safe_dump(
            {"path": str(subset), "train": "images", "val": "images", "nc": 1, "names": ["crowded"]},
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return data_yaml, image_count, box_count


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--weights", type=Path, default=DEFAULT_WEIGHTS)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if not args.archive.is_file() or not args.weights.is_file():
        raise FileNotFoundError(f"Missing archive or checkpoint: {args.archive} / {args.weights}")

    data_yaml, image_manifest = prepare_validation(args.archive, WORK)
    checkpoint_sha = sha256(args.weights)
    overlap_review = ROOT / "docs/reports/alignment/external_candidates_2026-11-18/dhash_candidate_pair_refinement.csv"
    fipdz_valid_overlap_images: set[str] = set()
    fipdz_valid_overlap_pairs = 0
    with overlap_review.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            fipdz_valid_as_a = (
                row["source_a"] == "crowded_teeth_fipdz_v1"
                and row["split_a"] == "valid"
                and row["source_b"] == "gigikita_discloration_v1"
                and row["split_b"] == "train"
            )
            fipdz_valid_as_b = (
                row["source_b"] == "crowded_teeth_fipdz_v1"
                and row["split_b"] == "valid"
                and row["source_a"] == "gigikita_discloration_v1"
                and row["split_a"] == "train"
            )
            if fipdz_valid_as_a or fipdz_valid_as_b:
                fipdz_valid_overlap_pairs += 1
                fipdz_valid_overlap_images.add(
                    row["image_a"] if fipdz_valid_as_a else row["image_b"]
                )

    model = YOLO(str(args.weights))
    full_result = model.val(
        data=str(data_yaml),
        split="val",
        imgsz=640,
        batch=8,
        device="cpu",
        workers=0,
        plots=False,
        verbose=False,
    )
    overlap_names = {PurePosixPath(name).name for name in fipdz_valid_overlap_images}
    screened_yaml, screened_images, screened_boxes = make_overlap_screened_subset(WORK, overlap_names)
    screened_rows = []
    for image in sorted((WORK / "screened_valid/images").iterdir()):
        label = WORK / "screened_valid/labels" / f"{image.stem}.txt"
        screened_rows.append(
            {
                "source_split": "valid",
                "filename": image.name,
                "image_sha256": sha256(image),
                "label_sha256": sha256(label),
                "box_count": sum(bool(line.split()) for line in label.read_text(encoding="utf-8").splitlines()),
            }
        )
    manifest_stream = io.StringIO(newline="")
    manifest_writer = csv.DictWriter(
        manifest_stream,
        fieldnames=["source_split", "filename", "image_sha256", "label_sha256", "box_count"],
        lineterminator="\n",
    )
    manifest_writer.writeheader()
    manifest_writer.writerows(screened_rows)
    screened_manifest_path = ROOT / "docs/reports/alignment/fipdz_overlap_screened_valid_manifest.csv"
    screened_manifest_path.write_text(manifest_stream.getvalue(), encoding="utf-8", newline="")
    screened_manifest_sha = sha256(screened_manifest_path)
    screened_result = model.val(
        data=str(screened_yaml),
        split="val",
        imgsz=640,
        batch=8,
        device="cpu",
        workers=0,
        plots=False,
        verbose=False,
    )
    summary = {
        "purpose": "descriptive source-split metric only; not model selection or independent generalization evidence",
        "source": "FIPDZ Roboflow dataset v1, declared CC BY 4.0",
        "source_url": "https://universe.roboflow.com/dental-examination/crowded-teeth-fipdz-o7tqa/dataset/1",
        "archive_sha256": sha256(args.archive),
        "checkpoint": str(args.weights.relative_to(ROOT)) if args.weights.is_relative_to(ROOT) else str(args.weights),
        "checkpoint_sha256": checkpoint_sha,
        "validation_images": len(image_manifest),
        "validation_boxes": sum(
            len(line.split()) > 0
            for label in (WORK / "valid/labels").glob("*.txt")
            for line in label.read_text(encoding="utf-8").splitlines()
        ),
        "image_manifest_sha256": hashlib.sha256(
            json.dumps(image_manifest, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest(),
        "source_validation_all_positive": True,
        "source_test_opened": False,
        "independent_external_validation": False,
        "fipdz_valid_images_with_dhash_sift_overlap_candidates_against_gigikita_train": len(fipdz_valid_overlap_images),
        "overlap_candidate_pairs": fipdz_valid_overlap_pairs,
        "overlap_audit": "docs/reports/alignment/external_candidates_2026-11-18/dhash_candidate_pair_refinement.csv; equal-dHash/SIFT candidates are review flags, not individually confirmed patient duplicates",
        "near_duplicate_or_patient_independence_verified": False,
        "annotation_scope_review": "qualitative sample showed varying box granularity; metrics are not directly comparable to the main benchmark",
        "full_source_split_metrics_not_independent": full_result.results_dict,
        "dhash_sift_candidate_excluded_subset": {
            "selection_rule": "exclude FIPDZ validation images flagged by the prior equal-dHash/SIFT candidate audit against GigiKita training images",
            "images": screened_images,
            "boxes": screened_boxes,
            "manifest": str(screened_manifest_path.relative_to(ROOT)),
            "manifest_sha256": screened_manifest_sha,
            "post_hoc_exploratory_only": True,
            "patient_independence_verified": False,
            "all_positive": True,
            "metrics_not_for_model_selection": screened_result.results_dict,
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2, default=float), encoding="utf-8")
    print(json.dumps(summary, indent=2, default=float))


if __name__ == "__main__":
    main()
