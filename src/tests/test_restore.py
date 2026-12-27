"""Regression test for a clone with tracked manifests but no prepared images."""
import json
from PIL import Image
import pytest
from dentalselfie.acquire import digest


def test_locked_clone_rebuilds_without_assigning_new_splits(tmp_path, monkeypatch):
    pd = pytest.importorskip("pandas")
    from dentalselfie.research import prepare_task
    from dentalselfie import data

    mapping = tmp_path / "src/configs/label_mappings.json"
    mapping.parent.mkdir(parents=True)
    mapping.write_text(json.dumps({"gum": {"approved": True, "names": ["region"]}}))
    audit = tmp_path / "audit.jsonl"
    audit.write_text("fixture")
    rows = []
    for i in range(6):
        image = tmp_path / f"image{i}.png"
        label = tmp_path / f"label{i}.txt"
        Image.new("RGB", (24, 32), (i * 30, 0, 0)).save(image)
        label.write_text("fixture")
        rows.append(dict(sample_id=f"sample{i}", task="gum", image_path=image.name,
                         label_path=label.name, sha256=digest(image), width=24, height=32,
                         target_boxes=[[0, .5, .5, .2, .2]], source_boxes=[{"source_class": "1"}],
                         group_id=str(i), group_basis="fixture", view="front",
                         source_split="train", source_collection="fixture"))
    selected = pd.DataFrame(rows)
    original = prepare_task(tmp_path, "gum", selected, audit)
    manifests = tmp_path / "data/manifests"
    before = {p.name: digest(p) for p in manifests.iterdir()}
    (tmp_path / "data/processed/gum").rename(tmp_path / "original")
    monkeypatch.setattr(data, "assign_splits", lambda *a, **k: pytest.fail("split redrawn"))
    restored = prepare_task(tmp_path, "gum", selected, audit)
    assert restored.split.tolist() == original.split.tolist()
    for row in restored.itertuples():
        assert digest(tmp_path / row.image) == row.sha256
        assert digest(tmp_path / row.label) == row.label_sha256
    assert before == {p.name: digest(p) for p in manifests.iterdir()}
    (manifests / "gum.splits.csv").write_text("changed")
    with pytest.raises(ValueError, match="Locked dataset differs"):
        prepare_task(tmp_path, "gum", selected, audit)
