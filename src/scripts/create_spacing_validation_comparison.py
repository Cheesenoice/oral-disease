"""Create a pinned full-validation vs camera-ready subgroup evaluation notebook."""
from __future__ import annotations

import base64
import hashlib
import json
import zlib
from pathlib import Path

import nbformat
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DECISIONS = ROOT / "docs/reports/alignment/SPACING_CAMERA_READY_REVIEW_DECISIONS_2026-11-23.csv"
OUT = ROOT / "notebooks/alignment/16_66_spacing_full_vs_camera_ready_evaluation.ipynb"
STAGE = ROOT / ".venv/work/kaggle/spacing_validation_comparison"

raw = DECISIONS.read_bytes()
decision_sha = hashlib.sha256(raw).hexdigest()
rows = pd.read_csv(DECISIONS, dtype={"sample_id": str})
assert len(rows) == 477 and rows.sample_id.is_unique
selected = rows[rows.camera_ready_review.eq("pass")]
assert len(selected) == 167
assert int((selected.gap_or_spacing_boxes.astype(int) > 0).sum()) == 56
assert int(selected.gap_or_spacing_boxes.astype(int).sum()) == 80
encoded = base64.b64encode(zlib.compress(raw, level=9)).decode("ascii")

cells = [
    nbformat.v4.new_markdown_cell("""# 16.66 - Full Validation vs Camera-Ready Subgroup\n\n## Purpose\n\nEvaluate the same two hash-pinned spacing checkpoints on (1) the complete, locked 477-image validation and (2) the frozen 167-image image-quality subgroup. The full 477 remains the primary result. The subgroup is a post-hoc exploratory intended-capture view carved from the same reused validation; it is not an independent test and must never replace or be pooled with the primary cohort.\n\nThis notebook performs evaluation only. It does not train, change annotations, select cases using labels/model outputs, or access the source test split. Both cohorts use the same Ultralytics version, image size, confidence defaults, IoU evaluator and checkpoint files."""),
    nbformat.v4.new_markdown_cell("## 1. Pin runtime, inputs, and cohort provenance"),
    nbformat.v4.new_code_cell("""%pip -q install ultralytics==8.4.183\n\nfrom pathlib import Path\nimport base64, hashlib, json, shutil, zlib\nimport pandas as pd\nimport yaml\nimport torch\nfrom IPython.display import display\nfrom ultralytics import YOLO\n\nINPUT=Path('/kaggle/input'); OUT=Path('/kaggle/working/spacing_validation_comparison'); OUT.mkdir(parents=True,exist_ok=True)\nEXPECTED_MANIFEST='38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b'\nEXPECTED_DECISIONS='""" + decision_sha + """'\nEXPECTED_CKPTS={'ciou_control':'9f2e23680d6c66995b6b754673dcac5adb9d6e44d12e05bf6cd67eed5c9328e9',\n                'ciou_nwd':'1acdcde12363e3e36a3f9cdb601923e1c0b01c59d04fa47db24095162f419197'}\nassert torch.cuda.is_available() and torch.cuda.device_count() >= 2, torch.cuda.device_count()\nprint({'gpus':[torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())],\n       'ultralytics':__import__('ultralytics').__version__})\ndef sha256(path):\n    h=hashlib.sha256()\n    with open(path,'rb') as f:\n        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)\n    return h.hexdigest()\nmanifest_matches=[p for p in INPUT.rglob('manifest.csv') if sha256(p)==EXPECTED_MANIFEST]\nassert len(manifest_matches)==1,manifest_matches\nSOURCE=manifest_matches[0].parent\nmanifest=pd.read_csv(manifest_matches[0],dtype={'sample_id':str})\nassert len(manifest)==15511 and manifest.sample_id.is_unique\nvalid=manifest[manifest.split.eq('valid')].copy()\nassert len(valid)==477 and not (SOURCE/'test').exists()\nprint({'manifest_sha256':EXPECTED_MANIFEST,'primary_images':len(valid),'source_test_opened':False})"""),
    nbformat.v4.new_markdown_cell("## 2. Verify and decode the frozen image-only review decisions\n\nThe compressed decision file is embedded so its SHA-256 can be verified inside the run. The reviewer selected images by visibility, focus and framing only; model outputs and labels were not displayed during image review. Labels are consulted below only to construct and count the already-frozen evaluation cohort."),
    nbformat.v4.new_code_cell("""decision_bytes=zlib.decompress(base64.b64decode('""" + encoded + """'))\nassert hashlib.sha256(decision_bytes).hexdigest()==EXPECTED_DECISIONS\nfrom io import BytesIO\ndecisions=pd.read_csv(BytesIO(decision_bytes),dtype={'sample_id':str})\nassert len(decisions)==477 and decisions.sample_id.is_unique\nassert set(decisions.sample_id)==set(valid.sample_id)\nassert set(decisions.camera_ready_review)=={'pass','not_pass'}\nselected=decisions[decisions.camera_ready_review.eq('pass')].copy()\nassert len(selected)==167\nselected_ids=set(selected.sample_id)\nprint({'decision_file_sha256':EXPECTED_DECISIONS,'camera_ready_images':len(selected),\n       'camera_ready_positive_images':int((selected.gap_or_spacing_boxes.astype(int)>0).sum()),\n       'camera_ready_negative_images':int((selected.gap_or_spacing_boxes.astype(int)==0).sum()),\n       'camera_ready_boxes':int(selected.gap_or_spacing_boxes.astype(int).sum()),\n       'selection_rule':'frozen image-only capture rubric; no performance-based selection'})\ndisplay(selected[['blind_id','sample_id','camera_ready_review','review_scope']].head())"""),
    nbformat.v4.new_markdown_cell("## 3. Build exact evaluation views without changing labels\n\nFilter only the target `gap_or_spacing` class (source class 0), preserving every image, including true empty-label images. Do not clip, resize, relabel or discard hard examples. The camera-ready subset is nested inside the 477-image primary set and will be reported separately."),
    nbformat.v4.new_code_cell("""DATA=OUT/'data'; counts={}\nfor cohort,rows in [('full_477',valid),('camera_ready_167',valid[valid.sample_id.isin(selected_ids)])]:\n    image_dir=DATA/cohort/'images'; label_dir=DATA/cohort/'labels'\n    image_dir.mkdir(parents=True,exist_ok=True); label_dir.mkdir(parents=True,exist_ok=True)\n    positives=boxes=0\n    for row in rows.itertuples(index=False):\n        src_image=SOURCE/row.image; src_label=SOURCE/row.label\n        assert src_image.is_file() and src_label.is_file()\n        assert sha256(src_image)==row.image_sha256 and sha256(src_label)==row.label_sha256\n        lines=[]\n        for line in src_label.read_text(encoding='utf-8').splitlines():\n            fields=line.split(); assert len(fields)==5 and fields[0] in ('0','1')\n            if fields[0]=='0': lines.append(line)\n        assert len(lines)==int(row.gap_or_spacing_boxes)\n        target_image=image_dir/src_image.name\n        if not target_image.exists(): target_image.symlink_to(src_image)\n        (label_dir/(src_image.stem+'.txt')).write_text(('\\n'.join(lines)+'\\n') if lines else '',encoding='utf-8')\n        boxes+=len(lines); positives+=bool(lines)\n    counts[cohort]={'images':len(rows),'positive_images':int(positives),'negative_images':int(len(rows)-positives),'boxes':int(boxes)}\n    yaml_path=DATA/f'{cohort}.yaml'\n    yaml_path.write_text(yaml.safe_dump({'path':str(DATA/cohort),'train':'images','val':'images','names':{0:'gap_or_spacing'}},sort_keys=False),encoding='utf-8')\n    counts[cohort]['yaml']=str(yaml_path)\nassert counts['full_477']['images']==477 and counts['full_477']['boxes']==215\nassert counts['camera_ready_167']['images']==167 and counts['camera_ready_167']['positive_images']==56 and counts['camera_ready_167']['boxes']==80\ndisplay(pd.DataFrame(counts).T)"""),
    nbformat.v4.new_markdown_cell("## 4. Locate and hash-check the two completed checkpoints"),
    nbformat.v4.new_code_cell("""checkpoint_paths={}\nfor arm,expected in EXPECTED_CKPTS.items():\n    matches=[p for root in (INPUT,OUT) for p in root.rglob('*.pt') if sha256(p)==expected]\n    assert len(matches)==1,(arm,matches)\n    checkpoint_paths[arm]=matches[0]\n    print({'arm':arm,'checkpoint':str(matches[0]),'sha256':sha256(matches[0])})"""),
    nbformat.v4.new_markdown_cell("## 5. Evaluate both checkpoints on both cohorts with one pinned protocol\n\nOne model is assigned to each T4. Each model is evaluated on the full validation first, then on the nested camera-ready view. Keep all four rows; never report the subgroup as the headline. Ultralytics' standard validation confidence floor and COCO mAP calculation are retained."),
    nbformat.v4.new_code_cell("""results={}\nfor gpu,arm in enumerate(['ciou_control','ciou_nwd']):\n    model=YOLO(str(checkpoint_paths[arm]))\n    results[arm]={}\n    for cohort in ['full_477','camera_ready_167']:\n        metrics=model.val(data=str(DATA/f'{cohort}.yaml'),imgsz=640,batch=16,device=gpu,workers=2,plots=False)\n        results[arm][cohort]=metrics.results_dict\n        print({'arm':arm,'cohort':cohort,**metrics.results_dict})\nsummary={'experiment':'matched_checkpoint_full_vs_camera_ready_evaluation',\n 'manifest_sha256':EXPECTED_MANIFEST,'decision_file_sha256':EXPECTED_DECISIONS,\n 'camera_ready_count':167,'camera_ready_positive_images':56,'camera_ready_boxes':80,\n 'validation_reused':True,'camera_ready_is_nested_posthoc_subgroup':True,\n 'patient_independence_verified':False,'source_test_opened':False,\n 'protocol':{'ultralytics':'8.4.183','imgsz':640,'batch':16,'conf':'Ultralytics default 0.001','iou':'Ultralytics default 0.7'},\n 'checkpoint_sha256':EXPECTED_CKPTS,'metrics':results}\n(OUT/'evaluation_summary.json').write_text(json.dumps(summary,indent=2,default=str),encoding='utf-8')\nrows=[]\nfor arm,cohorts in results.items():\n    for cohort,m in cohorts.items():\n        rows.append({'arm':arm,'cohort':cohort,'precision':m.get('metrics/precision(B)'),\n          'recall':m.get('metrics/recall(B)'),'mAP50':m.get('metrics/mAP50(B)'),\n          'mAP50-95':m.get('metrics/mAP50-95(B)')})\nreport=pd.DataFrame(rows); display(report)\nreport.to_csv(OUT/'metrics_table.csv',index=False)\nprint(json.dumps(summary,indent=2,default=str))"""),
    nbformat.v4.new_markdown_cell("## Interpretation guardrail\n\nThe full 477-image result is the only primary validation score. The 167-image camera-ready result answers a narrower, intended-capture question and is post-hoc exploratory because it was selected from a repeatedly reused validation set. Its likely easier image-quality distribution can raise metrics; that is a subgroup description, not model improvement. Do not tune thresholds, choose a checkpoint, or claim generalization from this subgroup. For a fresh headline estimate, collect and annotate a new, disjoint set under the capture rubric and freeze it before evaluating."),
]

nb = nbformat.v4.new_notebook(cells=cells, metadata={
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.11"},
})
nbformat.validate(nb)
OUT.parent.mkdir(parents=True, exist_ok=True)
nbformat.write(nb, OUT)

STAGE.mkdir(parents=True, exist_ok=True)
shutil = __import__('shutil')
shutil.copy2(OUT, STAGE/OUT.name)
metadata = {
    "id": "hngphc73/ds-spacing-full-camera-ready-eval-20261123",
    "title": "DS Spacing Full Camera Ready Eval 20261123",
    "code_file": OUT.name,
    "language": "python",
    "kernel_type": "notebook",
    "is_private": False,
    "enable_gpu": True,
    "enable_internet": True,
    "machine_shape": "NvidiaTeslaT4",
    "dataset_sources": ["trihuynhviprovcl/dentalselfie-visible-alignment-v2/1"],
    "competition_sources": [],
    "kernel_sources": ["hngphc73/ds-spacing-validation-atlas-20261123/1"],
}
(STAGE/"kernel-metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
print(json.dumps({"notebook":str(OUT),"staging":str(STAGE),"decision_sha256":decision_sha,
                  "selected_images":len(selected),"positive_images":56,"boxes":80,
                  "notebook_bytes":OUT.stat().st_size},indent=2))

