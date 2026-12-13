"""Create filename-labelled box overlays for spacing add-on train review."""
from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "docs/reports/alignment/teeth_gap_v1/manifest.csv"
SOURCE = ROOT / "data/processed/teeth_gap_v1_screened2/train"
OUT = ROOT / "docs/reports/alignment/teeth_gap_v1/image_level_review_named"
EXPECTED_MANIFEST_SHA = "9c413bc2f2e811c22fb3e31f46f7ce584840fca75c5d6b99372ce17f1cb94036"


def main() -> None:
    assert hashlib.sha256(MANIFEST.read_bytes()).hexdigest() == EXPECTED_MANIFEST_SHA
    rows = pd.read_csv(MANIFEST)
    rows = rows[rows.split.eq("train")].sort_values("output_image").reset_index(drop=True)
    assert len(rows) == 119
    OUT.mkdir(parents=True, exist_ok=True)
    cols, per_page, tile_w, tile_h = 4, 32, 320, 280
    for page, start in enumerate(range(0, len(rows), per_page), 1):
        subset = rows.iloc[start : start + per_page]
        nrows = (len(subset) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tile_w, nrows * tile_h), "white")
        draw = ImageDraw.Draw(sheet)
        for local, row in enumerate(subset.itertuples(index=False)):
            image_path = SOURCE / "images" / row.output_image
            label_path = SOURCE / "labels" / f"{Path(row.output_image).stem}.txt"
            image = Image.open(image_path).convert("RGB")
            image.thumbnail((tile_w - 12, tile_h - 48))
            col, grid_row = local % cols, local // cols
            x = col * tile_w + (tile_w - image.width) // 2
            y = grid_row * tile_h + 24
            sheet.paste(image, (x, y))
            for line in label_path.read_text(encoding="utf-8").splitlines():
                _, cx, cy, bw, bh = map(float, line.split())
                draw.rectangle(
                    (
                        x + (cx - bw / 2) * image.width,
                        y + (cy - bh / 2) * image.height,
                        x + (cx + bw / 2) * image.width,
                        y + (cy + bh / 2) * image.height,
                    ),
                    outline="red",
                    width=3,
                )
            draw.text(
                (col * tile_w + 4, grid_row * tile_h + 4),
                f"row={start + local} | {row.output_image} | group={row.group} boxes={row.boxes}",
                fill="black",
            )
        sheet.save(OUT / f"train_named_{page:02d}_of_04.jpg", quality=90)
    print(f"Created box-overlay atlases for {len(rows)} train images at {OUT}")


if __name__ == "__main__":
    main()
