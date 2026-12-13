"""Create a CPU-only artifact collector and blind camera-quality review atlas."""
from pathlib import Path
import json
import nbformat

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "notebooks/alignment/16_65_spacing_validation_atlas_and_artifact_collection.ipynb"
STAGE = ROOT / ".venv/work/kaggle/spacing_validation_atlas"

cells = [
    nbformat.v4.new_markdown_cell("""# 16.65 - Spacing Validation Review Atlas and Artifact Collection

## Purpose

This CPU-only notebook has two jobs: (1) collect only the NWD experiment's pinned summary and best checkpoints from its completed Kaggle run, and (2) make a blind, image-only atlas of the complete locked 477-image validation for the predeclared camera-ready review.

The review is secondary and exploratory because the parent validation has already been reused. It must not replace the full-set result or be pooled with its parent. The atlas contains no boxes, labels, predictions, scores or model names. Review every image using the separate frozen rubric and record pass/fail/uncertain; do not select by performance."""),
    nbformat.v4.new_markdown_cell("## 1. Locate the exact dataset and completed run outputs"),
    nbformat.v4.new_code_cell("""from pathlib import Path
import hashlib, json, shutil, zipfile
import pandas as pd
from PIL import Image, ImageOps, ImageDraw

INPUT=Path('/kaggle/input'); OUT=Path('/kaggle/working/spacing_review'); OUT.mkdir(parents=True,exist_ok=True)
EXPECTED_MANIFEST='38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b'
EXPECTED_CKPTS={'ciou_control':'9f2e23680d6c66995b6b754673dcac5adb9d6e44d12e05bf6cd67eed5c9328e9',
                'ciou_nwd':'1acdcde12363e3e36a3f9cdb601923e1c0b01c59d04fa47db24095162f419197'}
def sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
manifest_matches=[p for p in INPUT.rglob('manifest.csv') if sha256(p)==EXPECTED_MANIFEST]
summary_matches=[p for p in INPUT.rglob('comparison.json') if p.is_file()]
assert len(manifest_matches)==1,manifest_matches
assert summary_matches, 'The completed training kernel output is not attached.'
summary_path=next((p for p in summary_matches if json.loads(p.read_text()).get('experiment')=='matched_common_anatomy_init_ciou_vs_ciou_nwd'),None)
assert summary_path is not None,summary_matches
summary=json.loads(summary_path.read_text()); assert summary['spacing_manifest_sha256']==EXPECTED_MANIFEST
print({'manifest':str(manifest_matches[0]),'summary':str(summary_path),
       'checkpoint_sha256':{k:v['checkpoint_sha256'] for k,v in summary['arms'].items()},
       'source_test_opened':False})"""),
    nbformat.v4.new_markdown_cell("## 2. Verify and collect only the two selected checkpoints and receipt"),
    nbformat.v4.new_code_cell("""assert set(summary['arms'])==set(EXPECTED_CKPTS)
package=OUT/'model_receipt'; package.mkdir(exist_ok=True)
shutil.copy2(summary_path,package/'comparison.json')
for arm,expected in EXPECTED_CKPTS.items():
    assert summary['arms'][arm]['checkpoint_sha256']==expected
    matches=[p for p in INPUT.rglob('*.pt') if sha256(p)==expected]
    assert matches,(arm,expected)
    preferred=[p for p in matches if p.name==f'{arm}_best.pt']
    chosen=sorted(preferred or matches,key=str)[0]
    shutil.copy2(chosen,package/f'{arm}_best.pt')
    print({'arm':arm,'checkpoint':str(chosen),'matching_copies':len(matches),'sha256':sha256(chosen)})
for arm,source_name in [('ciou_control','ciou_control_results.csv'),('ciou_nwd','ciou_nwd_results.csv')]:
    candidates=list(INPUT.rglob(source_name))
    if candidates:shutil.copy2(candidates[0],package/source_name)
(package/'collection_receipt.json').write_text(json.dumps({'manifest_sha256':EXPECTED_MANIFEST,
    'checkpoint_sha256':{k:sha256(package/f'{k}_best.pt') for k in EXPECTED_CKPTS},
    'training_summary':str(summary_path),'validation_reused':True,'source_test_opened':False},indent=2))
with zipfile.ZipFile(OUT/'spacing_nwd_receipt_and_checkpoints.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(package.iterdir()):z.write(p,p.name)
print({'artifact_bundle':str(OUT/'spacing_nwd_receipt_and_checkpoints.zip'),
       'bytes':(OUT/'spacing_nwd_receipt_and_checkpoints.zip').stat().st_size})"""),
    nbformat.v4.new_markdown_cell("## 3. Freeze the blind atlas population"),
    nbformat.v4.new_code_cell("""DATA_ROOT=manifest_matches[0].parent
manifest=pd.read_csv(manifest_matches[0])
valid=manifest[manifest.split.eq('valid')].sort_values('sample_id').reset_index(drop=True)
assert len(valid)==477 and valid.sample_id.is_unique
assert not (DATA_ROOT/'test').exists()
rows=[]
for i,row in enumerate(valid.itertuples(index=False),1):
    img=DATA_ROOT/row.image
    assert img.is_file()
    with Image.open(img) as im: im.verify()
    rows.append({'blind_id':f'case_{i:03d}','sample_id':row.sample_id,'file_name':Path(row.image).name,
                 'source_path':str(img),'page':(i-1)//24+1,'slot':(i-1)%24+1})
assert len(rows)==477
print({'atlas_images':len(rows),'pages':(len(rows)+23)//24,'selection':'all rows in frozen validation; no image is removed',
       'labels_and_predictions_loaded':False,'source_test_opened':False})"""),
    nbformat.v4.new_markdown_cell("## 4. Render image-only pages with opaque IDs"),
    nbformat.v4.new_code_cell("""atlas=OUT/'camera_ready_atlas'; atlas.mkdir(exist_ok=True)
PAGE_SIZE=(1600,1200); COLS,ROWS=4,6; TILE_W,TILE_H=400,200
for page in range(1,(len(rows)+23)//24+1):
    selected=[r for r in rows if r['page']==page]
    sheet=Image.new('RGB',PAGE_SIZE,'#111827'); draw=ImageDraw.Draw(sheet)
    for idx,r in enumerate(selected):
        x=(idx%COLS)*TILE_W; y=(idx//COLS)*TILE_H
        with Image.open(r['source_path']) as source:
            thumb=ImageOps.contain(source.convert('RGB'),(TILE_W-12,TILE_H-32))
        px=x+(TILE_W-thumb.width)//2; py=y+24+(TILE_H-32-thumb.height)//2
        sheet.paste(thumb,(px,py)); draw.text((x+8,y+5),r['blind_id'],fill='white')
    sheet.save(atlas/f'page_{page:02d}.jpg',quality=90,optimize=True)
pd.DataFrame([{k:v for k,v in r.items() if k!='source_path'} for r in rows]).to_csv(atlas/'blind_id_map.csv',index=False)
with zipfile.ZipFile(OUT/'spacing_camera_ready_blind_atlas.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(atlas.iterdir()):z.write(p,p.name)
print({'atlas_zip':str(OUT/'spacing_camera_ready_blind_atlas.zip'),
       'pages':len(list(atlas.glob('page_*.jpg'))),'rows':len(rows),
       'embedded_annotations':False,'embedded_predictions':False})"""),
    nbformat.v4.new_markdown_cell("""## Blind review rubric

For each image, inspect only the atlas and complete all fields below without opening annotation overlays or prediction files:

1. At least four anterior teeth are visible (`yes / no / unclear`).
2. Central incisor region is in frame and not covered (`yes / no / unclear`).
3. Focus is sufficient to distinguish adjacent tooth edges (`yes / no / unclear`).
4. Exposure permits seeing the inter-tooth boundary (`yes / no / unclear`).
5. Teeth are large enough in frame for the intended phone-camera demo (`yes / no / unclear`).

Pass only if every mandatory visibility/focus item is `yes`; otherwise mark fail or uncertain. Do not use target presence, label content, model output, or score to decide. Since this is a post-hoc subgroup of a repeatedly used validation set, report it as exploratory only. The locked full-477 result remains the primary score."""),
]
nb=nbformat.v4.new_notebook(cells=cells)
nb.metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.11'}}
nbformat.validate(nb)
for i,c in enumerate(cells):
    if c.cell_type=='code':compile(c.source,f'cell_{i}','exec')
OUT.parent.mkdir(parents=True,exist_ok=True); STAGE.mkdir(parents=True,exist_ok=True)
nbformat.write(nb,OUT); nbformat.write(nb,STAGE/OUT.name)
metadata={'id':'hngphc73/ds-spacing-validation-atlas-20261123','title':'DS Spacing Validation Atlas 20261123',
 'code_file':OUT.name,'language':'python','kernel_type':'notebook','is_private':False,
 'enable_gpu':False,'enable_internet':False,'dataset_sources':['trihuynhviprovcl/dentalselfie-visible-alignment-v2/1'],
 'competition_sources':[],'kernel_sources':['hngphc73/ds-spacing-ciou-nwd-ablation/2']}
(STAGE/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
print(f'Created {OUT} with {len(cells)} cells and CPU-only Kaggle staging at {STAGE}')
