"""Prepare a train-only, scale-preserving context-crop ablation for GHQWDO v2."""

from __future__ import annotations

import hashlib
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pandas as pd
from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[2]
SOURCE_PACKAGE = ROOT / ".venv/work/kaggle/ghqwdo_v2_crop_source/ghqwdo_v2_diastema_positive_train_only.zip"
EXPECTED_PACKAGE_SHA256 = "becfefe26a9fd7080d86048430897aee38eac30f3740272110c3bf7836f4a299"
CANDIDATE_MANIFEST = ROOT / "data/manifests/ghqwdo_v2_diastema_positive_train_candidates.csv"
OUT = ROOT / ".venv/work/audit_ghqwdo/panel_crop_dataset"
CROP_SIDE = 320
CANVAS_SIDE = 640


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def context_crop(image: Image.Image, labels: list[str]) -> tuple[Image.Image, list[str], tuple[int, int], bool]:
    """Crop around the largest target box; translate labels without resizing pixels."""
    width, height = image.size
    if (width, height) != (CANVAS_SIDE, CANVAS_SIDE):
        raise ValueError(f"Expected padded 640x640 source, got {(width, height)}")

    boxes = []
    for line in labels:
        fields = line.split()
        if len(fields) != 5 or fields[0] != "0":
            raise ValueError(f"Expected one-class YOLO row, got: {line}")
        xc, yc, bw, bh = map(float, fields[1:])
        boxes.append((xc, yc, bw, bh))
    if not boxes:
        raise ValueError("Positive candidate image has no diastema target")

    selected = max(boxes, key=lambda b: b[2] * b[3])
    center_x, center_y = selected[0] * CANVAS_SIDE, selected[1] * CANVAS_SIDE
    x0, y0 = round(center_x - CROP_SIDE / 2), round(center_y - CROP_SIDE / 2)

    crop = Image.new("RGB", (CROP_SIDE, CROP_SIDE), "black")
    sx0, sy0 = max(0, x0), max(0, y0)
    sx1, sy1 = min(width, x0 + CROP_SIDE), min(height, y0 + CROP_SIDE)
    crop.paste(image.crop((sx0, sy0, sx1, sy1)), (sx0 - x0, sy0 - y0))

    # Place the crop on a 640 canvas at native pixel scale. This is translation
    # only; the target is not magnified and the box width/height do not change.
    canvas = Image.new("RGB", (CANVAS_SIDE, CANVAS_SIDE), "black")
    offset = (CANVAS_SIDE - CROP_SIDE) // 2
    canvas.paste(crop, (offset, offset))
    transformed = []
    partial_target_visible = False
    for class_id, xc, yc, bw, bh in [(0, *box) for box in boxes]:
        px, py = xc * CANVAS_SIDE, yc * CANVAS_SIDE
        x_left, x_right = px - bw * CANVAS_SIDE / 2, px + bw * CANVAS_SIDE / 2
        y_top, y_bottom = py - bh * CANVAS_SIDE / 2, py + bh * CANVAS_SIDE / 2
        if x_left < x0 or x_right > x0 + CROP_SIDE or y_top < y0 or y_bottom > y0 + CROP_SIDE:
            intersects_crop = (
                min(x_right, x0 + CROP_SIDE) > max(x_left, x0)
                and min(y_bottom, y0 + CROP_SIDE) > max(y_top, y0)
            )
            partial_target_visible |= intersects_crop
            continue
        new_xc = (offset + px - x0) / CANVAS_SIDE
        new_yc = (offset + py - y0) / CANVAS_SIDE
        transformed.append(f"{class_id} {new_xc:.8f} {new_yc:.8f} {bw:.8f} {bh:.8f}")
    if not transformed:
        raise ValueError("Context crop removed every target box")
    return canvas, transformed, (x0, y0), partial_target_visible


def draw_overlay(image: Image.Image, labels: list[str]) -> Image.Image:
    output = image.copy()
    draw = ImageDraw.Draw(output)
    for line in labels:
        _, xc, yc, bw, bh = line.split()
        xc, yc, bw, bh = map(float, (xc, yc, bw, bh))
        x1 = (xc - bw / 2) * CANVAS_SIDE
        y1 = (yc - bh / 2) * CANVAS_SIDE
        x2 = (xc + bw / 2) * CANVAS_SIDE
        y2 = (yc + bh / 2) * CANVAS_SIDE
        draw.rectangle((x1, y1, x2, y2), outline="red", width=3)
    return output


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(SOURCE_PACKAGE.read_bytes()).hexdigest()
    assert digest == EXPECTED_PACKAGE_SHA256, digest
    source_rows = []
    partial_exclusions = []
    overlay_examples = []
    with ZipFile(SOURCE_PACKAGE) as source:
        package_manifest = pd.read_csv(BytesIO(source.read("manifest.csv")))
        assert len(package_manifest) == 572  # candidate source package lock
        assert package_manifest.output_image.is_unique
        for row in package_manifest.itertuples(index=False):
            image_bytes = source.read(f"train/images/{row.output_image}")
            label_bytes = source.read(f"train/labels/{row.output_label}")
            assert sha256_bytes(image_bytes) == row.image_sha256
            assert sha256_bytes(label_bytes) == row.output_target_label_sha256
            labels = [line for line in label_bytes.decode("utf-8").splitlines() if line.strip()]
            with Image.open(BytesIO(image_bytes)) as im:
                image = im.convert("RGB")
            crop, crop_labels, origin, partial_visible = context_crop(image, labels)
            if partial_visible:
                partial_exclusions.append({
                    "source_image": row.output_image,
                    "source_group": row.source_group,
                    "reason": "a second target box would be only partially visible in the crop",
                })
                continue
            stem = Path(row.output_image).stem + "_context"
            image_path = OUT / "train/images" / f"{stem}.jpg"
            label_path = OUT / "train/labels" / f"{stem}.txt"
            image_path.parent.mkdir(parents=True, exist_ok=True)
            label_path.parent.mkdir(parents=True, exist_ok=True)
            crop.save(image_path, quality=95, subsampling=0)
            label_path.write_text("\n".join(crop_labels) + "\n", encoding="utf-8")
            source_rows.append({
                "output_image": row.output_image,
                "output_crop_image": f"train/images/{image_path.name}",
                "output_crop_label": f"train/labels/{label_path.name}",
                "source_group": row.source_group,
                "image_sha256": row.image_sha256,
                "source_label_sha256": row.source_label_sha256,
                "crop_image_sha256": sha256_bytes(image_path.read_bytes()),
                "crop_label_sha256": sha256_bytes(label_path.read_bytes()),
                "source_boxes": int(row.diastema_boxes),
                "crop_boxes": len(crop_labels),
                "crop_x0": origin[0],
                "crop_y0": origin[1],
                "crop_side_px": CROP_SIDE,
                "canvas_side_px": CANVAS_SIDE,
                "pixel_scale_preserved": True,
            })
            if len(overlay_examples) < 12:
                overlay_examples.append(draw_overlay(crop, crop_labels))

    output_manifest = pd.DataFrame(source_rows)
    output_manifest.to_csv(OUT / "crop_manifest.csv", index=False)
    pd.DataFrame(partial_exclusions).to_csv(OUT / "excluded_partial_target_crops.csv", index=False)
    assert output_manifest.source_group.is_unique
    assert (output_manifest.crop_boxes > 0).all()
    assert output_manifest.pixel_scale_preserved.all()
    summary = {
        "method": "one 320px target-centered context crop per deduplicated positive source image, padded on a 640px canvas",
        "source_package_sha256": digest,
        "source_archive_sha256": "5f4d9a6c974b6a43521119b1edd6f3c17cf67c24aa62e1eebb6c5b0b9b95521a",
        "candidate_manifest_sha256": hashlib.sha256(CANDIDATE_MANIFEST.read_bytes()).hexdigest(),
        "source_positive_images": 572,
        "source_images_excluded_for_partial_visible_target": len(partial_exclusions),
        "crop_images": len(output_manifest),
        "source_boxes_in_retained_images": int(output_manifest.source_boxes.sum()),
        "retained_crop_boxes": int(output_manifest.crop_boxes.sum()),
        "target_boxes_outside_crop": int((output_manifest.source_boxes - output_manifest.crop_boxes).sum()),
        "unique_source_groups": int(output_manifest.source_group.nunique()),
        "crop_side_px": CROP_SIDE,
        "canvas_side_px": CANVAS_SIDE,
        "test_source_opened": False,
        "validation_modified": False,
        "pixel_scale_preserved": True,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    # Contact sheet: show the actual model canvas, with transformed target boxes.
    sheet = Image.new("RGB", (4 * 250, 3 * 270), "white")
    draw = ImageDraw.Draw(sheet)
    for index, im in enumerate(overlay_examples):
        x, y = (index % 4) * 250, (index // 4) * 270
        im.thumbnail((240, 240))
        sheet.paste(im, (x + (250 - im.width) // 2, y + 20))
        draw.text((x + 5, y + 4), f"sample {index + 1}", fill="black")
    sheet.save(OUT / "crop_overlay_gallery.jpg", quality=92)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
