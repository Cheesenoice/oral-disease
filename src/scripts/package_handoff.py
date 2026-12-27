"""Build a private Kaggle recovery bundle from an explicit allowlist. No network calls."""
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".venv/work/kaggle/e11_handoff"
APP = ROOT / "clinic-system/android-app"
DOC = ROOT / "docs/handoff"
GROUPS = {
    "01_caries": ("01_", "02_", "03_", "04_", "10_2_"),
    "02_gingiva": ("15_1_", "15_2n_", "15_12_"),
    "03_calculus": ("14_21_", "14_25_", "14_47_"),
    "04_crowding": ("16_20_", "16_21_", "16_54_", "16_55_"),
    "05_spacing": ("16_62_", "16_64_", "16_70_"),
}
SECRET = re.compile(rb"KGAT_[A-Za-z0-9]+|AIza[\w-]{30}|gh[pousr]_\w{24}|hf_\w{24}|BEGIN [A-Z ]*PRIVATE KEY")


def load(path):
    return json.loads(path.read_bytes())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if any(OUT.iterdir()):
        raise SystemExit(f"Use an empty staging folder: {OUT}")
    files = {}
    models = {row["label"]: row for row in load(APP / "models/manifest.json")}
    runs = load(DOC / "kaggle.json")["runs"]
    with zipfile.ZipFile(OUT / "E11.zip", "w", zipfile.ZIP_DEFLATED) as z:
        def put(name, content, digest=None):
            name = Path(name).as_posix()
            sha = hashlib.sha256(content).hexdigest()
            if name in files or (digest and sha != digest) or (not digest and SECRET.search(content)):
                raise ValueError(name)
            files[name] = sha
            z.writestr(name, content)

        for directory, prefixes in GROUPS.items():
            label = directory.split("_", 1)[1]
            row = models[label]
            put(directory + "/" + label + ".pt", (APP / row["file"]).read_bytes(), row["sha256"])
            for prefix in prefixes:
                path, = (ROOT / "notebooks").rglob(prefix + "*.ipynb")
                nb = load(path)
                if nb["metadata"].get("dentalselfie", {}).get("local_only"):
                    raise ValueError(path)
                nb["metadata"] = {}
                for cell in nb["cells"]:
                    cell.pop("attachments", None)
                    cell["metadata"] = {}
                    if cell["cell_type"] == "code":
                        cell.update(outputs=[], execution_count=None)
                put(directory + "/" + path.name, json.dumps(nb, ensure_ascii=False).encode())
                refs = [r for r in runs if r["notebook"] == path.relative_to(ROOT).as_posix()]
                if refs:
                    put(directory + "/" + path.stem + ".inputs.json", json.dumps(refs, indent=2).encode())
        for path, digest in load(DOC / "transfer.json").items():
            put("transfer/" + path, (ROOT / path).read_bytes(), digest)
        for name in ["PUBLIC_DATASETS.md", "MODELS.md", "DATASETS.md", "KAGGLE.md", "kaggle.json", "originals.json", "transfer.json", "inputs.json"]:
            put("index/" + name, (DOC / name).read_bytes())
        for name in ["manifest.json", "exports.json"]:
            put("index/" + name, (APP / "models" / name).read_bytes())
        put("README.md", b"# DentalSelfie E11\n\nStart with index/MODELS.md. Each folder has output-free notebooks and the selected app source checkpoint. Use transfer/ for upstream weights. Local steps need the GitHub checkout. The original datasets are separate. Relative documentation links resolve in the GitHub tree. Do not attach this whole archive as training input. Select only the specified files.\n\nhttps://github.com/Cheesenoice/oral-disease/tree/main/docs/handoff\n")
        z.writestr("SHA256.json", json.dumps(files, indent=2))
    metadata = {"id": "trihuynhviprovcl/dentalselfie-e11-research-handoff", "isPrivate": True,
                "title": "DentalSelfie E11 Research Handoff", "licenses": [{"name": "other"}]}
    (OUT / "dataset-metadata.json").write_text(json.dumps(metadata, indent=2))
    print(f"{len(files)} allowlisted entries in {OUT}")


if __name__ == "__main__":
    main()
