from pathlib import Path
from PIL import Image
assets=Path(__file__).resolve().parent.parent/'assets'
src=Image.open(assets/'va/original.png').convert('RGB')
assert src.size==(1280,960)
canvas=Image.new('RGB',(640,640),(114,114,114))
canvas.paste(src.resize((640,480),Image.Resampling.BILINEAR),(0,80))
(assets/'closing').mkdir(exist_ok=True)
canvas.save(assets/'closing/input.png')
