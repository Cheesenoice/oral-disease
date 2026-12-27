"""Build one bilingual, mobile-sized PDF digest per source. Node 24 and ReportLab."""
import json
import os
from pathlib import Path
import subprocess

from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "readings"
OUT.mkdir(parents=True, exist_ok=True)
script = """import {sources,library} from './src/dental-library.ts';
console.log(JSON.stringify({sources,library}));"""
data = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", script], cwd=ROOT))
fonts = Path(os.environ.get("DENTAL_FONT_DIR", "C:/Windows/Fonts"))
for name, filename in [("Body", "arial.ttf"), ("Bold", "arialbd.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(fonts / filename)))

for key, source in data["sources"].items():
    cards = [item for item in data["library"] if item["source"] == key]
    pdf = Canvas(str(OUT / f"{key}.pdf"), pagesize=(340, 530), invariant=True)
    pdf.setTitle("DentalSelfie summary | " + source["title"])
    pdf.setAuthor("DentalSelfie")
    for page, card in enumerate(cards, 1):
        def block(text, y, font="Body", size=14, color="#19352F", leading=1.38):
            pdf.setFont(font, size)
            pdf.setFillColor(HexColor(color))
            for line in simpleSplit(text, font, size, 296):
                pdf.drawString(22, y, line)
                y -= size * leading
            return y

        pdf.setFillColor(HexColor("#0B493F"))
        pdf.rect(0, 480, 340, 50, fill=1, stroke=0)
        block("DentalSelfie    /    Evidence brief", 500, "Bold", 12, "#FFFFFF")
        block(f"SOURCE YEAR    {source['year']}      /      NOTE    {page} OF {len(cards)}", 456, "Bold", 9, "#116154")
        y = block(source["title"], 433, "Bold", 13, leading=1.22)
        y = block("ENGLISH", y - 12, "Bold", 9, "#116154")
        y = block(card["en"], y - 5)
        y = block("TIẾNG VIỆT", y - 16, "Bold", 9, "#116154")
        y = block(card["vi"], y - 5)
        assert y >= 65, (card["id"], y)
        pdf.setStrokeColor(HexColor("#C7DCD6"))
        pdf.line(22, 64, 318, 64)
        block("Summary by DentalSelfie. See the original for full context.", 47, "Body", 10, "#50655C")
        block(source["url"], 30, "Body", 8, "#116154")
        pdf.linkURL(source["url"], (20, 9, 320, 42), relative=0)
        pdf.showPage()
    pdf.save()
print(f"Built {len(data['sources'])} PDFs with {len(data['library'])} pages.")
