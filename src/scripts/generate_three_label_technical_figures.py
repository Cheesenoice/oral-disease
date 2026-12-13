"""Generate teaching figures for the three-label technical walkthrough.

The script reads only prepared public research images and collected run outputs.
It does not change datasets, labels, or model files.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
import numpy as np
from PIL import Image, ImageEnhance, ImageOps


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "reports" / "three_label_technical" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

BG = "#F6F8FC"
INK = "#182230"
MUTED = "#536273"
BLUE = "#2563EB"
TEAL = "#0F9D8A"
ORANGE = "#F08C32"
RED = "#D94F5C"
PURPLE = "#7556C8"
PALETTE = [BLUE, TEAL, ORANGE, PURPLE, RED]


def canvas(title: str, subtitle: str = ""):
    fig, ax = plt.subplots(figsize=(13, 7.2), facecolor=BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(0.04, 0.94, title, fontsize=23, weight="bold", color=INK, va="top")
    if subtitle:
        ax.text(0.04, 0.875, subtitle, fontsize=11.5, color=MUTED, va="top")
    return fig, ax


def box(ax, x, y, w, h, title, body="", color=BLUE, face="white", fs=12):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.018",
                           linewidth=1.8, edgecolor=color, facecolor=face)
    ax.add_patch(patch)
    ax.text(x + 0.02, y + h - 0.035, title, fontsize=fs, weight="bold", color=INK, va="top")
    if body:
        ax.text(x + 0.02, y + h - 0.085, body, fontsize=fs - 1.2, color=MUTED,
                va="top", linespacing=1.5)
    return patch


def arrow(ax, x1, y1, x2, y2, color=INK, lw=1.8):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=15, linewidth=lw, color=color))


def flow_overview():
    fig, ax = canvas("DentalSelfie: three independent detection branches",
                     "The current research does not train one shared three-class model.")
    branches = [
        ("CARIES", "Zenodo source", "1 label: visible_caries", "YOLOv8n baseline → YOLO26n", "mAP50 93.54% → 94.12%", BLUE),
        ("CALCULUS", "Kaggle source", "1 label: calculus", "YOLOv8n → YOLOv8s", "mAP50 49.25% → 49.33%", TEAL),
        ("GINGIVAL APPEARANCE", "Mendeley source", "3 labels: none / mild / marked", "YOLOv8n baseline → YOLO26n", "mAP50 53.52% → 54.37%", ORANGE),
    ]
    for i, (name, source, labels, models, metric, color) in enumerate(branches):
        y = 0.64 - i * 0.22
        box(ax, 0.05, y, 0.22, 0.15, name, source, color, fs=11.5)
        arrow(ax, 0.28, y + 0.075, 0.36, y + 0.075)
        box(ax, 0.37, y, 0.30, 0.15, labels, models, color, fs=11.5)
        arrow(ax, 0.68, y + 0.075, 0.76, y + 0.075)
        box(ax, 0.77, y, 0.19, 0.15, "Validation", metric, color, fs=10.8)
    ax.text(0.05, 0.08,
            "Separate datasets, label schemas, and validation sets → report each branch separately.",
            fontsize=13, color=INK, weight="bold")
    fig.savefig(OUT / "01_three_branch_overview.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def data_scale():
    fig, ax = plt.subplots(figsize=(12, 6.4), facecolor=BG)
    ax.set_facecolor(BG)
    tasks = ["Caries", "Gingival appearance", "Calculus"]
    train = [1522, 747, 350]
    valid = [327, 160, 239]
    y = np.arange(3)
    ax.barh(y, train, color=BLUE, label="Train")
    ax.barh(y, valid, left=train, color=ORANGE, label="Validation")
    for i, (tr, va) in enumerate(zip(train, valid)):
        ax.text(tr / 2, i, f"Train {tr:,}", color="white", va="center", ha="center", weight="bold")
        ax.text(tr + va / 2, i, f"Val {va:,}", color=INK, va="center", ha="center", fontsize=9, weight="bold")
    ax.set_yticks(y, tasks, fontsize=12)
    ax.invert_yaxis()
    ax.set_xlabel("Images used in the reported train/validation protocol", color=MUTED)
    ax.set_title("Data support differs sharply by label", loc="left", fontsize=21, weight="bold", color=INK, pad=20)
    ax.grid(axis="x", alpha=.18)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.legend(frameon=False, loc="lower right")
    ax.text(0, -0.95,
            "Caries and gum: prepared train/val splits. Calculus: conservative duplicate-grouped derivative; source test not used.",
            fontsize=10, color=MUTED)
    fig.tight_layout()
    fig.savefig(OUT / "02_train_validation_scale.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def find_image_and_label(dataset: str):
    image_dir = ROOT / "data" / "processed" / dataset / "dataset" / "images" / "train"
    label_dir = ROOT / "data" / "processed" / dataset / "dataset" / "labels" / "train"
    for image_path in sorted(image_dir.glob("*")):
        label_path = label_dir / f"{image_path.stem}.txt"
        if image_path.suffix.lower() in {".jpg", ".jpeg", ".png"} and label_path.exists() and label_path.stat().st_size:
            return image_path, label_path
    raise FileNotFoundError(f"No labeled {dataset} training image found")


def read_boxes(label_path: Path, width: int, height: int):
    rows = []
    for line in label_path.read_text(encoding="utf-8").splitlines():
        fields = line.split()
        if len(fields) != 5:
            continue
        cls, xc, yc, bw, bh = map(float, fields)
        x1, y1 = (xc - bw / 2) * width, (yc - bh / 2) * height
        x2, y2 = (xc + bw / 2) * width, (yc + bh / 2) * height
        rows.append((int(cls), x1, y1, x2, y2, xc, yc, bw, bh))
    return rows


def annotation_examples():
    fig, axes = plt.subplots(1, 3, figsize=(15, 6.5), facecolor=BG)
    specs = [
        ("caries", "Sâu răng: vùng tổn thương được khoanh hộp", BLUE, "visible_caries"),
        ("gum", "Viêm nướu: vùng ROI + mức độ nguồn", ORANGE, "none / mild / marked"),
    ]
    for ax, (task, title, color, label_text) in zip(axes[:2], specs):
        img_path, txt_path = find_image_and_label(task)
        image = Image.open(img_path).convert("RGB")
        w, h = image.size
        ax.imshow(image)
        for cls, x1, y1, x2, y2, *_ in read_boxes(txt_path, w, h)[:8]:
            ax.add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, lw=2.2, ec=color))
        ax.set_title(title, fontsize=12, weight="bold", color=INK)
        ax.axis("off")
        ax.text(.03, .03, label_text, transform=ax.transAxes, fontsize=10, color="white",
                bbox=dict(facecolor=color, alpha=.9, boxstyle="round,pad=.35"))
    calc = ROOT / "data" / "runs" / "calculus_grouped_v8n_v1" / "runs" / "calculus_grouped_v8n" / "val_batch0_labels.jpg"
    if not calc.exists():
        calc = ROOT / "data" / "runs" / "calculus_grouped_v8n_v1" / "runs" / "calculus_grouped_v8n" / "val_batch0_pred.jpg"
    axes[2].imshow(Image.open(calc).convert("RGB"))
    axes[2].set_title("Cao răng: source label boxes (validation montage)", fontsize=12, weight="bold", color=INK)
    axes[2].axis("off")
    fig.suptitle("What the model is taught to locate", x=.03, ha="left", fontsize=21, weight="bold", color=INK)
    fig.text(.03, .02, "Examples are source annotations, not independent clinical adjudication. Gingival classes describe visible appearance.", fontsize=10, color=MUTED)
    fig.tight_layout(rect=(0, .05, 1, .92))
    fig.savefig(OUT / "03_annotation_examples.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def preprocessing():
    img_path, label_path = find_image_and_label("caries")
    img = Image.open(img_path).convert("RGB")
    w, h = img.size
    side = 640
    scale = min(side / w, side / h)
    nw, nh = round(w * scale), round(h * scale)
    resized = img.resize((nw, nh), Image.Resampling.BILINEAR)
    padded = Image.new("RGB", (side, side), (114, 114, 114))
    left, top = (side - nw) // 2, (side - nh) // 2
    padded.paste(resized, (left, top))
    tensor = np.asarray(padded).astype(np.float32) / 255.0
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.6), facecolor=BG)
    axes[0].imshow(img)
    axes[0].set_title(f"1. Read RGB image\n{w} × {h} px", weight="bold", color=INK)
    axes[1].imshow(padded)
    axes[1].set_title("2. Resize proportionally + pad\nletterbox to 640 × 640", weight="bold", color=INK)
    axes[2].imshow(tensor)
    axes[2].set_title("3. Tensor / normalize\nH × W × RGB; values 0–1", weight="bold", color=INK)
    for ax in axes:
        ax.axis("off")
    fig.suptitle("Image preprocessing before YOLO sees a batch", x=.03, ha="left", fontsize=21, weight="bold", color=INK)
    fig.text(.03, .03, "Prepared caries/gum images: RGB JPEG, max edge 1280, no upscaling; detector training uses 640 px. Padding preserves aspect ratio.", fontsize=10, color=MUTED)
    fig.tight_layout(rect=(0, .07, 1, .91))
    fig.savefig(OUT / "04_preprocessing_letterbox.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def box_coordinate_demo():
    fig, ax = canvas("A bounding box is geometry plus a class", "YOLO label rows store normalized center x, center y, width, height.")
    ax.add_patch(Rectangle((.12, .22), .44, .52, facecolor="#E8EEF8", edgecolor="#AAB8CC", lw=2))
    ax.text(.34, .76, "image width W, height H", ha="center", color=MUTED, fontsize=12)
    # Box occupies 22% of the image width and 21% of image height.
    x1, y1, x2, y2 = .12 + .25 * .44, .22 + .36 * .52, .12 + .47 * .44, .22 + .57 * .52
    ax.add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1, facecolor="#FAD9D5", edgecolor=RED, lw=3))
    ax.plot([x1, x2], [(y1 + y2) / 2] * 2, "--", color=RED)
    ax.plot([(x1 + x2) / 2] * 2, [y1, y2], "--", color=RED)
    ax.text(.65, .63, "Source pixel box", fontsize=14, weight="bold", color=INK)
    ax.text(.65, .56, "(x1, y1, x2, y2)", fontsize=12, color=MUTED)
    ax.text(.65, .43, "Convert to normalized YOLO format", fontsize=13, weight="bold", color=INK)
    ax.text(.65, .35, "class_id  xc/W  yc/H  box_width/W  box_height/H", fontsize=10.5, color=BLUE)
    ax.text(.65, .25, "Example: 0   0.36   0.465   0.22   0.21", fontsize=10.5, color=INK,
            bbox=dict(boxstyle="round,pad=.5", facecolor="white", edgecolor=BLUE))
    ax.text(.1, .1, "For a real image, the class id comes from the audited mapping; coordinates must stay inside [0, 1].", fontsize=11, color=MUTED)
    fig.savefig(OUT / "05_yolo_box_coordinates.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def augmentation_demo():
    img_path, _ = find_image_and_label("caries")
    img = Image.open(img_path).convert("RGB")
    variants = [img, ImageOps.mirror(img), ImageEnhance.Brightness(img).enhance(.78), ImageEnhance.Color(img).enhance(1.35)]
    titles = ["Source crop", "Horizontal flip", "Brightness shift", "Color shift"]
    fig, axes = plt.subplots(1, 4, figsize=(15, 5.5), facecolor=BG)
    for ax, im, title in zip(axes, variants, titles):
        ax.imshow(im)
        ax.set_title(title, fontsize=12, weight="bold", color=INK)
        ax.axis("off")
    fig.suptitle("Augmentation: teach the detector to tolerate capture variation", x=.03, ha="left", fontsize=21, weight="bold", color=INK)
    fig.text(.03, .03, "Generated demonstration only. Actual augmentation probabilities differ by notebook/config; boxes must be transformed together with pixels.", fontsize=10, color=MUTED)
    fig.tight_layout(rect=(0, .07, 1, .9))
    fig.savefig(OUT / "06_augmentation_demo.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def model_diagram():
    fig, ax = canvas("Model design: pretrained one-stage detector", "One model is trained per dataset/task branch; the detection head predicts box + class + confidence.")
    box(ax, .04, .50, .18, .22, "Image", "RGB → 640 × 640\nletterbox", BLUE)
    arrow(ax, .23, .61, .31, .61)
    box(ax, .32, .50, .20, .22, "Backbone", "Extract visual features\npretrained COCO weights", PURPLE)
    arrow(ax, .53, .61, .60, .61)
    box(ax, .61, .50, .16, .22, "Neck", "Fuse scales\nsmall + large patterns", TEAL)
    arrow(ax, .78, .61, .83, .61)
    box(ax, .84, .50, .12, .22, "Head", "Boxes\nclasses", ORANGE, fs=11)
    box(ax, .17, .16, .28, .19, "Training signals", "box localization loss\nclass loss\nYOLOv8 also uses DFL", BLUE, fs=11)
    box(ax, .54, .16, .29, .19, "Validation", "match predicted boxes to truth\ncompute precision / recall / AP", TEAL, fs=11)
    arrow(ax, .42, .49, .31, .37, color=BLUE)
    arrow(ax, .90, .49, .69, .37, color=TEAL)
    ax.text(.05, .08, "Baseline: YOLOv8n. Comparisons: YOLO26n for caries/gum; YOLOv8s for calculus. All initialized from pretrained weights.", fontsize=11, weight="bold", color=INK)
    fig.savefig(OUT / "07_detector_model_design.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def comparison_results():
    labels = ["Caries\nYOLOv8n", "Caries\nYOLO26n", "Gum*\nYOLOv8n", "Gum*\nYOLO26n", "Calculus\nYOLOv8n", "Calculus\nYOLOv8s"]
    ap50 = [93.5446, 94.1227, 53.5213, 54.3716, 49.2472, 49.3350]
    ap = [72.7273, 73.0115, 29.2851, 28.6981, 21.0835, 22.1479]
    x = np.arange(len(labels))
    width = .36
    fig, ax = plt.subplots(figsize=(14, 7), facecolor=BG)
    ax.set_facecolor(BG)
    ax.bar(x - width / 2, ap50, width, label="mAP@0.50", color=BLUE)
    ax.bar(x + width / 2, ap, width, label="mAP@0.50:0.95", color=ORANGE)
    for xx, yy in zip(x - width / 2, ap50):
        ax.text(xx, yy + 1.2, f"{yy:.1f}", ha="center", fontsize=9, color=INK)
    for xx, yy in zip(x + width / 2, ap):
        ax.text(xx, yy + 1.2, f"{yy:.1f}", ha="center", fontsize=9, color=INK)
    ax.set_ylim(0, 108)
    ax.set_ylabel("Validation mean average precision (%)")
    ax.set_xticks(x, labels, fontsize=10)
    ax.set_title("Validation results — keep each dataset/task separate", loc="left", fontsize=21, weight="bold", color=INK, pad=18)
    ax.grid(axis="y", alpha=.18)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.legend(frameon=False, ncol=2, loc="upper right")
    ax.text(.01, -.21, "*Gum is a 3-class gingival-appearance detector (none / mild / marked), not one binary gingivitis label. Single-seed validation; no test results.", transform=ax.transAxes, fontsize=10, color=MUTED)
    fig.tight_layout()
    fig.savefig(OUT / "08_validation_metrics.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def learning_curves():
    specs = [
        ("Caries / YOLOv8n", ROOT / "data/runs/E0_full_v4/experiments/E0_caries_seed42/results.csv", "metrics/mAP50(B)"),
        ("Gum / YOLOv8n", ROOT / "data/runs/E0_full_v4/experiments/E0_gum_seed42/results.csv", "metrics/mAP50(B)"),
        ("Calculus / YOLOv8n", ROOT / "data/runs/calculus_grouped_v8n_v1/runs/calculus_grouped_v8n/results.csv", "metrics/mAP50(B)"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.4), facecolor=BG)
    for ax, (title, path, metric) in zip(axes, specs):
        if not path.exists():
            ax.text(.5, .5, f"Missing collected curve\n{path.name}", ha="center", va="center")
            continue
        with path.open(newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        epochs = [int(float(r.get("epoch", i))) + 1 for i, r in enumerate(rows)]
        vals = [100 * float(r[metric]) for r in rows if r.get(metric, "")]
        ax.plot(epochs[:len(vals)], vals, color=BLUE if "Caries" in title else TEAL if "Gum" in title else ORANGE, lw=2.6)
        ax.set_title(title, fontsize=12, weight="bold", color=INK)
        ax.set_xlabel("Epoch")
        ax.set_ylabel("Validation mAP50 (%)")
        ax.grid(alpha=.2)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Learning curves: validation signal across training", x=.03, ha="left", fontsize=21, weight="bold", color=INK)
    fig.text(.03, .02, "Curves are from collected runs; their scales and dataset difficulty differ, so compare model variants only within the same branch.", fontsize=10, color=MUTED)
    fig.tight_layout(rect=(0, .06, 1, .9))
    fig.savefig(OUT / "09_training_curves.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def prediction_montage():
    paths = [
        ("Caries: validation predictions", ROOT / "data/runs/E0_full_v4/experiments/E0_caries_seed42/val_batch0_pred.jpg"),
        ("Gingival appearance: validation predictions", ROOT / "data/runs/E0_full_v4/experiments/E0_gum_seed42/val_batch0_pred.jpg"),
        ("Calculus: validation predictions", ROOT / "data/runs/calculus_grouped_v8n_v1/runs/calculus_grouped_v8n/val_batch0_pred.jpg"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(16, 6), facecolor=BG)
    for ax, (title, path) in zip(axes, paths):
        if path.exists():
            ax.imshow(Image.open(path).convert("RGB"))
            ax.set_title(title, loc="left", fontsize=13, weight="bold", color=INK)
        else:
            ax.text(.5, .5, f"Collected image unavailable: {path.name}", ha="center", va="center")
        ax.axis("off")
    fig.suptitle("Actual saved validation prediction mosaics", x=.03, ha="left", fontsize=21, weight="bold", color=INK)
    fig.text(.03, .02, "Real collected outputs; boxes are qualitative examples. Metrics use the full locked validation split.", fontsize=10, color=MUTED)
    fig.tight_layout(rect=(0, .07, 1, .89))
    fig.savefig(OUT / "10_actual_validation_predictions.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    for fn in [flow_overview, data_scale, annotation_examples, preprocessing,
               box_coordinate_demo, augmentation_demo, model_diagram,
               comparison_results, learning_curves, prediction_montage]:
        fn()
    print(f"Generated 10 figures in {OUT}")


if __name__ == "__main__":
    main()
