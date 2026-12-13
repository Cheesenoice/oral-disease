"""Verify the paper's reported comparison against archived Kaggle artifacts."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KAGGLE = ROOT / ".venv/work/kaggle"
NWD = KAGGLE / "nwd_artifact_verify_v2/spacing_nwd"
CROP = ROOT / "data/runs/spacing_context_crop_ablation_20261123"
KEYS = ("metrics/precision(B)", "metrics/recall(B)", "metrics/mAP50(B)", "metrics/mAP50-95(B)")
HASHES = (
    "12a3272cc4476b197dc50f1aefcfde6bbd41e49841a5d51af10822358dcad725",
    "f6e7cc7e3f3671553da776e50893e6e3302929fea8593f623148d85e77437758",
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def comparison_rows():
    source_paths = (NWD / "comparison.json", CROP / "comparison.json")
    for path, expected in zip(source_paths, HASHES):
        assert sha(path) == expected, path
    first, second = [json.loads(p.read_bytes()) for p in source_paths]
    assert sha(KAGGLE / "spacing_manifest_only/manifest.csv") == first["spacing_manifest_sha256"] == second["spacing_manifest_sha256"]
    for where, result in ((NWD, first), (CROP, second)):
        for key, arm in result["arms"].items():
            assert sha(where / f"{key}_best.pt") == arm["checkpoint_sha256"], key
    assert first["common_initialization_sha256"] != second["common_initialization_sha256"]
    assert first["arms"]["ciou_nwd"]["checkpoint_sha256"] != second["arms"]["project_control"]["checkpoint_sha256"]
    assert first["NWD_C_input_pixels"] == second["NWD_C_input_pixels"]
    assert first["train_box_count"] == second["project_train_boxes"] == 8223
    assert (second["project_train_images"], second["external_context_crops"], second["external_context_crop_boxes"]) == (15030, 536, 662)
    assert (second["external_source_candidate_images"], second["partial_target_crop_exclusions"], second["duplicate_crops_removed"]) == (572, 13, 23)
    a, b = first["arms"]["ciou_control"], first["arms"]["ciou_nwd"]
    c, d = second["arms"]["project_control"], second["arms"]["context_crop"]
    assert [x["epochs"] for x in (a, b, c, d)] == [36, 59, 59, 51]
    for label, size in (("primary", 477), ("sensitivity", 473)):
        cohort = f"{label}_{size}"
        assert b[cohort] == c[cohort]
        for name, arm in (("CIoU", a), ("Hybrid", b), ("+ Crops", d)):
            yield str(size), name, *(round(100 * arm[cohort][k], 2) for k in KEYS)


if __name__ == "__main__":
    for row in comparison_rows():
        print(row)
