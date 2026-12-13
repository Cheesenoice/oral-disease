"""Create controlled mosaic augmentation comparisons for calculus detection."""
from pathlib import Path
import json
import nbformat

root = Path(__file__).resolve().parents[2]
source = root / 'notebooks/calculus/14_12_calculus_grouped_yolo11s.ipynb'
for tag, mosaic in [('none', 0.0), ('half', 0.5)]:
    notebook = nbformat.read(source, 4)
    notebook.cells[0].source = f'''# 14.13 {tag} - YOLO11s mosaic augmentation comparison

This experiment varies only the probability of mosaic augmentation compared with notebook 14.12. Mosaic combines four training photos into a composite, changing image context and object scales. The fixed validation split and evaluation procedure are unchanged. Mosaic probability is {mosaic}. One seed screens the effect.'''
    notebook.cells[9].source = f'''## 5. Train with mosaic probability {mosaic}
Maintain model initialization, optimizer, batch, seed and epoch budget. All changes in results may reflect random variation as well as augmentation.'''
    notebook.cells[10].source = (notebook.cells[10].source
        .replace('mosaic=1.0', f'mosaic={mosaic}')
        .replace("name='calculus_grouped_yolo11s'", f"name='calculus_yolo11s_mosaic_{tag}'"))
    notebook.cells[12].source = (notebook.cells[12].source
        .replace("runs/calculus_grouped_yolo11s", f"runs/calculus_yolo11s_mosaic_{tag}")
        .replace("model='yolo11s'", f"model='yolo11s-mosaic-{tag}'"))
    name = f'14_13_calculus_yolo11s_mosaic_{tag}.ipynb'
    stage = root / f'.venv/work/kaggle/calculus_mosaic_{tag}'
    stage.mkdir(parents=True, exist_ok=True)
    nbformat.write(notebook, root / 'notebooks/calculus' / name)
    nbformat.write(notebook, stage / name)
    metadata = dict(id=f'trihuynhviprovcl/dentalselfie-calculus-mosaic-{tag}-20261119',
        title=f'DentalSelfie Calculus Mosaic {tag.title()} 20261119', code_file=name,
        language='python', kernel_type='notebook', is_private=False, enable_gpu=True,
        enable_internet=True, machine_shape='NvidiaTeslaT4',
        dataset_sources=['singh868/multi-class-oral-disease-detection-dataset/1'],
        competition_sources=[], kernel_sources=[])
    (stage / 'kernel-metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(name)
