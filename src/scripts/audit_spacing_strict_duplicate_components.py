"""Audit conservative duplicate components for the external spacing train set.

Only exact SHA, source-stem and strict pHash-flip edges are unioned. SIFT-only
edges remain review candidates and do not define a component in this audit.
No image bytes from external validation/test are read.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "docs/reports/alignment/teeth_gap_v1/manifest.csv"
EDGES = ROOT / "docs/reports/alignment/teeth_gap_v1/group_edges.csv"
OUT = ROOT / "docs/reports/alignment/teeth_gap_v1"
EXPECTED_MANIFEST_SHA = "9c413bc2f2e811c22fb3e31f46f7ce584840fca75c5d6b99372ce17f1cb94036"
STRICT_REASONS = {"sha256", "source_name", "phash_flip_candidate"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    assert sha256(MANIFEST) == EXPECTED_MANIFEST_SHA
    manifest = pd.read_csv(MANIFEST)
    edges = pd.read_csv(EDGES)
    train = manifest.loc[manifest.split.eq("train")].copy()
    assert len(train) == 119 and train.group.nunique() == 57
    assert not manifest.source_split.eq("test").any()

    # The edge indices refer to the manifest's stable row order. Build strict
    # components only among train rows and explicitly reject train/valid edges.
    parent = list(range(len(manifest)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a: int, b: int) -> None:
        parent[find(a)] = find(b)

    train_ids = set(train.index)
    for edge in edges.itertuples(index=False):
        reasons = set(str(edge.reasons).split("|"))
        if reasons & STRICT_REASONS:
            a, b = int(edge.left), int(edge.right)
            assert (a in train_ids) == (b in train_ids), (a, b, reasons)
            if a in train_ids:
                union(a, b)

    components: dict[int, list[int]] = defaultdict(list)
    for idx in sorted(train_ids):
        components[find(idx)].append(idx)
    stable_ids = {
        root: hashlib.sha256("|".join(sorted(manifest.loc[idx, "image_sha256"] for idx in idxs)).encode()).hexdigest()[:12]
        for root, idxs in components.items()
    }
    rows = []
    for root, idxs in components.items():
        comp_id = stable_ids[root]
        for idx in idxs:
            row = manifest.loc[idx]
            rows.append({
                "strict_component_id": comp_id,
                "component_size": len(idxs),
                "manifest_row": idx,
                "output_image": row.output_image,
                "source_stem": row.source_stem,
                "original_visual_group": row.group,
                "boxes": int(row.boxes),
                "image_sha256": row.image_sha256,
                "label_sha256": row.label_sha256,
                "split": row.split,
            })
    detail = pd.DataFrame(rows).sort_values(["component_size", "strict_component_id", "output_image"], ascending=[False, True, True])
    detail.to_csv(OUT / "strict_duplicate_components_train.csv", index=False)

    sizes = Counter(len(ids) for ids in components.values())
    sift_only = edges[edges.reasons.map(lambda value: bool(set(str(value).split("|")) == {"sift_candidate"}))]
    summary = {
        "manifest_sha256": EXPECTED_MANIFEST_SHA,
        "scope": "source train only; source validation/test images unopened",
        "union_reasons": sorted(STRICT_REASONS),
        "sift_only_edges_not_unioned": len(sift_only),
        "images": len(train),
        "strict_components": len(components),
        "component_size_histogram": {str(k): int(v) for k, v in sorted(sizes.items())},
        "largest_component_size": max(sizes),
        "candidate_images_if_one_per_component": len(components),
        "candidate_box_total_before_rep_selection": int(train.boxes.sum()),
        "note": "Components indicate possible duplicate/variant imagery, not patient identity. One-per-component is only a future ablation candidate; no training data changed.",
        "detail_csv": "strict_duplicate_components_train.csv",
    }
    (OUT / "strict_duplicate_components_train_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
