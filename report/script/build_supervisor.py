"""Regenerate supervisor figures and the notebook reading index from repository evidence."""
from pathlib import Path
import csv
import json
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPORT = Path(__file__).resolve().parents[1]
ROOT = REPORT.parent
FIG = REPORT / "figure"
INDEX = REPORT / "06_notebook_register"


def natural_order(path):
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", path.name)]


def notebook_index():
    INDEX.mkdir(exist_ok=True)
    chapters = []
    for folder, title in [("", "Shared protocol and ROI studies"), ("gingivitis", "Gingival localization"),
                          ("calculus", "Calculus"), ("alignment", "Spacing and crowding")]:
        paths = sorted((ROOT / "notebooks" / folder).glob("*.ipynb"), key=natural_order)
        page = (folder or "shared") + ".md"
        chapters.append(f"- [{title} ({len(paths)} notebooks)]({page})")
        rows = [f"# {title}", "", "| Notebook | Task from the notebook introduction |", "|---|---|"]
        for path in paths:
            cells = json.loads(path.read_text(encoding="utf-8-sig"))["cells"]
            lines = [line.strip() for cell in cells if cell["cell_type"] == "markdown"
                     for line in "".join(cell["source"]).splitlines() if line.strip()]
            title_line = next((line.lstrip("# ") for line in lines if line.startswith("# ")), path.stem)
            intro = next((line for line in lines if len(line) > 40 and line[0].isalpha()), "")
            text = title_line + (". " + intro if intro and len(intro) < 300 else "")
            rows.append(f"| [{path.stem}](../../{path.relative_to(ROOT).as_posix()}) | {text.replace('|', '/')} |")
        (INDEX / page).write_text("\n".join(rows) + "\n", encoding="utf-8")
    (INDEX / "README.md").write_text("# 6. Notebook register\n\nEach entry opens its canonical notebook. The task describes its purpose. Completed runs and promotion decisions are documented in the label chapters.\n\n" + "\n".join(chapters) + "\n", encoding="utf-8")


def figures():
    FIG.mkdir(exist_ok=True)
    source = ROOT / "docs/reports/data_preparation/split_summary.csv"
    with source.open(encoding="utf-8-sig") as handle:
        splits = {(r["task"], r["split"]): int(r["images"]) for r in csv.DictReader(handle)}
    fig, ax = plt.subplots(figsize=(8.2, 3.1))
    offsets = [0, 0]
    for split, color in [("train", "#155d59"), ("val", "#337b95"), ("test", "#6c628a")]:
        counts = [splits[task, split] for task in ("caries", "gum")]
        bars = ax.barh(["Caries", "Gingival regions"], counts, left=offsets, label=split, color=color)
        ax.bar_label(bars, label_type="center", color="white")
        offsets = [a + b for a, b in zip(offsets, counts)]
    ax.set_title("Original prepared image splits", loc="left")
    ax.set_xlabel("Images in split manifest")
    ax.legend(ncol=3, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG / "supervisor_splits.png", dpi=170)
    plt.close(fig)

    source = ROOT / "docs/FINAL_METRIC_SELECTION_2026-11-24.md"
    table = source.read_text(encoding="utf-8").split("## Per-task")[0]
    labels = ["Caries · 327 images", "Gingival regions · 160 images", "Calculus · 127 crops",
              "Crowding · 1,357 images", "Spacing · 477 images"]
    rows = [line.split("|")[2] for line in table.splitlines() if " detection |" in line]
    if len(rows) != len(labels):
        raise ValueError("Review the detector table before updating this figure.")
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for y, row in enumerate(rows):
        ap50, ap95 = map(float, re.findall(r"(\d+\.\d+)%", row)[:2])
        ax.plot([ap95, ap50], [y, y], color="#b8c8c5", zorder=0)
        for value, color, legend, offset in [(ap95, "#426e99", "mAP50–95", -3), (ap50, "#136556", "mAP50", 3)]:
            ax.scatter(value, y, color=color, label=legend if y == 0 else None)
            ax.annotate(f"{value:.2f}", (value, y), xytext=(offset, 5), textcoords="offset points",
                        ha="right" if offset < 0 else "left", fontsize=9)
    ax.set(yticks=range(5), yticklabels=labels, xlim=(0, 103), ylim=(4.5, -.6), xlabel="Average precision (%)")
    ax.set_title("Selected detectors on their respective validation views", loc="left")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG / "supervisor_detectors.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    notebook_index()
    figures()
