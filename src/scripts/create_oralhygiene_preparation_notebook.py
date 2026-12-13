"""Create and execute a readable data-preparation notebook."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[2]
code = (root / 'src/scripts/prepare_oralhygiene_calculus.py').read_text(encoding='utf-8')
code = code.replace('ROOT = Path(__file__).resolve().parents[2]', 'ROOT = Path.cwd()')
initial, rest = code.split('records = []', 1)
materialize, final = rest.split('assert len({row', 1)
cells = [
    nbformat.v4.new_markdown_cell('''# 14.19 - Screen and prepare additional calculus training images

The Roboflow oralhygienedetection2 v1 source contains close-up crops and augmented variants. Keep source-name groups unflagged by ordinary and flip-aware SIFT matching against the fixed project validation. These tests reduce obvious overlap without proving independence. The source train and source validation images are both used as candidate training data; the project validation remains fixed. A previous archive integrity check read source test bytes, but test images and labels were not inspected or used.'''),
    nbformat.v4.new_markdown_cell('## 1. Load and screen source groups\nVerify the source archive checksum and apply both recorded matching screens.'),
    nbformat.v4.new_code_cell(initial + "\nprint('Selected images:', len(selected), 'source names:', selected.source_stem.nunique())\ndisplay(selected.groupby('split').size())"),
    nbformat.v4.new_markdown_cell('## 2. Validate and materialize positive examples\nPreserve only class-0 boxes, reject invalid geometry and give each image a unique source-prefixed filename. Source-positive images do not establish the absence of any unlabeled deposits.'),
    nbformat.v4.new_code_cell('records = []' + materialize),
    nbformat.v4.new_markdown_cell('## 3. Record provenance\nSave image and label hashes, original source splits, selection method and overlap limitations in a versioned manifest.'),
    nbformat.v4.new_code_cell('assert len({row' + final + "\ndisplay(pd.DataFrame(records).groupby('source_split').agg(images=('image_name','size'), boxes=('boxes','sum')))"),
    nbformat.v4.new_markdown_cell('## 4. Display examples\nInspect source crops and selected boxes. Review is visual and does not establish a clinical diagnosis.'),
    nbformat.v4.new_code_cell('''import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
fig, axes = plt.subplots(2, 4, figsize=(14, 7))
for ax, record in zip(axes.flat, records[:8]):
    image = Image.open(TARGET / 'images/train' / record['image_name']).convert('RGB')
    draw = ImageDraw.Draw(image)
    for line in (TARGET / 'labels/train' / record['label_name']).read_text().splitlines():
        _, x, y, w, h = map(float, line.split())
        draw.rectangle(((x-w/2)*image.width, (y-h/2)*image.height,
                        (x+w/2)*image.width, (y+h/2)*image.height), outline='red', width=3)
    ax.imshow(image); ax.axis('off'); ax.set_title(record['source_split'])
plt.tight_layout(); plt.show()''')]
notebook = nbformat.v4.new_notebook(cells=cells, metadata={'kernelspec': {'display_name':'DentalSelfie local','language':'python','name':'dentalselfie-local'}})
destination = root / 'notebooks/calculus/14_19_oralhygiene_data_preparation.ipynb'
NotebookClient(notebook, timeout=600, kernel_name='dentalselfie-local', resources={'metadata': {'path': str(root)}}).execute()
nbformat.write(notebook, destination)
print('Executed', destination)
