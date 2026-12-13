"""Create the executed independent crop benchmark repair notebook."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient

root=Path(__file__).resolve().parents[2]
code=(root/'src/scripts/repair_oralhygiene_benchmark.py').read_text(encoding='utf-8')
code=code.replace('root=Path(__file__).resolve().parents[2]','root=Path.cwd()')
setup,rest=code.split("for split in ['train','valid']:",1)
materialize,summary=rest.split("selected.to_csv(report/'screened_manifest.csv',index=False)",1)
cells=[
    nbformat.v4.new_markdown_cell('''# 14.21 - A grouped close-up calculus benchmark

This source-specific benchmark evaluates a close-up, positive-only calculus task. The prior grouping used source names, flipped pHash and SIFT representatives. A subsequent all-image cross-split feature audit flagged 358 candidate pairs. Here we remove each linked training group and retain the validation groups. This is an exploratory 12-group validation, not a patient-disjoint or phone-camera benchmark. The original source test was not used for training or metric evaluation; all archive bytes were read earlier during a ZIP integrity check.'''),
    nbformat.v4.new_markdown_cell('## 1. Select groups to exclude\nA SIFT/RANSAC candidate is not automatically a confirmed duplicate. Conservatively remove all train groups with cross-split candidates.'),
    nbformat.v4.new_code_cell(setup+"\nprint('Removed groups:',sorted(excluded))\nprint('Retained images:',len(selected))"),
    nbformat.v4.new_markdown_cell('## 2. Verify and copy selected images\nCheck original image and label hashes. Keep the validation membership unchanged.'),
    nbformat.v4.new_code_cell("for split in ['train','valid']:"+materialize),
    nbformat.v4.new_markdown_cell('## 3. Save the resulting manifest\nReport images, boxes and source groups. Group-level performance is important because validation contains augmented views of a small number of groups.'),
    nbformat.v4.new_code_cell("selected.to_csv(report/'screened_manifest.csv',index=False)"+summary+"\ndisplay(selected.groupby('split').agg(images=('output_image','size'),boxes=('boxes','sum'),groups=('group','nunique')))"),
    nbformat.v4.new_markdown_cell('## 4. Inspect training images and labels\nBounding boxes are source annotations on close-up photos; visual inspection is not clinical adjudication.'),
    nbformat.v4.new_code_cell('''import matplotlib.pyplot as plt
from PIL import Image,ImageDraw
fig,axes=plt.subplots(2,4,figsize=(14,7))
for ax,row in zip(axes.flat,selected[selected.split=='train'].head(8).itertuples()):
    image=Image.open(target/row.split/'images'/row.output_image).convert('RGB'); draw=ImageDraw.Draw(image)
    for line in (target/row.split/'labels'/(Path(row.output_image).stem+'.txt')).read_text().splitlines():
        _,x,y,w,h=map(float,line.split())
        draw.rectangle(((x-w/2)*image.width,(y-h/2)*image.height,(x+w/2)*image.width,(y+h/2)*image.height),outline='red',width=3)
    ax.imshow(image);ax.axis('off')
plt.tight_layout();plt.show()''')]
book=nbformat.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'DentalSelfie local','language':'python','name':'dentalselfie-local'}})
destination=root/'notebooks/calculus/14_21_oralhygiene_benchmark_preparation.ipynb'
NotebookClient(book,timeout=300,kernel_name='dentalselfie-local',resources={'metadata':{'path':str(root)}}).execute()
nbformat.write(book,destination)
print('Executed',destination)
