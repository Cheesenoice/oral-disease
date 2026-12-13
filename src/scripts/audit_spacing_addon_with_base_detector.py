"""Create a train-only label-disagreement queue for the external spacing add-on.

This is an ObjectLab-inspired triage aid, not an automatic label adjudicator.
The detector was trained on the locked project source, not on the external set.
Validation and test images are never read by this script.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "docs/reports/alignment/teeth_gap_v1/manifest.csv"
ADDON_ROOT = ROOT / "data/processed/teeth_gap_v1_screened2/train"
WEIGHTS = ROOT / "data/runs/spacing_visible_specialist_26_v1/runs/spacing_specialist_26s/weights/best.pt"
MODEL_SUMMARY = ROOT / "data/runs/spacing_visible_specialist_26_v1/summary.json"
OUT = ROOT / "docs/reports/alignment/teeth_gap_v1/base_detector_train_review"
EXPECTED_ADDON_MANIFEST = "9c413bc2f2e811c22fb3e31f46f7ce584840fca75c5d6b99372ce17f1cb94036"
EXPECTED_PROJECT_CHECKPOINT = "339f1ddcd097f5da1b71d6e785f17f420d7ec049884fdbdadc799a9a30c4d298"
CONF = 0.25
IOU_MATCH = 0.50


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def box_iou(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)), dtype=np.float32)
    left = np.maximum(a[:, None, :2], b[None, :, :2])
    right = np.minimum(a[:, None, 2:], b[None, :, 2:])
    wh = np.maximum(right - left, 0)
    inter = wh[..., 0] * wh[..., 1]
    area_a = np.maximum(a[:, 2] - a[:, 0], 0) * np.maximum(a[:, 3] - a[:, 1], 0)
    area_b = np.maximum(b[:, 2] - b[:, 0], 0) * np.maximum(b[:, 3] - b[:, 1], 0)
    return inter / np.maximum(area_a[:, None] + area_b[None, :] - inter, 1e-9)


def greedy_match_count(overlaps: np.ndarray, threshold: float) -> tuple[int, int, int]:
    """Return one-to-one TP, unmatched GT and unmatched prediction counts."""
    pairs = [(float(overlaps[i, j]), i, j)
             for i in range(overlaps.shape[0]) for j in range(overlaps.shape[1])
             if overlaps[i, j] >= threshold]
    pairs.sort(reverse=True)
    used_gt: set[int] = set()
    used_pred: set[int] = set()
    for _, i, j in pairs:
        if i not in used_gt and j not in used_pred:
            used_gt.add(i)
            used_pred.add(j)
    return len(used_gt), overlaps.shape[0] - len(used_gt), overlaps.shape[1] - len(used_pred)


def read_gt(label_path: Path, width: int, height: int) -> np.ndarray:
    rows = []
    for line in label_path.read_text(encoding="utf-8").splitlines():
        cls, xc, yc, bw, bh = map(float, line.split())
        if cls != 0:
            raise ValueError(f"Unexpected class id {cls}: {label_path}")
        cx, cy, w, h = xc * width, yc * height, bw * width, bh * height
        rows.append([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2])
    return np.asarray(rows, dtype=np.float32).reshape(-1, 4)


def main() -> None:
    assert sha256(MANIFEST) == EXPECTED_ADDON_MANIFEST
    assert sha256(WEIGHTS) == EXPECTED_PROJECT_CHECKPOINT
    model_meta = json.loads(MODEL_SUMMARY.read_text(encoding="utf-8"))
    assert model_meta["source_manifest_sha256"] == "38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b"
    assert model_meta["source_test_used"] is False
    manifest = pd.read_csv(MANIFEST)
    train = manifest.loc[manifest["split"].eq("train")].copy()
    assert len(train) == 119 and train["group"].nunique() == 57
    assert not manifest["source_split"].eq("test").any()

    image_paths = [ADDON_ROOT / "images" / name for name in train["output_image"].tolist()]
    for record, image_path in zip(train.itertuples(index=False), image_paths):
        label_path = ADDON_ROOT / "labels" / f"{Path(record.output_image).stem}.txt"
        assert sha256(image_path) == record.image_sha256, image_path
        assert sha256(label_path) == record.label_sha256, label_path
    model = YOLO(str(WEIGHTS))
    results = model.predict(source=[str(p) for p in image_paths], imgsz=640, conf=CONF,
                            iou=0.70, max_det=100, batch=8, device="cpu", verbose=False)
    rows = []
    overlays = []
    for record, image_path, prediction in zip(train.itertuples(index=False), image_paths, results):
        label_path = ADDON_ROOT / "labels" / f"{Path(record.output_image).stem}.txt"
        with Image.open(image_path) as opened:
            width, height = opened.size
            image = opened.convert("RGB")
        gt = read_gt(label_path, width, height)
        if prediction.boxes is None:
            pred = np.empty((0, 4), dtype=np.float32)
            confs = np.empty((0,), dtype=np.float32)
        else:
            pred = prediction.boxes.xyxy.cpu().numpy().astype(np.float32)
            confs = prediction.boxes.conf.cpu().numpy().astype(np.float32)
        overlaps = box_iou(gt, pred)
        _, unmatched_gt, unmatched_pred = greedy_match_count(overlaps, IOU_MATCH)
        best_iou = overlaps.max(axis=1).tolist() if len(gt) and len(pred) else [0.0] * len(gt)
        score = unmatched_gt + unmatched_pred
        rows.append({
            "group": int(record.group), "image": record.output_image, "label": str(label_path.relative_to(ROOT)),
            "image_sha256": record.image_sha256, "gt_boxes": len(gt), "pred_boxes_conf025": len(pred),
            "unmatched_gt_iou050": unmatched_gt, "unmatched_pred_iou050": unmatched_pred,
            "max_iou_per_gt": json.dumps([round(float(x), 4) for x in best_iou]),
            "pred_confidences": json.dumps([round(float(x), 4) for x in confs]),
            "triage_score": score,
        })
        overlays.append((score, record.group, record.output_image, image, gt, pred, confs))

    OUT.mkdir(parents=True, exist_ok=True)
    table = pd.DataFrame(rows).sort_values(["triage_score", "unmatched_gt_iou050", "unmatched_pred_iou050"], ascending=False)
    table.to_csv(OUT / "disagreement_queue.csv", index=False)
    sheet_rows = sorted(overlays, key=lambda x: (x[0], x[1]), reverse=True)[:24]
    cw, ch, cols = 320, 250, 4
    sheet = Image.new("RGB", (cols * cw, 6 * (ch + 35)), "white")
    draw = ImageDraw.Draw(sheet)
    for idx, (score, group, name, image, gt, pred, confs) in enumerate(sheet_rows):
        orig_w, orig_h = image.size
        image.thumbnail((cw - 10, ch - 10))
        x0 = (idx % cols) * cw + (cw - image.width) // 2
        y0 = (idx // cols) * (ch + 35) + 4
        sheet.paste(image, (x0, y0))
        sx, sy = image.width / orig_w, image.height / orig_h
        draw = ImageDraw.Draw(sheet)
        for box in gt:
            x1, y1, x2, y2 = box * np.array([sx, sy, sx, sy]) + np.array([x0, y0, x0, y0])
            draw.rectangle((x1, y1, x2, y2), outline=(255, 40, 20), width=3)
        for box, conf in zip(pred, confs):
            x1, y1, x2, y2 = box * np.array([sx, sy, sx, sy]) + np.array([x0, y0, x0, y0])
            draw.rectangle((x1, y1, x2, y2), outline=(20, 170, 255), width=2)
            draw.text((x1, max(y0, y1 - 12)), f"{conf:.2f}", fill=(0, 90, 180))
        draw.text(((idx % cols) * cw + 5, (idx // cols) * (ch + 35) + ch + 6),
                  f"rank={idx+1} group={group} GT={len(gt)} pred={len(pred)} discord={score}", fill="black")
    sheet_path = OUT / "top24_disagreement_gt_red_pred_blue.jpg"
    sheet.save(sheet_path, quality=90)
    summary = {
        "method": "project-only detector train-label disagreement queue (ObjectLab-inspired, not reproduced)",
        "project_checkpoint_sha256": sha256(WEIGHTS), "project_train_manifest_sha256": model_meta["source_manifest_sha256"],
        "external_train_manifest_sha256": EXPECTED_ADDON_MANIFEST, "external_train_images": len(train),
        "external_train_groups": int(train.group.nunique()), "source_test_opened": False,
        "external_validation_opened": False, "confidence_threshold": CONF, "review_matching_iou": IOU_MATCH,
        "images_with_any_disagreement": int((table.triage_score > 0).sum()),
        "disagreement_score_p50_p90_max": [int(x) for x in np.percentile(table.triage_score, [50, 90, 100])],
        "automatic_relabeling": False,
        "caveat": "Cross-domain disagreement is only a review signal; do not treat it as proof that an annotation is wrong.",
        "queue_csv": "disagreement_queue.csv", "review_gallery": sheet_path.name,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
