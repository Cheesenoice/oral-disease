"""Create the leakage-cleaned one-class spacing training notebook."""

from copy import deepcopy
import json
from pathlib import Path

import nbformat


ROOT = Path.cwd()
SOURCE_NOTEBOOK = ROOT / "notebooks/alignment/16_37_spacing_visible_specialist.ipynb"
OUTPUT_NOTEBOOK = ROOT / "notebooks/alignment/16_40_spacing_clean_train_yolo26s.ipynb"
STAGE = ROOT / ".venv/work/kaggle/spacing_clean_train"

TRAIN_OVERLAP_IDS = [
    "d7f3e2f640c5c219cf0486d4",
    "cdd4842bb15ff4a10286b1d2",
    "2d317bf73290741503a7b773",
    "84558726296547622c33c6cf",
]

nb = deepcopy(nbformat.read(SOURCE_NOTEBOOK, as_version=4))
nb.cells[0].source = """# 16.40 - Gap or spacing specialist with known-overlap train images removed

Train the same one-class YOLO26s specialist after removing four train images that were visually confirmed to duplicate frames in the fixed 477-image validation. Keep all 477 validation images and all remaining training examples. This data correction removes known cross-split overlap; it does not guarantee patient independence or remove every possible near duplicate. The validation remains repeatedly used development data, not an independent test. Source label `gap_or_spacing` is broad and is not a clinically verified midline diastema label."""

nb.cells[5].source = """EXPECTED_MANIFEST='38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b'
TRAIN_OVERLAP_IDS={
 'd7f3e2f640c5c219cf0486d4','cdd4842bb15ff4a10286b1d2',
 '2d317bf73290741503a7b773','84558726296547622c33c6cf'
}
VALID_OVERLAP_IDS={
 'ebb582d897abd9e1f55f4618','1a279792c0f591cf6dabe546',
 'f8c55f96a0c5d7e0fe735d32','5b52ca77ecd22069f79c356d'
}
paths=[p for p in Path('/kaggle/input').rglob('manifest.csv') if hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED_MANIFEST]
assert len(paths)==1,paths
source=paths[0].parent;frame=pd.read_csv(paths[0],dtype={'sample_id':str,'group_id_sha256_20':str})
assert len(frame)==15511 and frame.sample_id.is_unique
assert frame.groupby('split').size().to_dict()=={'train':15034,'valid':477}
train_groups=set(frame.loc[frame.split=='train','group_id_sha256_20']);valid_groups=set(frame.loc[frame.split=='valid','group_id_sha256_20'])
assert not train_groups.intersection(valid_groups) and not (source/'test').exists()
assert VALID_OVERLAP_IDS.issubset(set(frame.loc[frame.split=='valid','sample_id']))
excluded=frame[(frame.split=='train') & frame.sample_id.isin(TRAIN_OVERLAP_IDS)]
assert len(excluded)==4 and int(excluded.gap_or_spacing_boxes.sum())==2
frame=frame[~((frame.split=='train') & frame.sample_id.isin(TRAIN_OVERLAP_IDS))].copy()
assert frame.groupby('split').size().to_dict()=={'train':15030,'valid':477}
display(frame.groupby('split')[['gap_or_spacing_boxes','malposition_boxes']].sum())
print({'manifest_sha256':EXPECTED_MANIFEST,'excluded_train_ids':sorted(TRAIN_OVERLAP_IDS),
       'excluded_target_boxes':int(excluded.gap_or_spacing_boxes.sum()),
       'train_images_after_exclusion':15030,'validation_images_unchanged':477,
       'source_test_opened':False,'patient_independence_verified':False})"""

nb.cells[7].source = nb.cells[7].source.replace(
    "assert counts['train']['boxes']==8225 and counts['valid']['boxes']==215",
    "assert counts['train']['images']==15030 and counts['train']['boxes']==8223\n"
    "assert counts['train']['positive_images']==4782 and counts['valid']['boxes']==215",
)
nb.cells[11].source = nb.cells[11].source.replace(
    "spacing_specialist_26s", "spacing_clean_train_26s"
)
nb.cells[13].source = nb.cells[13].source.replace("spacing_specialist_26s", "spacing_clean_train_26s").replace(
    "'source_test_used':False,",
    "'source_test_used':False,'train_overlap_exclusions':sorted(TRAIN_OVERLAP_IDS),"
    "'known_overlap_pairs_removed_from_train':4,'validation_images':477,",
)
nb.cells[15].source = nb.cells[15].source.replace(
    "'same_evaluator_and_device':True,",
    "'same_evaluator_and_device':True,'train_overlap_exclusions':sorted(TRAIN_OVERLAP_IDS),",
)

nbformat.validate(nb)
for cell in nb.cells:
    if cell.cell_type == "code" and not cell.source.startswith("%"):
        compile(cell.source, OUTPUT_NOTEBOOK.name, "exec")

nbformat.write(nb, OUTPUT_NOTEBOOK)
STAGE.mkdir(parents=True, exist_ok=True)
nbformat.write(nb, STAGE / OUTPUT_NOTEBOOK.name)
metadata = {
    "id": "trihuynhviprovcl/ds-spacing-clean-train-yolo26s",
    "title": "DS Spacing Clean Train YOLO26s",
    "code_file": OUTPUT_NOTEBOOK.name,
    "language": "python",
    "kernel_type": "notebook",
    "is_private": True,
    "enable_gpu": True,
    "enable_internet": True,
    "machine_shape": "NvidiaTeslaT4",
    "dataset_sources": [
        "trihuynhviprovcl/dentalselfie-visible-alignment-v2/1",
        "trihuynhviprovcl/ds-visible-alignment-yolo11s-weights/2",
    ],
    "competition_sources": [],
    "kernel_sources": [],
}
(STAGE / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
print(OUTPUT_NOTEBOOK)
print("Python cells compiled; fixed four known overlap IDs excluded from train only.")
