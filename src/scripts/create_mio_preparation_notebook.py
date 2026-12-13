"""Create an executed healthy-gingiva split preparation notebook."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient

root=Path(__file__).resolve().parents[2]
code=(root/'src/scripts/prepare_mio_healthy_split.py').read_text(encoding='utf-8')
code=code.replace('ROOT = Path(__file__).resolve().parents[2]','ROOT = Path.cwd()')
setup,rem=code.split('rows=[]',1)
read,rem=rem.split('parents=list(range(len(rows)))',1)
group,summary=rem.split('manifest=frame.to_csv(index=False)',1)
cells=[
    nbformat.v4.new_markdown_cell('''# 15.6 - Healthy gingiva image preparation

MIO Zenodo record 22047269 v2 labels these photos healthy at the image level. The source does not supply region boxes or independently verified patient identifiers. Reserve a grouped 20% image cohort for evaluation before any additional training. Keep source images local and retrieve the original archive from Zenodo when running an authorized experiment.'''),
    nbformat.v4.new_markdown_cell('## 1. Verify source and define image fingerprints\nCheck the published source MD5. Convert EXIF orientation before extracting perceptual hashes.'),
    nbformat.v4.new_code_cell(setup),
    nbformat.v4.new_markdown_cell('## 2. Read healthy image metadata\nCompute original-byte SHA-256 and orientation-aware dimensions without inventing patient identifiers.'),
    nbformat.v4.new_code_cell('rows=[]'+read+"\nprint('Images:',len(rows))"),
    nbformat.v4.new_markdown_cell('## 3. Group visually similar images\nJoin exact matches or pHash distance <=2, including horizontal flips. Split groups deterministically. Similarity grouping is a heuristic.'),
    nbformat.v4.new_code_cell('parents=list(range(len(rows)))'+group+"\ndisplay(frame.groupby('split').agg(images=('source','size'),groups=('group','nunique')))"),
    nbformat.v4.new_markdown_cell('## 4. Save split and checksums\nThe saved manifest contains no image bytes. The held-out healthy cohort remains separate from training.'),
    nbformat.v4.new_code_cell('manifest=frame.to_csv(index=False)'+summary),
    nbformat.v4.new_markdown_cell('## 5. View example images\nExamples are selected from the training side only and illustrate the source camera/view, not clinical ground-truth review.'),
    nbformat.v4.new_code_cell('''import matplotlib.pyplot as plt
fig, axes=plt.subplots(2,4,figsize=(14,7))
with zipfile.ZipFile(ARCHIVE) as archive:
    for ax,row in zip(axes.flat,frame[frame.split=='train'].head(8).itertuples()):
        image=ImageOps.exif_transpose(Image.open(io.BytesIO(archive.read(row.source)))).convert('RGB')
        ax.imshow(image); ax.axis('off')
plt.tight_layout(); plt.show()''')]
notebook=nbformat.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'DentalSelfie local','language':'python','name':'dentalselfie-local'},'dentalselfie':{'local_only':True}})
path=root/'notebooks/gingivitis/15_6_mio_healthy_split.ipynb'
NotebookClient(notebook,timeout=900,kernel_name='dentalselfie-local',resources={'metadata':{'path':str(root)}}).execute()
nbformat.write(notebook,path)
print('Executed',path)
