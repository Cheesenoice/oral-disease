from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_figures import render_mermaid
HERE=Path(__file__).resolve().parents[1]
render_mermaid(HERE/'mermaid/05_android.mmd',HERE/'figure/05_android.jpg')
