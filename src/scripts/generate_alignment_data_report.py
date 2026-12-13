"""Create EDA figures and curated source-label examples for the alignment report."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / "docs/reports/alignment/data_process/figures"
MANIFEST = ROOT / "docs/reports/alignment/external_candidates_2026-11-18/train_valid_image_manifest.csv"
AUDIT = ROOT / "docs/reports/alignment/external_candidates_2026-11-18/audit_summary.json"
DUPES = ROOT / "docs/reports/alignment/external_candidates_2026-11-18/duplicate_refinement_summary.json"
WORK = ROOT / ".venv/work/alignment_external_audit"
PREPARED = ROOT / "data/processed/alignment_crowding_gigikita_v1"
FIG.mkdir(parents=True, exist_ok=True)

BG, INK, MUTED = "#F5F7F2", "#203631", "#66766D"
GREEN, ORANGE, PURPLE, TEAL, RED = "#227656", "#D18B3C", "#7865A3", "#2A8990", "#B75B53"
plt.rcParams.update({"font.family": "DejaVu Sans"})


def save(fig: plt.Figure, name: str) -> None:
    fig.savefig(FIG / name, dpi=170, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rows_from_manifest() -> list[dict]:
    with MANIFEST.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def box_rows(label_path: Path, target_id: int) -> list[tuple[float, float, float, float]]:
    boxes = []
    if not label_path.exists():
        return boxes
    for raw in label_path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        parts = raw.split()
        if len(parts) < 5:
            continue
        try:
            cls = int(float(parts[0])); values = [float(value) for value in parts[1:]]
        except ValueError:
            continue
        if cls != target_id or not all(math.isfinite(value) for value in values):
            continue
        if len(values) == 4:
            cx, cy, width, height = values
            boxes.append((cx - width / 2, cy - height / 2, cx + width / 2, cy + height / 2))
        elif len(values) >= 6 and len(values) % 2 == 0:
            xs, ys = values[0::2], values[1::2]
            boxes.append((min(xs), min(ys), max(xs), max(ys)))
    return boxes


def clarity_score(image_path: Path) -> float:
    image = Image.open(image_path).convert("RGB")
    gray = np.asarray(image.convert("L"), dtype=np.float32)
    if min(gray.shape) < 240:
        return 0.0
    edge = np.asarray(image.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.float32)
    sharpness = float(edge.var())
    brightness = float(gray.mean())
    exposure = max(0.0, 1.0 - abs(brightness - 135.0) / 150.0)
    return sharpness * exposure


def candidate_rows() -> list[dict]:
    audit = read_json(AUDIT)
    class_order = {item["source_id"]: item["class_names_in_source_order"] for item in audit["sources"]}
    manifest_rows = rows_from_manifest()
    specs = [
        ("GigiKita", "gigikita_discloration_v1", "crowded", 2),
        ("FIPDZ", "crowded_teeth_fipdz_v1", "Crowded - v1 2025-10-29 10-35am", 0),
        ("Dental App v8", "dental_app_v8", "diastema", 3),
        ("Dental App v8", "dental_app_v8", "spacing", 4),
    ]
    candidates = []
    for source, source_id, label_name, cls in specs:
        for row in manifest_rows:
            if row["source"] != source_id or (row["split"] != "valid" and not (source_id == "dental_app_v8" and row["split"] == "train")):
                continue
            if int(json.loads(row["class_box_counts_json"]).get(label_name, 0)) < 1:
                continue
            image_path = WORK / source_id / row["relative_image"]
            label_path = image_path.parent.parent / "labels" / f"{image_path.stem}.txt"
            boxes = box_rows(label_path, cls)
            if image_path.exists() and boxes:
                candidates.append({"source": source, "source_id": source_id, "label": label_name,
                                   "class_id": cls, "image": image_path, "label_path": label_path,
                                   "boxes": boxes, "score": clarity_score(image_path), "sha256": row["sha256"],
                                   "source_image": row["relative_image"], "split": row["split"]})
    # The main crowding model uses the post-dedup derivative; do not present
    # pre-dedup GigiKita examples as though they came from its final split.
    with (PREPARED / "manifest.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["split"] != "valid" or row["target_present"].lower() != "true":
                continue
            image_path = PREPARED / "valid/images" / f"{row['sample_id']}.jpg"
            label_path = PREPARED / "valid/labels" / f"{row['sample_id']}.txt"
            boxes = box_rows(label_path, 0)
            if image_path.exists() and boxes:
                candidates.append({"source": "GigiKita grouped", "source_id": "gigikita_grouped",
                                   "label": "crowded", "class_id": 0, "image": image_path,
                                   "label_path": label_path, "boxes": boxes,
                                   "score": clarity_score(image_path), "sha256": row["source_image_sha256"],
                                   "source_image": row["source_image"], "split": "valid"})
    return candidates


def grouped_candidates(candidates: list[dict]) -> dict[str, list[dict]]:
    groups = {
        "GigiKita grouped": [item for item in candidates if item["source_id"] == "gigikita_grouped"],
        "FIPDZ": [item for item in candidates if item["source_id"] == "crowded_teeth_fipdz_v1"],
        "Dental App diastema": [item for item in candidates if item["label"] == "diastema"],
        "Dental App spacing": [item for item in candidates if item["label"] == "spacing"],
    }
    for key in groups:
        groups[key] = sorted(groups[key], key=lambda item: item["score"], reverse=True)
    return groups


def source_eda(candidates: list[dict]) -> None:
    audit, dupes = read_json(AUDIT), read_json(DUPES)
    by_id = {item["source_id"]: item for item in audit["sources"]}
    ids = ["gigikita_discloration_v1", "crowded_teeth_fipdz_v1", "dental_app_v8"]
    labels = ["GigiKita v1", "FIPDZ v1", "Dental App v8"]
    values = [by_id[s]["archive_inventory"]["split_inventory"] for s in ids]
    train = [values[i]["train"]["image_files"] for i in range(3)]
    valid = [values[i]["valid"]["image_files"] for i in range(3)]
    fig, axes = plt.subplots(1, 2, figsize=(14, 6.5), facecolor=BG)
    x = np.arange(3); w = .34
    axes[0].bar(x-w/2, train, w, color=GREEN, label="Train images")
    axes[0].bar(x+w/2, valid, w, color=ORANGE, label="Validation images")
    axes[0].set_xticks(x, labels); axes[0].set_ylabel("Images in source split")
    axes[0].set_title("Ảnh nguồn được audit", loc="left", fontsize=14, weight="bold", color=INK)
    axes[0].legend(frameon=False); axes[0].grid(axis="y", alpha=.16)
    for i, (tr, va) in enumerate(zip(train, valid)):
        axes[0].text(i-w/2, tr+90, f"{tr:,}", ha="center", fontsize=9)
        axes[0].text(i+w/2, va+90, f"{va:,}", ha="center", fontsize=9)
    axes[0].spines[["top", "right", "left"]].set_visible(False)

    labels2 = ["GigiKita\ncrowded", "FIPDZ\nCrowded", "Dental App\ndiastema", "Dental App\nspacing"]
    raw_train = [4045, 1332, 20, 77]; raw_valid = [1239, 231, 2, 5]
    colors = [GREEN, RED, PURPLE, TEAL]
    pos = np.arange(4)
    axes[1].bar(pos, raw_train, color=colors, alpha=.9, label="Train boxes")
    axes[1].bar(pos, raw_valid, bottom=raw_train, color=colors, alpha=.35, label="Validation boxes")
    axes[1].set_xticks(pos, labels2); axes[1].set_ylabel("Boxes in source export")
    axes[1].set_title("Support box theo nhãn gốc", loc="left", fontsize=14, weight="bold", color=INK)
    axes[1].legend(frameon=False); axes[1].grid(axis="y", alpha=.16)
    for i, (tr, va) in enumerate(zip(raw_train, raw_valid)):
        axes[1].text(i, tr+va+max(22, (tr+va)*.025), f"{tr:,} / {va:,}", ha="center", fontsize=9)
    axes[1].spines[["top", "right", "left"]].set_visible(False)
    fig.suptitle("EDA: quy mô ảnh và độ mất cân bằng nhãn", x=.035, ha="left", fontsize=21, weight="bold", color=INK)
    fig.text(.04, .015, "Số box theo export nguồn; đây không phải số người hay số ca độc lập. GigiKita cuối cùng được grouping/deduplicate riêng.", fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, .06, 1, .9), w_pad=2)
    save(fig, "02_source_and_label_eda.png")

    # EDA of file dimensions/aspect ratios from the frozen train/valid manifest.
    resolution = {}
    for source_id in ids:
        resolution[source_id] = [(int(r["width"]), int(r["height"])) for r in rows_from_manifest()
                                 if r["source"] == source_id and not r["decode_error"]]
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.5), facecolor=BG)
    for source_id, label, color in zip(ids, labels, [GREEN, RED, PURPLE]):
        dims = resolution[source_id]
        axes[0].scatter([w for w, _ in dims], [h for _, h in dims], s=11, alpha=.30, color=color, label=label)
        ratios = [w / h for w, h in dims if h]
        axes[1].hist(ratios, bins=np.linspace(.4, 2.4, 24), alpha=.46, color=color, label=label)
    axes[0].set_xlabel("Width (px)"); axes[0].set_ylabel("Height (px)")
    axes[0].set_title("Kích thước ảnh", loc="left", color=INK, weight="bold")
    axes[1].set_xlabel("Width / height"); axes[1].set_ylabel("Image count")
    axes[1].set_title("Phân bố tỉ lệ khung hình", loc="left", color=INK, weight="bold")
    for ax in axes:
        ax.grid(alpha=.15); ax.legend(frameon=False, fontsize=8)
    fig.suptitle("EDA: ảnh không cùng một quy cách chụp / export", x=.04, ha="left", fontsize=20, weight="bold", color=INK)
    fig.text(.04, .015, "Manifest chỉ chứa train/validation. Đa dạng kích thước và aspect ratio là lý do giữ aspect ratio khi resize/letterbox.", fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, .06, 1, .9), w_pad=2)
    save(fig, "03_image_geometry_eda.png")


def duplicate_figure() -> None:
    audit, summary = read_json(AUDIT), read_json(DUPES)
    cross = summary["cross_source"]
    c = summary["cross_source_crowding_annotation_agreement"]
    fig, ax = plt.subplots(figsize=(13, 7), facecolor=BG); ax.set_facecolor(BG)
    ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.text(.04, .95, "Audit near-duplicate trước khi gộp nguồn", fontsize=22, weight="bold", color=INK, va="top")
    cards = [
        ("Ảnh so sánh", "8,238 train/validation rows\nKhông mở test source", GREEN),
        ("Ứng viên cross-source", f"{cross['pairs']:,} cặp equal-dHash\n{cross['strong_candidates']:,} strong visual candidates", ORANGE),
        ("Leakage risk", f"{cross['cross_split_pairs']:,} cặp train–validation\nở các nguồn khác nhau", RED),
        ("Khác biệt box", f"Box-count agreement {c['target_box_count_agreement_fraction']*100:.1f}%\nSame target presence 100%", PURPLE),
    ]
    for i, (title, body, color) in enumerate(cards):
        x = .04 + (i % 2) * .48; y = .58 - (i // 2) * .34
        ax.add_patch(FancyBboxPatch((x, y), .43, .25, boxstyle="round,pad=.018,rounding_size=.02", facecolor="white", edgecolor=color, linewidth=2))
        ax.text(x+.025, y+.19, title, fontsize=13, weight="bold", color=INK)
        ax.text(x+.025, y+.12, body, fontsize=11, color=MUTED, va="top", linespacing=1.4)
    ax.text(.05, .08, "dHash chỉ tạo ứng viên để rà soát; không chứng minh cùng bệnh nhân. Vì vậy chọn một nguồn crowding chính, không cộng validation của nhiều export.", fontsize=11, color=INK, weight="bold", wrap=True)
    save(fig, "04_duplicate_and_merge_decision.png")


def processing_flow() -> None:
    fig, ax = plt.subplots(figsize=(14, 5.8), facecolor=BG); ax.set_facecolor(BG)
    ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.text(.04, .94, "Quy trình xử lý data: giữ nguồn, chuẩn hóa có kiểm soát", fontsize=21, weight="bold", color=INK, va="top")
    steps = [
        ("1 · Provenance", "ZIP nguyên bản\nSHA-256 + version", GREEN),
        ("2 · Tách split", "Chỉ train/valid\nTest không đọc", ORANGE),
        ("3 · Parse nhãn", "YOLO box / polygon\nCOCO category ID", PURPLE),
        ("4 · Audit", "Pairing, geometry,\nclass ID, image decode", TEAL),
        ("5 · Deduplicate", "SHA / dHash / ORB\nReview ứng viên", RED),
        ("6 · Derivative", "Chọn một nguồn\nmanifest split khóa", GREEN),
    ]
    xs = [.025, .185, .345, .505, .665, .825]
    for i, ((title, body, color), x) in enumerate(zip(steps, xs)):
        ax.add_patch(FancyBboxPatch((x, .40), .14, .30, boxstyle="round,pad=.008,rounding_size=.02", facecolor="white", edgecolor=color, linewidth=2))
        ax.text(x+.012, .63, title, fontsize=10.2, weight="bold", color=INK, va="top")
        ax.text(x+.012, .53, body, fontsize=9.4, color=MUTED, va="top", linespacing=1.4)
        if i < len(steps)-1:
            ax.annotate("", xy=(xs[i+1]-.012, .55), xytext=(x+.14, .55), arrowprops={"arrowstyle":"->", "lw":1.6, "color":MUTED})
    ax.text(.05, .20, "Không sửa file gốc · không đổi nghĩa class · không coi thiếu box là khỏe · không dùng test để chọn model", fontsize=12, weight="bold", color=RED)
    ax.text(.05, .10, "Cuối cùng chỉ nhánh crowding của GigiKita được khóa thành bộ train/validation riêng. Diastema/spacing giữ ở nguồn khảo sát vì chưa đủ support.", fontsize=10.5, color=INK)
    save(fig, "01_data_workflow.png")


def sample_figure(groups: dict[str, list[dict]]) -> None:
    gigikita_front = next((item for item in groups["GigiKita grouped"]
                           if "1004_png.rf.ea6803ae1920d63de06d10ee18161942" in item["source_image"]),
                          groups["GigiKita grouped"][0] if groups["GigiKita grouped"] else None)
    dental_diastema = next((item for item in groups["Dental App diastema"]
                            if "123_jpg.rf.594d5b340d10af944faf6d850e36ec2a" in item["source_image"]),
                           groups["Dental App diastema"][0] if groups["Dental App diastema"] else None)
    dental_spacing = next((item for item in groups["Dental App spacing"]
                           if dental_diastema and item["image"] == dental_diastema["image"]),
                          groups["Dental App spacing"][0] if groups["Dental App spacing"] else None)
    specs = [
        ("Crowding · GigiKita · validation", gigikita_front, GREEN),
        ("Crowding · FIPDZ · validation", groups["FIPDZ"][0] if groups["FIPDZ"] else None, RED),
        ("Midline diastema · Dental App · train", dental_diastema, PURPLE),
        ("Spacing · Dental App · train", dental_spacing, TEAL),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(13, 9), facecolor=BG); axes = axes.flat
    for ax, (title, item, color) in zip(axes, specs):
        ax.axis("off"); ax.set_facecolor("white")
        if item is None:
            ax.text(.5, .5, "No source-valid example", ha="center", va="center", color=MUTED); continue
        image = Image.open(item["image"]).convert("RGB")
        w, h = image.size
        # Crop around all target boxes with context, preserving the teeth around the finding.
        pixel_boxes = [(x1*w, y1*h, x2*w, y2*h) for x1,y1,x2,y2 in item["boxes"]]
        x1=min(b[0] for b in pixel_boxes);y1=min(b[1] for b in pixel_boxes);x2=max(b[2] for b in pixel_boxes);y2=max(b[3] for b in pixel_boxes)
        bw=max(x2-x1, .12*w);bh=max(y2-y1, .12*h)
        cx=(x1+x2)/2;cy=(y1+y2)/2
        crop_w=min(w,max(bw*3.4,bh*2.2));crop_h=min(h,max(bh*3.4,bw*1.15))
        left=max(0,min(w-crop_w,cx-crop_w/2));top=max(0,min(h-crop_h,cy-crop_h/2))
        image=image.crop((int(left),int(top),int(left+crop_w),int(top+crop_h)))
        draw=ImageDraw.Draw(image)
        for bx1,by1,bx2,by2 in pixel_boxes:
            coords=(bx1-left,by1-top,bx2-left,by2-top)
            draw.rectangle(coords,outline=color,width=max(3,int(min(image.size)/180)))
        ax.imshow(image);ax.set_title(title,loc="left",fontsize=12,weight="bold",color=INK,pad=8)
    fig.suptitle("Ảnh ví dụ theo nhãn và nguồn annotation",x=.035,ha="left",fontsize=21,weight="bold",color=INK)
    fig.text(.04,.015,"Crop quanh vùng răng để nhìn rõ box; ảnh train/validation chỉ minh họa nhãn nguồn, không đại diện toàn bộ dữ liệu hay đánh giá độ chính xác. Không chỉnh sửa box.",fontsize=9,color=MUTED)
    fig.tight_layout(rect=(0,.05,1,.91),w_pad=1.4,h_pad=1.4)
    save(fig,"05_clear_labeled_examples.png")


def main() -> None:
    candidates = candidate_rows()
    groups = grouped_candidates(candidates)
    source_eda(candidates)
    duplicate_figure()
    processing_flow()
    sample_figure(groups)
    print(f"Generated 5 figures in {FIG}")
    for path in sorted(FIG.glob("*.png")):
        print(path.name, path.stat().st_size)
    for name, items in groups.items():
        print(name, len(items), "candidates", "selected:", items[0]["image"].name if items else "none")


if __name__ == "__main__":
    main()
