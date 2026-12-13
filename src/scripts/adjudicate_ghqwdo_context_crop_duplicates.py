from __future__ import annotations
from pathlib import Path
import hashlib, json
import numpy as np, pandas as pd, imagehash
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'.venv/work/audit_ghqwdo'
DATA=WORK/'panel_crop_dataset'
CAND=WORK/'context_crop_visual_audit'
REPORT=ROOT/'docs/reports/alignment/ghqwdo_context_crop_duplicates'
REPORT.mkdir(parents=True,exist_ok=True)
manifest=pd.read_csv(DATA/'crop_manifest.csv')
assert len(manifest)==559 and manifest.source_group.is_unique

def hash_file(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def phash(image):
    return int(str(imagehash.phash(image)),16)
def normalized_hashes(rel):
    with Image.open(DATA/rel) as im: pixels=np.asarray(im.convert('RGB'))
    yy,xx=np.where(pixels.max(axis=2)>18)
    if len(xx): pixels=pixels[yy.min():yy.max()+1,xx.min():xx.max()+1]
    content=Image.fromarray(pixels); content.thumbnail((128,128))
    canvas=Image.new('RGB',(128,128),'black'); canvas.paste(content,((128-content.width)//2,(128-content.height)//2))
    return phash(canvas),phash(ImageOps.mirror(canvas))

# Pin the prior manually reviewed pHash <= 2 pairs.
prior=pd.read_csv(ROOT/'docs/reports/alignment/GHQWDO_V2_CROP_DUPLICATE_REVIEW_2026-11-23.csv')
prior_edges=[]
for r in prior.itertuples(index=False):
    a=f'train/images/{r.image_a}'; b=f'train/images/{r.image_b}'
    prior_edges.append({'source_a':a,'source_b':b,'phash_distance':int(r.mirror_invariant_phash_distance),
                        'review_tier':'previous_manual_phash_le2','basis':'prior visual review'})

# The 3-8 pHash contact sheets were inspected. Confirm only high-confidence
# same-photo/mirrored/resized pairs with geometric and aligned-pixel support.
sift=pd.read_csv(CAND/'sift_pixel_review.csv')
confirmed=sift[(sift.inliers>=30)&(sift.ratio>=0.80)&(sift.pixel_corr>=0.98)].copy()
assert len(confirmed)==16, len(confirmed)
source_by_crop=dict(zip(manifest.output_crop_image,manifest.source_group))
new_edges=[]
for r in confirmed.itertuples(index=False):
    a=source_by_crop[r.crop_a]; b=source_by_crop[r.crop_b]
    new_edges.append({'source_a':a,'source_b':b,'phash_distance':int(r.phash_d),
                      'review_tier':'manual_visual_plus_sift_pixel','basis':f"contact-sheet confirmed; SIFT inliers={int(r.inliers)}, ratio={r.ratio:.3f}, aligned grayscale correlation={r.pixel_corr:.5f}"})

# Independently recompute mirror-invariant pHash on the exact crop files.
hashes={r.output_crop_image:normalized_hashes(r.output_crop_image) for r in manifest.itertuples(index=False)}
source_crop={r.source_group:r.output_crop_image for r in manifest.itertuples(index=False)}
for edge in prior_edges+new_edges:
    assert edge['source_a'] in source_crop and edge['source_b'] in source_crop
    ha=hashes[source_crop[edge['source_a']]]; hb=hashes[source_crop[edge['source_b']]]
    d=min((x^y).bit_count() for x in ha for y in hb)
    assert d==edge['phash_distance'],(edge,d)

# Component-level deterministic keep: lexicographically first source image.
parents={s:s for s in manifest.source_group}
def find(x):
    while parents[x]!=x:
        parents[x]=parents[parents[x]]; x=parents[x]
    return x
def union(a,b):
    ra,rb=find(a),find(b)
    if ra!=rb: parents[max(ra,rb)]=min(ra,rb)
for e in prior_edges+new_edges: union(e['source_a'],e['source_b'])
components={}
for s in manifest.source_group: components.setdefault(find(s),[]).append(s)
keeper={s:min(group) for group in components.values() for s in group}
manifest['duplicate_group']=manifest.source_group.map(keeper)
manifest['keep_after_review']=manifest.source_group.eq(manifest.duplicate_group)
reason_by_excluded={}
for e in prior_edges+new_edges:
    for source in (e['source_a'],e['source_b']):
        if source!=keeper[source]: reason_by_excluded[source]=e['review_tier']
manifest['duplicate_review_reason']=manifest.source_group.map(reason_by_excluded)
manifest.loc[manifest.keep_after_review,'duplicate_review_reason']='retained'
manifest.to_csv(REPORT/'crop_manifest_reviewed.csv',index=False)

edges=pd.DataFrame(prior_edges+new_edges)
edges['group_keeper']=edges.source_a.map(keeper)
edges['excluded_copy']=[next((x for x in (e['source_a'],e['source_b']) if x!=keeper[e['source_a']]),'') for e in prior_edges+new_edges]
edges.to_csv(REPORT/'confirmed_duplicate_edges.csv',index=False)
# Preserve the full pHash 3-8 list, including unconfirmed candidates, with measured SIFT evidence.
all_candidates=pd.read_csv(CAND/'phash_candidates_3_to_8.csv').merge(sift,left_on=['crop_a','crop_b','distance'],right_on=['crop_a','crop_b','phash_d'],how='left')
confirmed_keys=set(zip(confirmed.crop_a,confirmed.crop_b))
all_candidates['decision']=['exclude_duplicate_copy' if (a,b) in confirmed_keys else 'candidate_only_no_drop' for a,b in zip(all_candidates.crop_a,all_candidates.crop_b)]
all_candidates.to_csv(REPORT/'all_phash_3_to_8_reviewed.csv',index=False)

kept=manifest[manifest.keep_after_review]
for r in manifest.itertuples(index=False):
    image_path=DATA/r.output_crop_image; label_path=DATA/r.output_crop_label
    assert image_path.is_file() and label_path.is_file(), (image_path,label_path)
    assert hash_file(image_path)==r.crop_image_sha256
    assert hash_file(label_path)==r.crop_label_sha256
    lines=[line.split() for line in label_path.read_text(encoding='utf-8').splitlines() if line.strip()]
    assert len(lines)==int(r.crop_boxes)
    for f in lines:
        assert len(f)==5 and f[0]=='0'
        xc,yc,bw,bh=map(float,f[1:])
        assert 0<=xc-bw/2<xc+bw/2<=1 and 0<=yc-bh/2<yc+bh/2<=1
summary={
 'source':'AI WideTech GHQWDO v2 train-only package; no source valid/test used',
 'source_archive_sha256':'5f4d9a6c974b6a43521119b1edd6f3c17cf67c24aa62e1eebb6c5b0b9b95521a',
 'crop_input_images':len(manifest),'crop_input_boxes':int(manifest.crop_boxes.sum()),
 'prior_reviewed_phash_le2_pairs':len(prior_edges),'new_phash_3_to_8_candidates':len(sift),
 'new_visually_and_geometrically_confirmed_same_photo_pairs':len(new_edges),
 'confirmed_edges_total':len(prior_edges)+len(new_edges),
 'duplicate_components_total':sum(len(g)>1 for g in components.values()),
 'final_images':len(kept),'final_boxes':int(kept.crop_boxes.sum()),
 'images_removed_vs_raw':len(manifest)-len(kept),
 'boxes_removed_vs_raw':int(manifest.crop_boxes.sum()-kept.crop_boxes.sum()),
 'unique_duplicate_component_sizes':sorted([len(g) for g in components.values() if len(g)>1],reverse=True),
 'source_validation_or_test_accessed':False,
 'fixed_project_validation_changed':False,
 'pHash_source':'ImageHash 4.3.2 pHash; foreground normalized, horizontal flip invariant',
 'new_edge_rule':'visual review plus SIFT RANSAC inliers >=30, inlier ratio >=0.80, and aligned grayscale correlation >=0.98',
 'limitation':'same underlying photo/case clones only; patient identity is not inferred; remaining near-duplicate candidates are not auto-removed',
 'files':{'reviewed_manifest_sha256':hash_file(REPORT/'crop_manifest_reviewed.csv'),'edges_sha256':hash_file(REPORT/'confirmed_duplicate_edges.csv')}
}
(REPORT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))





