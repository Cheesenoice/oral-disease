"""Create and execute the oral-hygiene data audit notebook."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[2]
source = (root / 'src/scripts/audit_oralhygiene_calculus.py').read_text(encoding='utf-8')
source = source.replace('ROOT = Path(__file__).resolve().parents[2]', 'ROOT = Path.cwd()')
imports, remainder = source.split('reference = []', 1)
references, remainder = remainder.split('records = []', 1)
scan, summary = remainder.split('frame = pd.DataFrame(records)', 1)
cells = [
    nbformat.v4.new_markdown_cell('''# 14.18 - Oral hygiene calculus data audit

Inspect the Roboflow ZIP source, positive boxes and potential overlap with the project's frozen validation photographs. This audit reads train/valid members only. A prior ZIP integrity check read every archive member including source test bytes; no test images or labels were inspected. SIFT matches flag review candidates and cannot prove patient independence.'''),
    nbformat.v4.new_markdown_cell('## 1. Verify source and prepare image matching\nCheck the immutable archive SHA-256. SIFT descriptors compare local image features and can detect some crops, flips and brightness changes.'),
    nbformat.v4.new_code_cell(imports),
    nbformat.v4.new_markdown_cell('## 2. Index the fixed validation images\nExtract descriptors from the existing 239-image validation set. This defines a stable comparison target.'),
    nbformat.v4.new_code_cell('reference = []' + references + "\nprint('Validation images with descriptors:', len(reference))"),
    nbformat.v4.new_markdown_cell('## 3. Inspect candidate positive images\nValidate source class index and box geometry. Match each train/valid positive image against validation using SIFT and RANSAC. Store image provenance and highest inlier count.'),
    nbformat.v4.new_code_cell('records = []' + scan),
    nbformat.v4.new_markdown_cell('## 4. Summarize source and possible overlap\nA source-name group is flagged if any of its augmented images has at least eight inliers. Distances and matches are review evidence, not verified diagnoses.'),
    nbformat.v4.new_code_cell('frame = pd.DataFrame(records)' + summary + '''
flagged = set(frame.loc[frame.validation_inliers >= 8, 'source_stem'])
unflagged = frame[~frame.source_stem.isin(flagged)]
cross = set(frame.loc[frame.split == 'train', 'source_stem']) & set(frame.loc[frame.split == 'valid', 'source_stem'])
print({'flagged_source_names': len(flagged), 'unflagged_source_names': unflagged.source_stem.nunique(),
       'unflagged_images': len(unflagged), 'names_shared_by_source_train_valid': len(cross)})
display(frame.groupby('split').agg(images=('image','size'), names=('source_stem','nunique'),
    candidate_images=('validation_inliers',lambda values: int((values >= 8).sum()))))'''),
    nbformat.v4.new_markdown_cell('## 5. Inspect example annotations\nShow selected source images and their calculus boxes. This visualization checks annotation convention and is not clinical adjudication.'),
    nbformat.v4.new_code_cell('''import matplotlib.pyplot as plt
from PIL import ImageDraw
fig, axes = plt.subplots(3, 4, figsize=(14, 10))
with zipfile.ZipFile(ARCHIVE) as archive:
    for ax, row in zip(axes.flat, frame.head(12).itertuples()):
        image = Image.open(io.BytesIO(archive.read(row.image))).convert('RGB')
        draw = ImageDraw.Draw(image)
        for line in archive.read(row.label).decode().splitlines():
            values = line.split()
            if values and values[0] == '0':
                _, x, y, w, h = map(float, values)
                draw.rectangle(((x-w/2)*image.width, (y-h/2)*image.height,
                                (x+w/2)*image.width, (y+h/2)*image.height), outline='red', width=3)
        ax.imshow(image); ax.axis('off'); ax.set_title(f'{row.split} | inliers {row.validation_inliers}')
plt.tight_layout(); plt.show()''')]
notebook = nbformat.v4.new_notebook(cells=cells, metadata={'kernelspec': {'display_name':'DentalSelfie local','language':'python','name':'dentalselfie-local'}})
destination = root / 'notebooks/calculus/14_18_oralhygiene_data_audit.ipynb'
NotebookClient(notebook, timeout=600, kernel_name='dentalselfie-local', resources={'metadata': {'path': str(root)}}).execute()
nbformat.write(notebook, destination)
print('Executed', destination)
