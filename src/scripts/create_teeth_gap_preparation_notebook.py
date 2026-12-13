"""Build an executed teaching notebook for spacing dataset preparation."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[2]
code = (root/'src/scripts/prepare_teeth_gap_dataset.py').read_text(encoding='utf-8')
code = code.replace('ROOT = Path(__file__).resolve().parents[2]', 'ROOT = Path.cwd()')
setup, rem = code.split('records = []',1)
read, rem = rem.split('parents = list(range(len(records)))',1)
group, write = rem.split("for folder in ['train/images'",1)
cells = [
    nbformat.v4.new_markdown_cell('''# 16.26 - Prepare spacing images from teeth_gap v1

The source labels individual visible gaps. This benchmark is specific to its own positive images and annotations, and is not directly comparable with the project two-class validation. Train/validation source images are grouped before splitting using names, image hashes and geometric visual matches, including flipped copies. The held-out source test is not read. The source reports CC BY 4.0, but image origin and patient IDs are unknown. Images may contain facial regions and some source watermarks.'''),
    nbformat.v4.new_markdown_cell('## 1. Verify archive and initialize feature extraction\nThe ZIP checksum fixes provenance. A perceptual hash captures appearance similarity; SIFT checks local visual features.'),
    nbformat.v4.new_code_cell(setup),
    nbformat.v4.new_markdown_cell('## 2. Read positive examples and source annotations\nUse only images that contain the `spaced` class. Treat other images as unknown rather than confirmed negatives.'),
    nbformat.v4.new_code_cell('records = []'+read+"\nprint('Positive images:', len(records), 'boxes:', sum(r['boxes'] for r in records))"),
    nbformat.v4.new_markdown_cell('## 3. Group likely related scenes and split\nGroup exact copies, shared source names, close pHash under flips, and SIFT matches with at least 15 inliers and a 50% inlier ratio. These rules are heuristics and do not certify patient independence.'),
    nbformat.v4.new_code_cell('parents = list(range(len(records)))'+group+"\nprint('Groups:', len(groups), 'matching edges:', len(edges))"),
    nbformat.v4.new_markdown_cell('## 4. Materialize normalized training labels\nRetain each source spacing box and remap class 1 to class 0. Save image hashes, source names and split membership.'),
    nbformat.v4.new_code_cell("for folder in ['train/images'"+write+"\ndisplay(frame.groupby('split').agg(images=('image','size'),boxes=('boxes','sum'),groups=('group','nunique')))"),
    nbformat.v4.new_markdown_cell('## 5. Review sample annotations\nDisplay source boxes from each split. Images are research examples, and no clinical verification is claimed.'),
    nbformat.v4.new_code_cell('''import matplotlib.pyplot as plt
from PIL import ImageDraw
fig, axes = plt.subplots(2,4,figsize=(13,7))
selected = pd.concat([frame[frame.split == 'train'].head(4),frame[frame.split == 'valid'].head(4)])
for ax,row in zip(axes.flat,selected.itertuples()):
    image = Image.open(TARGET / row.split / 'images' / row.output_image).convert('RGB')
    draw = ImageDraw.Draw(image)
    for line in (TARGET / row.split / 'labels' / (Path(row.output_image).stem+'.txt')).read_text().splitlines():
        _,x,y,w,h = map(float,line.split())
        draw.rectangle(((x-w/2)*image.width,(y-h/2)*image.height,(x+w/2)*image.width,(y+h/2)*image.height),outline='red',width=3)
    ax.imshow(image); ax.axis('off'); ax.set_title(row.split)
plt.tight_layout(); plt.show()''')]
notebook = nbformat.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'DentalSelfie local','language':'python','name':'dentalselfie-local'}})
path = root/'notebooks/alignment/16_26_teeth_gap_data_preparation.ipynb'
NotebookClient(notebook,timeout=900,kernel_name='dentalselfie-local',resources={'metadata':{'path':str(root)}}).execute()
nbformat.write(notebook,path)
print('Executed',path)
