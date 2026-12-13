from pathlib import Path
import ast
import csv
import hashlib
import json
import shutil
import textwrap

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[2]
NOTEBOOKS = ROOT / "notebooks/alignment"
STAGING = ROOT / ".venv/work/kaggle/crowding_mosaic_ablation"
NAME = "16_53_crowding_mosaic_ablation.ipynb"
SOURCE = NOTEBOOKS / "16_42_crowding_fipdz_addon_yolo26s.ipynb"
REFERENCE = ROOT / ".venv/work/kaggle/crowding_fipdz_addon_yolo26s/kernel-metadata.json"
QUALITY_CSV = ROOT / "docs/reports/alignment/crowding_quality_dev_selection.csv"

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
previous = nbf.read(SOURCE, as_version=4)
notebook = nbf.v4.new_notebook(metadata=previous.metadata)
quality_sha = "4b722db70ca898369a175564d9936af31bfad37e09e6623468fa8ae6bc99613e"
quality_bytes = QUALITY_CSV.read_bytes()
assert hashlib.sha256(quality_bytes).hexdigest() == quality_sha
quality_text = quality_bytes.decode("utf-8")
quality_ids = [row["sample_id"] for row in csv.DictReader(quality_text.splitlines())
               if row["quality_subset"] == "True"]
assert len(quality_ids) == len(set(quality_ids)) == 765

worker = textwrap.dedent('''
    import argparse
    import time
    from ultralytics import YOLO

    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--weights", required=True)
    parser.add_argument("--runs", required=True)
    parser.add_argument("--arm", required=True)
    parser.add_argument("--device", type=int, required=True)
    parser.add_argument("--mosaic", type=float, required=True)
    args = parser.parse_args()

    started = time.monotonic()
    model = YOLO(args.weights)

    def stop_at_budget(trainer):
        if time.monotonic() - started >= 4 * 3600:
            trainer.stop = True
            print("Four-hour epoch-boundary guard reached.", flush=True)

    model.add_callback("on_train_epoch_end", stop_at_budget)
    model.train(
        data=args.data, imgsz=640, epochs=35, patience=6,
        batch=16, workers=4, device=args.device, seed=42, deterministic=True,
        optimizer="AdamW", lr0=0.001, cos_lr=True, amp=True,
        fliplr=0.5, flipud=0.0, degrees=5.0, translate=0.05, scale=0.10,
        hsv_h=0.005, hsv_s=0.25, hsv_v=0.15,
        mosaic=args.mosaic, close_mosaic=5, save=True, save_period=5, plots=True,
        project=args.runs, name=args.arm, exist_ok=True,
    )
''').strip()

notebook.cells = [
    md("""# 16.53 - Does removing mosaic improve crowding detection?

Mosaic in the previous FIPDZ add-on run had probability 0.5. Its saved initial training overlay shows targets and adjacent teeth cut by image boundaries. Compare the original mosaic setting with zero mosaic to test the value of preserving arch context. Both arms use the fixed GigiKita split and screened train-only FIPDZ addition. The previous 69.76% AP50 / 32.76% AP50-95 result is a historical reference."""),
    *previous.cells[1:11],
    md("""## 6. Pin the environment and initialize both arms

Both arms use the same pretrained weights, one T4 per worker and a batch of 16. The earlier run used distributed training with global batch 32. Interpret the mosaic effect from the two new arms."""),
    code('''%pip -q install ultralytics==8.4.183
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from ultralytics import YOLO
import ultralytics

assert ultralytics.__version__ == "8.4.183"
assert len(GPU_NAMES) >= 2 and all("T4" in name for name in GPU_NAMES[:2]), GPU_NAMES
assert not (BASE_ROOT / "test").exists()
assert len(list((BASE_ROOT / "valid" / "images").glob("*.jpg"))) == 1357

RUN_ROOT = Path("/kaggle/working/crowding_mosaic")
RUN_ROOT.mkdir(exist_ok=True)
initial_model = YOLO("yolo26s.pt")
weights = Path(initial_model.ckpt_path).resolve()
assert weights.is_file(), weights
initialization_sha = sha256_file(weights)
print({"initialization_sha256": initialization_sha, "gpu_names": GPU_NAMES})
'''),
    md("""## 7. Train the matched pair

Each worker starts from the same checkpoint and logs its own effective arguments, training curves and weights. The epoch-boundary guard stops a worker near four hours. Inspect completion and the actual epoch counts before drawing conclusions."""),
    code('''worker_path = RUN_ROOT / "train_worker.py"
worker_path.write_text(''' + repr(worker) + ''', encoding="utf-8")
arms = {"mosaic_control": (0, 0.5), "no_mosaic": (1, 0.0)}

def train_arm(arm, device, mosaic):
    log_path = RUN_ROOT / f"{arm}.log"
    command = [
        sys.executable, "-u", str(worker_path),
        "--data", str(DATA_YAML), "--weights", str(weights),
        "--runs", str(RUN_ROOT), "--arm", arm,
        "--device", str(device), "--mosaic", str(mosaic),
    ]
    with log_path.open("w", encoding="utf-8") as log:
        subprocess.run(
            command, stdout=log, stderr=subprocess.STDOUT,
            timeout=5 * 3600, check=True, env={**os.environ, "PYTHONUTF8": "1"},
        )
    return log_path

with ThreadPoolExecutor(max_workers=2) as pool:
    jobs = {name: pool.submit(train_arm, name, *config) for name, config in arms.items()}
    for name, job in jobs.items():
        print({"arm": name, "log": str(job.result())}, flush=True)

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for name, (_, mosaic) in arms.items():
    run = RUN_ROOT / name
    effective = yaml.safe_load((run / "args.yaml").read_text())
    assert effective["mosaic"] == mosaic
    history = pd.read_csv(run / "results.csv")
    history.columns = history.columns.str.strip()
    assert (run / "weights/best.pt").is_file()
    for ax, metric in zip(axes, ["metrics/mAP50(B)", "metrics/mAP50-95(B)"]):
        ax.plot(history["epoch"], history[metric], label=name)
        ax.set_title(metric)
        ax.set_xlabel("Epoch")
        ax.legend()
    print({"arm": name, "epochs": len(history), "mosaic": mosaic})
plt.tight_layout()
plt.show()
'''),
    md("""## 8. Evaluate both checkpoints on locked cohorts

The full 1,357-image set determines selection. The 765-image quality subset uses the existing frozen selection manifest. All scores use single-pass 640 px inference with the same evaluator."""),
    code('''quality_ids = """''' + "\n".join(" ".join(quality_ids[i:i + 6]) for i in range(0, 765, 6)) + '''""".split()
quality_root = Path("/kaggle/working/crowding_quality")
valid_rows = base_manifest.set_index("sample_id").loc[quality_ids]
assert len(valid_rows) == 765 and valid_rows["split"].eq("valid").all()
for kind, suffix in [("images", ".jpg"), ("labels", ".txt")]:
    destination = quality_root / "valid" / kind
    destination.mkdir(parents=True, exist_ok=True)
    for sample_id in quality_ids:
        source = BASE_ROOT / "valid" / kind / (sample_id + suffix)
        shutil.copyfile(source, destination / source.name)
quality_yaml = quality_root / "quality.yaml"
quality_yaml.write_text(yaml.safe_dump({
    "path": str(quality_root), "train": str(TRAIN_IMAGES),
    "val": "valid/images", "names": ["crowded"],
}), encoding="utf-8")

rows = []
for name in arms:
    run = RUN_ROOT / name
    best = run / "weights/best.pt"
    for cohort, data, images in [
        ("primary", DATA_YAML, 1357), ("quality_subset", quality_yaml, 765)
    ]:
        metrics = YOLO(str(best)).val(
            data=str(data), split="val", imgsz=640, batch=32,
            device=0, workers=4, plots=True,
            project=str(RUN_ROOT / "evaluation"), name=f"{name}_{cohort}", exist_ok=True,
        )
        rows.append({
            "arm": name, "cohort": cohort, "images": images,
            "epochs_completed": len(pd.read_csv(run / "results.csv")),
            "best_sha256": sha256_file(best), "precision": float(metrics.box.mp),
            "recall": float(metrics.box.mr), "ap50": float(metrics.box.map50),
            "ap50_95": float(metrics.box.map),
        })
results = pd.DataFrame(rows)
display(results.drop(columns="best_sha256"))
'''),
    md("""## 9. Save evidence and apply the screening rule

Repeat the candidate on another seed if it gains at least one percentage point AP50 versus the matched control, reaches 70% AP50, and maintains AP50-95 on the full validation."""),
    code('''primary = results[results.cohort == "primary"].set_index("arm")
candidate = primary.loc["no_mosaic"]
control = primary.loc["mosaic_control"]
delta_ap50 = float(candidate.ap50 - control.ap50)
delta_ap50_95 = float(candidate.ap50_95 - control.ap50_95)
summary = {
    "model": "YOLO26s",
    "seed": SEED,
    "ultralytics": ultralytics.__version__,
    "base_manifest_sha256": BASE_MANIFEST_SHA256,
    "addon_manifest_sha256": ADDON_MANIFEST_SHA256,
    "quality_selection_sha256": "''' + quality_sha + '''",
    "initialization_sha256": initialization_sha,
    "source_test_used": False,
    "patient_independence_verified": False,
    "primary_delta_ap50": delta_ap50,
    "primary_delta_ap50_95": delta_ap50_95,
    "qualifies_for_seed_repeat": bool(
        candidate.ap50 >= 0.70 and delta_ap50 >= 0.01 and delta_ap50_95 >= 0
    ),
    "results": rows,
}
results.to_csv(RUN_ROOT / "comparison.csv", index=False)
(RUN_ROOT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
'''),
]
for cell in notebook.cells:
    if cell.cell_type == "code":
        ast.parse("\n".join(line for line in cell.source.splitlines() if not line.startswith("%")))
        cell.outputs = []
        cell.execution_count = None
ast.parse(worker)
nbf.validate(notebook)
nbf.write(notebook, NOTEBOOKS / NAME)
STAGING.mkdir(parents=True, exist_ok=True)
shutil.copyfile(NOTEBOOKS / NAME, STAGING / NAME)
metadata = json.loads(REFERENCE.read_text(encoding="utf-8-sig"))
metadata.update(
    id="trihuynhviprovcl/ds-crowding-mosaic-ablation-20261122",
    title="DS Crowding Mosaic Ablation 20261122",
    code_file=NAME,
)
(STAGING / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
print(STAGING)

