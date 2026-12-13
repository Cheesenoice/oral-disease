"""Create a seed repeat and a mosaic probability follow-up."""
from pathlib import Path
import json
import nbformat

root = Path(__file__).resolve().parents[2]
source = root / 'notebooks/calculus/14_13_calculus_yolo11s_mosaic_half.ipynb'
for tag, probability, seed in [('repeat', 0.5, 43), ('threequarter', 0.75, 42)]:
    notebook = nbformat.read(source, 4)
    notebook.cells[0].source = f'''# 14.14 {tag} - YOLO11s calculus follow-up

The seed-42 mosaic-0.5 run achieved 53.12% mAP50 and 23.42% mAP50-95 on frozen validation. This run uses mosaic {probability} and seed {seed}. The repeat changes the seed while the three-quarter arm changes mosaic probability. One run cannot establish a stable advantage.'''
    notebook.cells[4].source = notebook.cells[4].source.replace('seed42', f'seed{seed}')
    notebook.cells[9].source = f'## 5. Train the controlled comparison\nYOLO11s, 640 px, mosaic {probability}, seed {seed}. Keep the frozen data, other augmentations, optimizer and epoch budget fixed.'
    notebook.cells[10].source = (notebook.cells[10].source
        .replace('mosaic=0.5', f'mosaic={probability}')
        .replace('seed=42', f'seed={seed}')
        .replace("name='calculus_yolo11s_mosaic_half'", f"name='calculus_yolo11s_{tag}'"))
    notebook.cells[12].source = (notebook.cells[12].source
        .replace('runs/calculus_yolo11s_mosaic_half', f'runs/calculus_yolo11s_{tag}')
        .replace("model='yolo11s-mosaic-half'", f"model='yolo11s-{tag}'"))
    name = f'14_14_calculus_yolo11s_{tag}.ipynb'
    stage = root / f'.venv/work/kaggle/calculus_yolo11s_{tag}'
    stage.mkdir(parents=True, exist_ok=True)
    nbformat.write(notebook, root / 'notebooks/calculus' / name)
    nbformat.write(notebook, stage / name)
    metadata = dict(id=f'trihuynhviprovcl/ds-calculus-yolo11s-{tag}-20261119',
        title=f'DS Calculus YOLO11s {tag.title()} 20261119', code_file=name,
        language='python', kernel_type='notebook', is_private=False, enable_gpu=True,
        enable_internet=True, machine_shape='NvidiaTeslaT4',
        dataset_sources=['singh868/multi-class-oral-disease-detection-dataset/1'],
        competition_sources=[], kernel_sources=[])
    (stage / 'kernel-metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(name)
