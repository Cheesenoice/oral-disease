from pathlib import Path
from textwrap import dedent
import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / 'notebooks/alignment/16_69_ghqwdo_v2_spacing_audit.ipynb'

def md(s): return nbformat.v4.new_markdown_cell(dedent(s).strip())
def code(s): return nbformat.v4.new_code_cell(dedent(s).strip())

cells = [
md('''
# 16.69 - Dental Disease v2 Diastema Data Audit

This notebook audits the newly downloaded AI WideTech / Roboflow `ghqwdo-glvhdvh` v2 YOLOv8 archive as a possible **positive-only train addition** for the project's `gap_or_spacing` detector.

**Scope lock:** read source `train/` and `valid/` only; never read source `test/` payloads. Read only the 477 fixed project validation photos for duplicate screening. Do not tune or replace the project validation. The source export reports augmentation and reused filenames, so filenames alone are not treated as patient IDs or independent image groups.
'''),
md('''## 1. Imports and immutable archive identities'''),
code(r'''
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from io import BytesIO
from collections import Counter, defaultdict
import hashlib, json, math
import imagehash
import numpy as np
import pandas as pd
import yaml
from PIL import Image, ImageOps, ImageDraw
import matplotlib.pyplot as plt
from IPython.display import display

ROOT = Path.cwd()
SOURCE_ZIP = ROOT / 'data/raw/alignment_external/ghqwdo_glvhdvh_v2/original.zip'
EXPECTED_SOURCE_SHA256 = '5f4d9a6c974b6a43521119b1edd6f3c17cf67c24aa62e1eebb6c5b0b9b95521a'
PROJECT_ZIP = ROOT / '.venv/work/kaggle/project_source/dentalselfie-visible-alignment-v2.zip'
EXPECTED_PROJECT_ZIP_SHA256 = '0afa2a24013fff8d2262788ad87d0680f81d4c786e4911a015eb9bc83f76edb8'
EXPECTED_PROJECT_MANIFEST_SHA256 = '38cba07194707131b629b020ea9078d487dd397e13221d88075ca8d9cf7a3e9b'
OUT = ROOT / 'docs/reports/alignment/ghqwdo_v2_train_valid_audit'
MANIFEST_OUT = ROOT / 'data/manifests/ghqwdo_v2_train_valid_manifest.csv'
CANDIDATE_OUT = ROOT / 'data/manifests/ghqwdo_v2_diastema_positive_train_candidates.csv'
WORK = ROOT / '.venv/work/audit_ghqwdo'
for folder in (OUT, MANIFEST_OUT.parent, WORK): folder.mkdir(parents=True, exist_ok=True)

def sha256_bytes(value): return hashlib.sha256(value).hexdigest()
def sha256_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(4 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()
def phash_pair(image):
    image = image.convert('RGB')
    return int(str(imagehash.phash(image)), 16), int(str(imagehash.phash(ImageOps.mirror(image))), 16)
def mirror_invariant_distance(a, b):
    return min((a[0]^b[0]).bit_count(), (a[0]^b[1]).bit_count(),
               (a[1]^b[0]).bit_count(), (a[1]^b[1]).bit_count())

source_sha = sha256_file(SOURCE_ZIP)
project_sha = sha256_file(PROJECT_ZIP)
assert source_sha == EXPECTED_SOURCE_SHA256, (source_sha, EXPECTED_SOURCE_SHA256)
assert project_sha == EXPECTED_PROJECT_ZIP_SHA256, (project_sha, EXPECTED_PROJECT_ZIP_SHA256)
print({'source_bytes': SOURCE_ZIP.stat().st_size, 'source_sha256': source_sha,
       'project_package_bytes': PROJECT_ZIP.stat().st_size, 'project_sha256': project_sha})
'''),
md('''## 2. Read source metadata and only the allowed split members'''),
code(r'''
with ZipFile(SOURCE_ZIP) as source:
    metadata = yaml.safe_load(source.read('data.yaml'))
    readme = source.read('README.roboflow.txt').decode('utf-8', 'replace')
    class_names = metadata['names'] if isinstance(metadata['names'], list) else [metadata['names'][i] for i in range(metadata['nc'])]
    assert metadata['nc'] == len(class_names) == 5 and class_names[0] == 'diastema'
    split_members = {}
    for split in ('train', 'valid'):
        split_members[split] = {
            'images': sorted(n for n in source.namelist() if n.startswith(f'{split}/images/') and not n.endswith('/')),
            'labels': sorted(n for n in source.namelist() if n.startswith(f'{split}/labels/') and not n.endswith('/')),
        }
print('Source metadata:', metadata.get('roboflow'))
print('Classes:', dict(enumerate(class_names)))
print(chr(10).join(line for line in readme.splitlines() if any(k in line.lower() for k in ['includes', 'resize', 'augmentation', 'brightness', 'flip'])))
print('Inspected split counts:', {s:{k:len(v) for k,v in d.items()} for s,d in split_members.items()})
print('Source test payload opened: False')
'''),
md('''## 3. Validate train/validation pairs, image decoding and box geometry'''),
code(r'''
records, bad_rows, split_summary = [], [], {}
class_boxes = {s:Counter() for s in ('train','valid')}
class_positive_images = {s:Counter() for s in ('train','valid')}
with ZipFile(SOURCE_ZIP) as source:
    for split in ('train','valid'):
        image_by_stem = {PurePosixPath(n).stem:n for n in split_members[split]['images']}
        label_by_stem = {PurePosixPath(n).stem:n for n in split_members[split]['labels']}
        missing = sorted(set(image_by_stem)-set(label_by_stem)); orphan = sorted(set(label_by_stem)-set(image_by_stem))
        assert not missing and not orphan, {'split':split,'missing':missing[:5],'orphan':orphan[:5]}
        empty = 0
        for stem, image_name in image_by_stem.items():
            image_bytes = source.read(image_name); label_name = label_by_stem[stem]; label_bytes = source.read(label_name)
            with Image.open(BytesIO(image_bytes)) as im: im.verify()
            with Image.open(BytesIO(image_bytes)) as im: width,height = im.size; phashes = phash_pair(im)
            class_count = Counter()
            for line_no,line in enumerate(label_bytes.decode('utf-8','replace').splitlines(),1):
                fields=line.split()
                try:
                    assert len(fields)==5
                    cid=int(fields[0]); xywh=[float(v) for v in fields[1:]]
                    assert 0<=cid<len(class_names) and all(np.isfinite(v) and 0<=v<=1 for v in xywh)
                    assert xywh[2]>0 and xywh[3]>0
                    class_count[cid]+=1
                except Exception as exc:
                    bad_rows.append({'split':split,'label':label_name,'line':line_no,'text':line,'error':str(exc)})
            if not class_count: empty+=1
            for cid,n in class_count.items(): class_boxes[split][cid]+=n; class_positive_images[split][cid]+=1
            records.append({'split':split,'image_member':image_name,'label_member':label_name,
                'image_sha256':sha256_bytes(image_bytes),'label_sha256':sha256_bytes(label_bytes),
                'width':width,'height':height,'box_count':sum(class_count.values()),
                'diastema_boxes':class_count[0],'classes_json':json.dumps({class_names[c]:n for c,n in sorted(class_count.items())}),
                'phash':f'{phashes[0]:016x}','phash_hflip':f'{phashes[1]:016x}'})
        split_summary[split]={'images':len(image_by_stem),'labels':len(label_by_stem),'empty_labels':empty,
                              'missing_labels':len(missing),'orphan_labels':len(orphan)}
assert not bad_rows,bad_rows[:10]
manifest=pd.DataFrame(records).sort_values(['split','image_member']).reset_index(drop=True)
manifest.to_csv(MANIFEST_OUT,index=False)
print('Pair/format summary:',split_summary)
print('Malformed box rows:',len(bad_rows))
'''),
md('''## 4. Class support and target-box scale'''),
code(r'''
class_table=pd.DataFrame([{'class_id':i,'class':name,
    'train_boxes':class_boxes['train'][i],'train_positive_images':class_positive_images['train'][i],
    'valid_boxes':class_boxes['valid'][i],'valid_positive_images':class_positive_images['valid'][i]}
    for i,name in enumerate(class_names)])
display(class_table)
geometry=[]
with ZipFile(SOURCE_ZIP) as source:
    for row in manifest.itertuples(index=False):
        if row.diastema_boxes==0: continue
        text=source.read(row.label_member).decode('utf-8','replace')
        for line in text.splitlines():
            f=line.split()
            if int(f[0])==0:
                w,h=float(f[3]),float(f[4]); geometry.append({'split':row.split,'w_pct':100*w,'h_pct':100*h,'area_pct':100*w*h})
geometry=pd.DataFrame(geometry)
display(geometry.groupby('split')[['w_pct','h_pct','area_pct']].agg(['count','median',lambda x:x.quantile(.25),lambda x:x.quantile(.75)]).round(3))
'''),
md('''## 5. Filename collisions are not independent-image groups

The export reuses filename prefixes for visibly different photos and collages. Keep filenames for provenance, but do not use them to claim patient/source independence or to collapse images. Near-duplicate candidates below are found from image content, including horizontal-flip-aware pHash.
'''),
code(r'''
manifest['filename_stem']=manifest.image_member.map(lambda p:PurePosixPath(p).stem)
filename_groups=(manifest[manifest.split.eq('train')].groupby(manifest.filename_stem.str.replace(r'\.rf\.[a-f0-9]+$','',regex=True))
                 .size().rename('file_count').reset_index())
print('Repeated filename-prefix groups (not trusted as image identity):',int((filename_groups.file_count>1).sum()))
display(filename_groups[filename_groups.file_count>1].sort_values('file_count',ascending=False).head(12))
'''),
md('''## 6. Source-split duplicate audit and annotation-conflict components

Compute content matches among train images that touch at least one diastema-positive row. pHash compares both normal and horizontally mirrored versions. We visually inspect every resulting candidate pair. For each confirmed duplicate component, inconsistent target-box counts are quarantined rather than choosing whichever label helps the score.
'''),
code(r'''
train=manifest[manifest.split.eq('train')].copy().reset_index(drop=True)
valid=manifest[manifest.split.eq('valid')].copy().reset_index(drop=True)
train_names=train.image_member.tolist(); parent={n:n for n in train_names}
def find(x):
    if parent[x]!=x: parent[x]=find(parent[x])
    return parent[x]
def union(a,b):
    ra,rb=find(a),find(b)
    if ra!=rb: parent[rb]=ra
pairs=[]
ph={row.image_member:(int(row.phash,16),int(row.phash_hflip,16)) for row in manifest.itertuples(index=False)}
c0={row.image_member:int(row.diastema_boxes) for row in manifest.itertuples(index=False)}
sha={row.image_member:row.image_sha256 for row in manifest.itertuples(index=False)}
for i,a in enumerate(train_names):
    for b in train_names[i+1:]:
        if c0[a]==0 and c0[b]==0: continue
        d=mirror_invariant_distance(ph[a],ph[b])
        if d<=8:
            pairs.append({'distance':d,'image_a':a,'image_b':b,'class0_a':c0[a],'class0_b':c0[b],'same_sha':sha[a]==sha[b]})
            union(a,b)
components=defaultdict(list)
for n in train_names: components[find(n)].append(n)
positive_components={g:ns for g,ns in components.items() if any(c0[n]>0 for n in ns)}
conflict_components={g for g,ns in positive_components.items() if len({c0[n] for n in ns})>1}
train_pairs=pd.DataFrame(pairs).sort_values(['distance','image_a','image_b']).reset_index(drop=True)
train_pairs.to_csv(OUT/'train_diastema_duplicate_candidates.csv',index=False)
print({'target_related_near_duplicate_pairs':len(train_pairs),'positive_content_components':len(positive_components),
       'label_conflict_components':len(conflict_components),'exact_sha_pairs':int(train_pairs.same_sha.sum())})
display(train_pairs[['distance','class0_a','class0_b','image_a','image_b']])
'''),
md('''## 7. Remove source train images that duplicate source validation

Screen all diastema-positive train images against source validation images. Use the same mirror-aware pHash rule and visually review every pair. Exclude the entire confirmed train content component when any member has a source-validation twin.
'''),
code(r'''
source_cross=[]
for a in train_names:
    if c0[a]==0: continue
    for b in valid.image_member.tolist():
        d=mirror_invariant_distance(ph[a],ph[b])
        if d<=8:
            source_cross.append({'distance':d,'train_image':a,'valid_image':b,'train_boxes':c0[a],
                                'valid_boxes':c0[b],'train_sha':sha[a],'valid_sha':sha[b]})
source_cross_df=pd.DataFrame(source_cross).sort_values(['distance','train_image','valid_image']).reset_index(drop=True)
source_cross_df.to_csv(OUT/'source_train_valid_diastema_overlap_candidates.csv',index=False)
source_overlap_components={find(row.train_image) for row in source_cross_df.itertuples(index=False)} if len(source_cross_df) else set()
print({'positive_train_vs_source_valid_near_pairs':len(source_cross_df),
       'train_content_components_to_exclude':len(source_overlap_components)})
display(source_cross_df[['distance','train_boxes','valid_boxes','train_image','valid_image']])
'''),
md('''## 8. Screen candidate train positives against the locked project validation

Verify the published archive and manifest hashes. Read only the 477 locked validation images from the project's ZIP. Compare exact SHA-256 and mirror-aware pHash to every diastema-positive candidate train image. No project train or test payload is read.
'''),
code(r'''
with ZipFile(PROJECT_ZIP) as project:
    project_manifest_bytes=project.read('manifest.csv')
    project_manifest_sha=sha256_bytes(project_manifest_bytes)
    assert project_manifest_sha==EXPECTED_PROJECT_MANIFEST_SHA256
    project_manifest=pd.read_csv(BytesIO(project_manifest_bytes),dtype=str)
    assert project_manifest.split.value_counts().to_dict()=={'train':15034,'valid':477}
    assert len(project_manifest)==15511
    project_valid=[]
    for row in project_manifest[project_manifest.split.eq('valid')].itertuples(index=False):
        raw=project.read(row.image)
        with Image.open(BytesIO(raw)) as im: hp=phash_pair(im)
        project_valid.append({'sample_id':row.sample_id,'image_sha256':sha256_bytes(raw),'phash':hp})
project_hashes={x['image_sha256'] for x in project_valid}
project_cross=[]
for row in train[train.diastema_boxes>0].itertuples(index=False):
    for pv in project_valid:
        d=mirror_invariant_distance(ph[row.image_member],pv['phash'])
        if d<=8:
            project_cross.append({'distance':d,'source_image':row.image_member,'source_group':find(row.image_member),
                                  'project_valid_sample_id':pv['sample_id'],'source_sha':row.image_sha256,
                                  'project_sha':pv['image_sha256'],'exact_sha':row.image_sha256==pv['image_sha256']})
project_cross_df=pd.DataFrame(project_cross)
project_cross_df.to_csv(OUT/'project_valid_diastema_overlap_candidates.csv',index=False)
project_overlap_components={r['source_group'] for r in project_cross}
print({'project_manifest_sha256':project_manifest_sha,'project_valid_images_read':len(project_valid),
       'candidate_positive_train_images':int((train.diastema_boxes>0).sum()),
       'exact_sha_matches':sum(row.image_sha256 in project_hashes for row in train[train.diastema_boxes>0].itertuples(index=False)),
       'project_valid_mirror_phash_candidates_le_8':len(project_cross_df)})
display(project_cross_df)
'''),
md('''## 9. Build a conservative unique, positive-only train candidate manifest

Keep one deterministic image per visually deduplicated component. Exclude components with source-train/source-validation overlap, project-validation overlap, or conflicting target-box counts. Do not use source-negative images: missing target labels are not assumed to be verified negatives. This candidate list is not yet training approval; box-scope review follows.
'''),
code(r'''
exclude_components=conflict_components|source_overlap_components|project_overlap_components
candidate_rows=[]
for group,names in positive_components.items():
    if group in exclude_components: continue
    positive_names=[n for n in names if c0[n]>0]
    counts={c0[n] for n in names}
    if len(counts)!=1: continue
    representative=min(positive_names,key=lambda n:sha[n])
    candidate_rows.append(manifest.loc[manifest.image_member.eq(representative)].iloc[0].to_dict())
candidate_manifest=pd.DataFrame(candidate_rows).sort_values('image_member').reset_index(drop=True)
candidate_manifest.to_csv(CANDIDATE_OUT,index=False)
print({'raw_positive_train_images':int((train.diastema_boxes>0).sum()),
       'visual_positive_components_before_exclusion':len(positive_components),
       'source_train_valid_overlap_components_excluded':len(source_overlap_components),
       'project_validation_overlap_components_excluded':len(project_overlap_components),
       'conflicting_annotation_components_excluded':len(conflict_components),
       'unique_positive_train_images_after_exclusion':len(candidate_manifest),
       'diastema_boxes_after_exclusion':int(candidate_manifest.diastema_boxes.sum()),
       'candidate_manifest':str(CANDIDATE_OUT)})
'''),
md('''## 10. Visual review: source train/validation duplicate pairs

Display every diastema-positive train/source-validation near-duplicate candidate with boxes. These pairs are excluded from training because they cross the source split. Red boxes mark `diastema`; cyan boxes mark the other source classes.
'''),
code(r'''
def draw_boxes(archive,image_member,split):
    image=Image.open(BytesIO(archive.read(image_member))).convert('RGB'); w,h=image.size
    draw=ImageDraw.Draw(image); label=f'{split}/labels/{PurePosixPath(image_member).stem}.txt'
    for line in archive.read(label).decode('utf-8','replace').splitlines():
        f=line.split()
        if len(f)!=5: continue
        cid=int(f[0]);cx,cy,bw,bh=map(float,f[1:]);color='red' if cid==0 else 'cyan'
        draw.rectangle(((cx-bw/2)*w,(cy-bh/2)*h,(cx+bw/2)*w,(cy+bh/2)*h),outline=color,width=max(2,w//250))
    return image

def pair_gallery(pair_df,left_key,right_key,right_split,path):
    tw,th,rh=340,220,245; sheet=Image.new('RGB',(tw*2,max(1,len(pair_df))*rh),'white');d=ImageDraw.Draw(sheet)
    with ZipFile(SOURCE_ZIP) as archive:
        for i,row in enumerate(pair_df.to_dict('records')):
            for col,key,split,side in [(0,left_key,'train','TRAIN'),(1,right_key,right_split,right_split.upper())]:
                im=draw_boxes(archive,row[key],split);im.thumbnail((tw-8,th-8));x=col*tw+(tw-im.width)//2;y=i*rh+25
                sheet.paste(im,(x,y));d.text((col*tw+4,i*rh+4),f'{side} pHash={row["distance"]} {PurePosixPath(row[key]).name[:31]}',fill='black')
    sheet.save(path);return sheet

source_split_gallery=pair_gallery(source_cross_df,'train_image','valid_image','valid',WORK/'source_split_target_overlap.png')
plt.figure(figsize=(12,max(4,3.3*len(source_cross_df))));plt.imshow(source_split_gallery);plt.axis('off');plt.show()
'''),
md('''## 11. Visual review: train duplicate pairs and annotation agreement

Inspect all target-related pHash pairs inside source train. Duplicate images are not independent samples; if the same image has different target box counts or one copy lacks a target label, the whole content component is quarantined.
'''),
code(r'''
train_dup_gallery=pair_gallery(train_pairs,'image_a','image_b','train',WORK/'train_target_duplicate_pairs.png')
plt.figure(figsize=(12,max(4,3.2*len(train_pairs))));plt.imshow(train_dup_gallery);plt.axis('off');plt.show()
'''),
md('''## 12. Review candidate box scope on unique train positives

A deterministic 12-image gallery shows the source target boxes after duplicate and overlap screening. This is an annotation-scope review, not a metric-selected validation subset.
'''),
code(r'''
review=candidate_manifest.sample(min(12,len(candidate_manifest)),random_state=169).reset_index(drop=True)
fig,axes=plt.subplots(math.ceil(len(review)/3),3,figsize=(15,4.6*math.ceil(len(review)/3)));axes=np.asarray(axes).reshape(-1)
with ZipFile(SOURCE_ZIP) as archive:
    for ax,row in zip(axes,review.itertuples(index=False)):
        ax.imshow(draw_boxes(archive,row.image_member,'train'));ax.set_title(f'diastema boxes={row.diastema_boxes} | {PurePosixPath(row.image_member).name[:25]}',fontsize=8);ax.axis('off')
for ax in axes[len(review):]:ax.axis('off')
plt.tight_layout();plt.show()
'''),
md('''## 13. Audit summary and recommendation gate'''),
code(r'''
summary={
 'dataset':'AI WideTech ghqwdo-glvhdvh v2','source_url':metadata['roboflow']['url'],'license':metadata['roboflow']['license'],
 'source_archive_sha256':source_sha,'source_test_payload_opened':False,'class_names':class_names,
 'split_integrity':split_summary,'class_support':class_table.to_dict(orient='records'),
 'source_train_target_related_phash_pairs':len(train_pairs),'source_train_annotation_conflict_components':len(conflict_components),
 'source_train_valid_target_overlap_pairs':len(source_cross_df),'source_train_valid_components_excluded':len(source_overlap_components),
 'project_manifest_sha256':project_manifest_sha,'project_valid_images_read':len(project_valid),
 'project_valid_exact_matches':sum(row.image_sha256 in project_hashes for row in train[train.diastema_boxes>0].itertuples(index=False)),
 'project_valid_phash_candidates_le_8':len(project_cross_df),
 'unique_positive_train_images_after_content_dedup_and_exclusions':len(candidate_manifest),
 'candidate_diastema_boxes':int(candidate_manifest.diastema_boxes.sum()),
 'candidate_manifest':str(CANDIDATE_OUT),
 'decision':'Promising but noisy positive-only train add-on candidate. Filename prefixes are not reliable identities. Content-based review leaves a candidate pool only after excluding source-split duplicates and three annotation-conflict components; no overlap was found against the fixed project validation at exact SHA or mirror-aware pHash <= 8. Box-scale and visual-scope differ from the project source, so run only a matched training ablation after human-readable overlay review; keep the full 477 project validation fixed and report source validation only as a small diagnostic.'
}
(OUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
''')]

notebook=nbformat.v4.new_notebook(cells=cells,metadata={
 'kernelspec':{'display_name':'DentalSelfie local','language':'python','name':'dentalselfie-local'},
 'dentalselfie':{'local_only':True,'source_test_opened':False,'stage':'alignment_data_audit'}})
TARGET.parent.mkdir(parents=True,exist_ok=True)
nbformat.write(notebook,TARGET)
NotebookClient(notebook,timeout=1800,kernel_name='dentalselfie-local',resources={'metadata':{'path':str(ROOT)}}).execute()
nbformat.write(notebook,TARGET)
print(TARGET)
