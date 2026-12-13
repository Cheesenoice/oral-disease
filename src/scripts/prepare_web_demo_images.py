"""Copy a few annotated validation examples into a local presentation folder.

The script only reads `val`/`valid` images and annotations. It never opens a
test split and does not alter the source datasets.
"""

from __future__ import annotations

import csv
import hashlib
import io
import zipfile
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data" / "demo_images"
IMAGE_DIR = OUTPUT / "images"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def label_classes(text: str) -> set[int]:
    classes = set()
    for row in text.splitlines():
        parts = row.split()
        if parts:
            classes.add(int(float(parts[0])))
    return classes


def choose_folder_example(label_dir: Path, image_dir: Path, class_id: int, split: str) -> tuple[bytes, str]:
    if split not in {"val", "valid"}:
        raise ValueError(f"Refusing non-validation split: {split}")
    for label_path in sorted(label_dir.glob("*.txt")):
        if class_id not in label_classes(label_path.read_text(encoding="utf-8", errors="replace")):
            continue
        for suffix in (".jpg", ".jpeg", ".png", ".webp"):
            image_path = image_dir / f"{label_path.stem}{suffix}"
            if image_path.is_file():
                return image_path.read_bytes(), image_path.relative_to(ROOT).as_posix()
    raise FileNotFoundError(f"No positive validation example for class {class_id} in {label_dir}")


def choose_zip_example(archive: Path, class_id: int, class_name: str) -> tuple[bytes, str]:
    with zipfile.ZipFile(archive) as bundle:
        # Only validation members are read; test entries are neither opened nor extracted.
        label_members = sorted(
            name for name in bundle.namelist()
            if name.startswith("valid/labels/") and name.endswith(".txt")
        )
        for label_member in label_members:
            labels = bundle.read(label_member).decode("utf-8", errors="replace")
            if class_id not in label_classes(labels):
                continue
            stem = Path(label_member).stem
            for suffix in (".jpg", ".jpeg", ".png", ".webp"):
                image_member = f"valid/images/{stem}{suffix}"
                if image_member in bundle.namelist():
                    return bundle.read(image_member), f"{archive.relative_to(ROOT).as_posix()}::{image_member} ({class_name})"
    raise FileNotFoundError(f"No validation image for `{class_name}` in {archive}")


def save_example(filename: str, title: str, label: str, source: str, raw: bytes, split: str = "validation") -> dict[str, str]:
    with Image.open(io.BytesIO(raw)) as image:
        image.verify()
    path = IMAGE_DIR / filename
    path.write_bytes(raw)
    return {
        "filename": filename,
        "title": title,
        "source_label_present": label,
        "split": split,
        "source": source,
        "sha256": sha256(raw),
    }


def main() -> None:
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    examples = []

    source_specs = [
        ("01_visible_caries.jpg", "Sâu răng", ROOT / "data/processed/caries/dataset/labels/val", ROOT / "data/processed/caries/dataset/images/val", 0, "caries prepared validation split"),
        ("02_gum_inflammation.jpg", "Viêm nướu theo nhãn nguồn", ROOT / "data/processed/gum/dataset/labels/val", ROOT / "data/processed/gum/dataset/images/val", 1, "gingival prepared validation split"),
        ("03_calculus.jpg", "Cao răng", ROOT / "data/runs/calculus_v3/calculus_data/labels/val", ROOT / "data/runs/calculus_v3/calculus_data/images/val", 0, "calculus source validation split"),
        ("04_crowding.jpg", "Răng chen chúc theo nhãn nguồn", ROOT / "data/processed/alignment_crowding_gigikita_v1/valid/labels", ROOT / "data/processed/alignment_crowding_gigikita_v1/valid/images", 0, "GigiKita grouped validation derivative"),
    ]
    for filename, title, labels, images, class_id, source in source_specs:
        raw, relative = choose_folder_example(labels, images, class_id, "val" if labels.name == "val" else "valid")
        examples.append(save_example(filename, title, str(class_id), f"{source}: {relative}", raw))

    visible_zip = ROOT / "data/processed/alignment_visible_v2/alignment_visible_v2_train_valid.zip"
    for class_id, filename, title, label_name in [
        (0, "05_gap_or_spacing.jpg", "Khoảng thưa theo nhãn nguồn", "gap_or_spacing"),
        (1, "06_malposition.jpg", "Sai lệch vị trí theo nhãn nguồn", "malposition_present"),
    ]:
        raw, source = choose_zip_example(visible_zip, class_id, label_name)
        examples.append(save_example(filename, title, label_name, source, raw))

    dental_app_zip = ROOT / "data/raw/alignment_external/dental_app_v8/original.zip"
    raw, source = choose_zip_example(dental_app_zip, 3, "diastema")
    examples.append(save_example("07_midline_diastema.jpg", "Khe thưa đường giữa theo nhãn nguồn", "diastema", source, raw))

    with (OUTPUT / "demo_manifest.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=list(examples[0]))
        writer.writeheader()
        writer.writerows(examples)

    readme = """# DentalSelfie demo images\n\nThese local-only images are example positives copied from the source **validation** partitions for an in-person UI walkthrough. They are not independent test examples, do not establish model accuracy, and should not be published as a test set. See `demo_manifest.csv` for the source, source annotation class and SHA-256 of each image. No `test` split was read. The app itself does not save uploaded images.\n\n| File | Use in demo |\n|---|---|\n"""
    readme += "\n".join(f"| `{row['filename']}` | {row['title']} |" for row in examples)
    readme += "\n\nStart the UI with `python src/web_demo/server.py` from the repository root.\n"
    (OUTPUT / "README.md").write_text(readme, encoding="utf-8")
    print(f"Prepared {len(examples)} validation-only demo images under {IMAGE_DIR}")
    for row in examples:
        print(f"{row['filename']}: {row['source_label_present']} ({row['sha256'][:12]}...)" )


if __name__ == "__main__":
    main()
