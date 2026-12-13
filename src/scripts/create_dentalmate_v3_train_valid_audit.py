"""Create a readable local-only notebook for the DentalMate v3 train/valid audit."""

from pathlib import Path
from textwrap import dedent

import nbformat


ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "notebooks/alignment/16_68_dentalmate_v3_train_valid_audit.ipynb"


def markdown(source: str):
    return nbformat.v4.new_markdown_cell(dedent(source).strip())


def code(source: str):
    return nbformat.v4.new_code_cell(dedent(source).strip())


def main():
    cells = [
        markdown(
            """
            # 16.68 - DentalMate v3 Train/Validation Audit

            This notebook checks whether the downloaded Roboflow DentalMate v3 export can contribute spacing or malalignment labels to the current project.

            **Scope lock:** read only `train/` and `valid/` image and label members. The source `test/` content is never opened, parsed, or used. The archive remains immutable; all checks read directly from the ZIP.

            **Decision target:** decide whether the `spaced-teeth` or `misaligned-teeth` classes have enough relevant, well-formed support to justify a later train-only experiment. Do not convert the source validation into project validation and do not mix class meanings without a reviewed mapping.
            """
        ),
        markdown(
            """
            ## 1. Imports and immutable source identity

            Verify the archive hash before inspecting it. The expected digest was recorded immediately after moving the downloaded file into the project's raw-source directory.
            """
        ),
        code(
            """
            from pathlib import Path
            from zipfile import ZipFile
            import csv
            import hashlib
            import json
            import math
            import re
            from collections import Counter

            import yaml
            from PIL import Image, ImageDraw
            import matplotlib.pyplot as plt
            import numpy as np

            ROOT = Path.cwd()
            ARCHIVE = ROOT / "data/raw/alignment_external/dentalmate_v3/original.zip"
            EXPECTED_SHA256 = "f43277174a60be6b8bc578c6c5d31a09fe4860997f62b529f6cd7bc2063f8344"
            OUTPUT_DIR = ROOT / "docs/reports/alignment/dentalmate_v3_train_valid_audit"
            MANIFEST_PATH = ROOT / "data/manifests/dentalmate_v3_train_valid_manifest.csv"
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)

            def sha256_bytes(content):
                return hashlib.sha256(content).hexdigest()

            archive_sha256 = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
            assert archive_sha256 == EXPECTED_SHA256, (archive_sha256, EXPECTED_SHA256)
            print({"archive": str(ARCHIVE), "bytes": ARCHIVE.stat().st_size, "sha256": archive_sha256})
            """
        ),
        markdown(
            """
            ## 2. Read source metadata without opening the test split

            Inspect the export's own class names, license, preprocessing notes, and train/validation members. Listing ZIP paths does not read image or label content; all later archive reads are explicitly restricted to `train/` and `valid/`.
            """
        ),
        code(
            """
            with ZipFile(ARCHIVE) as archive:
                members = archive.namelist()
                metadata = yaml.safe_load(archive.read("data.yaml"))
                dataset_readme = archive.read("README.roboflow.txt").decode("utf-8", "replace")

                class_names = metadata["names"]
                if isinstance(class_names, dict):
                    class_names = [class_names[i] for i in sorted(class_names)]
                class_names = list(class_names)
                assert metadata["nc"] == len(class_names) == 7

                split_files = {}
                for split in ("train", "valid"):
                    image_prefix = f"{split}/images/"
                    label_prefix = f"{split}/labels/"
                    image_members = sorted(n for n in members if n.startswith(image_prefix) and not n.endswith("/"))
                    label_members = sorted(n for n in members if n.startswith(label_prefix) and not n.endswith("/"))
                    split_files[split] = {"images": image_members, "labels": label_members}

                readme_classes = metadata.get("roboflow", {})
                print("License:", readme_classes.get("license"))
                print("Classes:", dict(enumerate(class_names)))
                print("Preprocessing notes:")
                print("\\n".join(line for line in dataset_readme.splitlines() if "resize" in line.lower() or "augmentation" in line.lower() or "includes" in line.lower()))
                print("Train/valid file counts:", {s: {k: len(v) for k, v in f.items()} for s, f in split_files.items()})

            # The test payload is not accessed in this notebook.
            """
        ),
        markdown(
            """
            ## 3. Validate image/label pairs and YOLO box geometry

            Empty label files are counted separately. A syntactically valid source box is not treated as a clinically verified label; this cell checks only format and geometry.
            """
        ),
        code(
            """
            split_rows = []
            class_box_counts = {split: Counter() for split in ("train", "valid")}
            class_image_counts = {split: Counter() for split in ("train", "valid")}
            split_summary = {}
            invalid_rows = []
            all_image_hashes = {"train": {}, "valid": {}}

            def label_is_valid(class_id, values, number_of_classes):
                if class_id < 0 or class_id >= number_of_classes or len(values) != 4:
                    return False
                if not all(math.isfinite(v) for v in values):
                    return False
                cx, cy, width, height = values
                if not (0 <= cx <= 1 and 0 <= cy <= 1 and 0 < width <= 1 and 0 < height <= 1):
                    return False
                return (cx - width / 2 >= -1e-6 and cx + width / 2 <= 1 + 1e-6
                        and cy - height / 2 >= -1e-6 and cy + height / 2 <= 1 + 1e-6)

            with ZipFile(ARCHIVE) as archive:
                for split in ("train", "valid"):
                    image_members = split_files[split]["images"]
                    label_members = split_files[split]["labels"]
                    image_by_stem = {Path(n).stem: n for n in image_members}
                    label_by_stem = {Path(n).stem: n for n in label_members}
                    missing_labels = sorted(set(image_by_stem) - set(label_by_stem))
                    orphan_labels = sorted(set(label_by_stem) - set(image_by_stem))
                    assert not missing_labels and not orphan_labels, (split, missing_labels[:5], orphan_labels[:5])

                    empty_label_files = 0
                    split_boxes = 0
                    for stem, image_name in image_by_stem.items():
                        image_bytes = archive.read(image_name)
                        image_sha = sha256_bytes(image_bytes)
                        all_image_hashes[split][image_name] = image_sha
                        label_name = label_by_stem[stem]
                        label_bytes = archive.read(label_name)
                        lines = [line.strip() for line in label_bytes.decode("utf-8", "replace").splitlines() if line.strip()]
                        if not lines:
                            empty_label_files += 1

                        image_classes = Counter()
                        for line_number, line in enumerate(lines, start=1):
                            fields = line.split()
                            try:
                                class_id = int(fields[0])
                                values = [float(v) for v in fields[1:]]
                                if len(fields) != 5 or not label_is_valid(class_id, values, len(class_names)):
                                    raise ValueError("invalid YOLO box row")
                                class_box_counts[split][class_id] += 1
                                image_classes[class_id] += 1
                                split_boxes += 1
                            except Exception as exc:
                                invalid_rows.append({"split": split, "label": label_name, "line": line_number,
                                                     "text": line, "error": str(exc)})

                        for class_id in image_classes:
                            class_image_counts[split][class_id] += 1
                        split_rows.append({
                            "split": split,
                            "image_member": image_name,
                            "label_member": label_name,
                            "image_sha256": image_sha,
                            "label_sha256": sha256_bytes(label_bytes),
                            "image_width": Image.open(__import__("io").BytesIO(image_bytes)).width,
                            "image_height": Image.open(__import__("io").BytesIO(image_bytes)).height,
                            "box_count": sum(image_classes.values()),
                            "class_counts_json": json.dumps({class_names[c]: n for c, n in sorted(image_classes.items())}),
                        })

                    split_summary[split] = {
                        "images": len(image_members),
                        "labels": len(label_members),
                        "positive_images": sum(bool(json.loads(row["class_counts_json"])) for row in split_rows if row["split"] == split),
                        "empty_label_files": empty_label_files,
                        "boxes": split_boxes,
                        "missing_label_files": len(missing_labels),
                        "orphan_label_files": len(orphan_labels),
                    }

            assert not invalid_rows, invalid_rows[:5]
            print("Split summary:", json.dumps(split_summary, indent=2))
            class_table = []
            for class_id, class_name in enumerate(class_names):
                row = {"class_id": class_id, "class_name": class_name}
                for split in ("train", "valid"):
                    row[f"{split}_boxes"] = class_box_counts[split][class_id]
                    row[f"{split}_positive_images"] = class_image_counts[split][class_id]
                class_table.append(row)
            display(__import__("pandas").DataFrame(class_table))
            """
        ),
        markdown(
            """
            ## 4. Exact-duplicate check within the inspected splits

            Compare image-byte SHA-256 values across train and validation. This catches exact duplicate files, not resized/recompressed copies or repeated patients under different images. No source test image is used.
            """
        ),
        code(
            """
            hashes_by_split = {
                split: Counter(all_image_hashes[split].values())
                for split in ("train", "valid")
            }
            train_hashes = set(all_image_hashes["train"].values())
            valid_hashes = set(all_image_hashes["valid"].values())
            duplicate_summary = {
                "train_repeated_hash_groups": sum(count > 1 for count in hashes_by_split["train"].values()),
                "valid_repeated_hash_groups": sum(count > 1 for count in hashes_by_split["valid"].values()),
                "train_valid_shared_exact_hashes": len(train_hashes & valid_hashes),
            }
            print(duplicate_summary)
            """
        ),
        markdown(
            """
            ## 5. Inspect every `spaced-teeth` training example

            The dataset reports only a small number of these boxes. Show target-centered crops from source-training images with the original source box outlined. These are a label-relevance review aid, not an adjudicated clinical review or a validation-selection rule.
            """
        ),
        code(
            """
            from io import BytesIO

            target_class_id = class_names.index("spaced-teeth")
            target_crops = []
            with ZipFile(ARCHIVE) as archive:
                for row in split_rows:
                    if row["split"] != "train":
                        continue
                    image_name = row["image_member"]
                    label_name = row["label_member"]
                    label_text = archive.read(label_name).decode("utf-8", "replace")
                    target_boxes = []
                    for line in label_text.splitlines():
                        fields = line.split()
                        if fields and int(fields[0]) == target_class_id:
                            cx, cy, bw, bh = map(float, fields[1:])
                            target_boxes.append((cx, cy, bw, bh))
                    if not target_boxes:
                        continue
                    image = Image.open(BytesIO(archive.read(image_name))).convert("RGB")
                    width, height = image.size
                    pixel_boxes = []
                    for cx, cy, bw, bh in target_boxes:
                        pixel_boxes.append(((cx - bw / 2) * width, (cy - bh / 2) * height,
                                            (cx + bw / 2) * width, (cy + bh / 2) * height))
                    union_x1 = min(box[0] for box in pixel_boxes)
                    union_y1 = min(box[1] for box in pixel_boxes)
                    union_x2 = max(box[2] for box in pixel_boxes)
                    union_y2 = max(box[3] for box in pixel_boxes)
                    margin_x = max(24, (union_x2 - union_x1) * 1.4)
                    margin_y = max(24, (union_y2 - union_y1) * 1.4)
                    crop_left = max(0, int(union_x1 - margin_x))
                    crop_top = max(0, int(union_y1 - margin_y))
                    crop_right = min(width, int(union_x2 + margin_x))
                    crop_bottom = min(height, int(union_y2 + margin_y))
                    crop = image.crop((crop_left, crop_top, crop_right, crop_bottom))
                    draw = ImageDraw.Draw(crop)
                    for x1, y1, x2, y2 in pixel_boxes:
                        draw.rectangle((int(x1 - crop_left), int(y1 - crop_top),
                                        int(x2 - crop_left), int(y2 - crop_top)),
                                       outline="red", width=3)
                    target_crops.append((image_name, crop, len(pixel_boxes)))

            fig, axes = plt.subplots(2, 4, figsize=(16, 8))
            for ax in axes.flat:
                ax.axis("off")
            for ax, (name, crop, box_count) in zip(axes.flat, target_crops):
                ax.imshow(crop)
                ax.set_title(f"{Path(name).name[:28]} | {box_count} box", fontsize=8)
            plt.suptitle("DentalMate v3 - all unique source-train spaced-teeth images (red = source box)")
            plt.tight_layout()
            plt.show()
            print("Unique source-train positive images:", len(target_crops),
                  "; displayed boxes:", sum(item[2] for item in target_crops))
            """
        ),
        markdown(
            """
            ## 6. Save the audit receipt and train/validation-only manifest

            The manifest deliberately has no test rows. Keep the immutable source archive and do not publish the notebook output without a separate image/privacy review.
            """
        ),
        code(
            """
            manifest_fields = ["split", "image_member", "label_member", "image_sha256", "label_sha256",
                               "image_width", "image_height", "box_count", "class_counts_json"]
            with MANIFEST_PATH.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=manifest_fields)
                writer.writeheader()
                writer.writerows(sorted(split_rows, key=lambda row: (row["split"], row["image_member"])))

            target_index = class_names.index("spaced-teeth")
            summary = {
                "dataset": "DentalMate v3",
                "source_url": metadata["roboflow"]["url"],
                "source_license": metadata["roboflow"]["license"],
                "archive_sha256": archive_sha256,
                "archive_bytes": ARCHIVE.stat().st_size,
                "source_test_opened": False,
                "classes": class_names,
                "splits": split_summary,
                "class_counts": class_table,
                "exact_duplicate_summary_train_valid_only": duplicate_summary,
                "invalid_label_rows": len(invalid_rows),
                "spaced_teeth_class_id": target_index,
                "spaced_teeth_train_boxes": class_box_counts["train"][target_index],
                "spaced_teeth_train_positive_images": class_image_counts["train"][target_index],
                "spaced_teeth_valid_boxes": class_box_counts["valid"][target_index],
                "spaced_teeth_valid_positive_images": class_image_counts["valid"][target_index],
                "manifest_path": str(MANIFEST_PATH.relative_to(ROOT)),
                "decision": "Reject as a standalone spacing experiment: only 9 spaced-teeth boxes in 8 train images and zero in source validation; label scope differs from project gap_or_spacing.",
            }
            (OUTPUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
            print(json.dumps(summary, indent=2))
            """
        ),
        markdown(
            """
            ## 7. Decision

            Do not submit this source for spacing GPU training. It has only 9 `spaced-teeth` boxes in 8 training images and no matching source-validation positives; `misaligned-teeth` has only 12 training boxes and 2 validation boxes. These counts are far too small for a useful matched detector experiment. Empty labels are not clinically verified negatives, and the source label definitions are not proven equivalent to the project's `gap_or_spacing` boxes.

            Keep the archive and this train/validation-only audit for provenance. The current 16.67 add-on ablation remains the next useful data result. Do not use DentalMate v3 to curate the project validation or claim improved metrics.
            """
        ),
    ]

    notebook = nbformat.v4.new_notebook(cells=cells)
    notebook.metadata = {
        "kernelspec": {"display_name": "DentalSelfie (Python 3.11)", "language": "python", "name": "dentalselfie-local"},
        "language_info": {"name": "python", "version": "3.11"},
        "dentalselfie": {"local_only": True, "source_test_opened": False},
    }
    nbformat.validate(notebook)
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(notebook, TARGET)
    print(f"Created {TARGET}")


if __name__ == "__main__":
    main()
