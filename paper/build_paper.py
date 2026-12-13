from pathlib import Path
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)
from verify_evidence import comparison_rows

ROWS = tuple(comparison_rows())


def draw_figures():
    folder = HERE / "figures"
    folder.mkdir(exist_ok=True)
    font = ImageFont.truetype("arial.ttf", 29)
    bold = ImageFont.truetype("arialbd.ttf", 29)
    small = ImageFont.truetype("arial.ttf", 25)
    img = Image.new("RGB", (1020, 360), "white")
    d = ImageDraw.Draw(img)
    for x, y, r, b, label in [
        (210, 15, 810, 80, "Same train images and initialization"),
        (30, 147, 479, 218, "Native CIoU"),
        (541, 147, 990, 218, "50% CIoU + 50% NWD"),
        (210, 285, 810, 350, "Same evaluator and validation views"),
    ]:
        d.rounded_rectangle((x, y, r, b), 10, fill="#edf0f4", outline="#233749", width=3)
        d.text(((x+r)/2, (y+b)/2), label, font=bold, anchor="mm", fill="#142535")
    def arrow(x, start, end):
        d.line((x, start, x, end-9), fill="#203a4d", width=4)
        d.polygon(((x-8, end-11), (x+8, end-11), (x, end)), fill="#203a4d")
    for x in (255, 765):
        arrow(x, 80, 147)
        arrow(x, 218, 285)
    img.save(folder / "paired_protocol.png", dpi=(300, 300))
    img = Image.new("RGB", (1020, 390), "white")
    d = ImageDraw.Draw(img)
    labels = ("AP50", "AP50–95", "Recall")
    for i, (label, index) in enumerate(zip(labels, (4, 5, 3))):
        y = 55 + i * 100
        d.text((12, y+32), label, font=bold, fill="#111820", anchor="lm")
        for offset, row, color in ((0, ROWS[0], "#537186"), (37, ROWS[1], "#1d2933")):
            value = row[index]
            end = 170 + value * 7
            d.rectangle((170, y+offset, end, y+offset+30), fill=color)
            d.text((end+12, y+offset+15), f"{value:.2f}%", font=font, anchor="lm", fill="#111820")
    for i, (name, color) in enumerate((("CIoU", "#537186"), ("Hybrid", "#1d2933"))):
        x = 170 + 155 * i
        d.rectangle((x, 351, x+28, 377), fill=color)
        d.text((x+38, 365), name, font=small, anchor="lm", fill="#111820")
    img.save(folder / "paired_results.png", dpi=(300, 300))


def caption(doc, text, keep=False):
    p = doc.add_paragraph(text, "Caption")
    p.paragraph_format.keep_with_next = keep


def table(doc):
    caption(doc, "TABLE II. SPACING VALIDATION RESULTS (%)", True)
    t = doc.add_table(rows=0, cols=6)
    t.autofit = False
    t.style = "Table Grid"
    widths = (10, 18, 13, 13, 13, 19)
    for col, width in zip(t.columns, widths):
        col.width = Mm(width)
    for i, entries in enumerate([("n", "Arm", "Prec.", "Recall", "AP50", "AP50–95"), *ROWS]):
        row = t.add_row()
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for cell, width, value in zip(row.cells, widths, entries):
            cell.width = Mm(width)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.keep_with_next = i < len(ROWS)
            run = p.add_run(f"{value:.2f}" if isinstance(value, float) else str(value))
            run.font.size = Pt(9)
            run.bold = i == 0
    caption(doc, "Hybrid values from 16.64 equal those of the independently saved project-only control in 16.70. Crop deltas use the 16.70 control.")


def build():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Pt(45.35)
    sec.top_margin, sec.bottom_margin = Pt(54), Pt(72)
    for name, size in (("Normal", 10), ("Title", 24), ("Heading 1", 10),
                       ("Heading 2", 10), ("Caption", 8)):
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.color.rgb = None
        fonts = style.element.get_or_add_rPr().rFonts
        for theme in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            fonts.attrib.pop(qn(f"w:{theme}"), None)
        props = style.element.get_or_add_pPr()
        border = props.find(qn("w:pBdr"))
        if border is not None:
            props.remove(border)
        style.font.bold = name == "Heading 1"
        style.paragraph_format.space_before = Pt(0 if name == "Normal" else 4)
        style.paragraph_format.space_after = Pt(2)
        style.paragraph_format.line_spacing = 1
    doc.styles["Normal"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    doc.styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.styles["Heading 2"].font.italic = True
    doc.styles["Caption"].font.italic = False
    doc.core_properties.title = "Evaluating Scale-Calibrated Box Regression for Dental Spacing Detection in Intraoral Photographs"
    doc.core_properties.author = "DentalSelfie Research Team"
    lines = (HERE / "manuscript.md").read_text(encoding="utf-8-sig").splitlines()
    doc.add_paragraph(lines[0][2:], "Title").alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("\n".join(lines[2:5]))
    cols = doc.add_section(WD_SECTION.CONTINUOUS)._sectPr.find(qn("w:cols"))
    cols.set(qn("w:num"), "2")
    cols.set(qn("w:space"), "360")
    figures = {
        "[[FIG1]]": ("paired_protocol.png", "Fig. 1. Matched comparison of the native and hybrid regression terms."),
        "[[FIG2]]": ("paired_results.png", "Fig. 2. Paired results on the primary 477-image validation view."),
    }
    for line in lines[5:]:
        if not line:
            continue
        if line in figures:
            filename, label = figures[line]
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(str(HERE / "figures" / filename), width=Mm(84))
            caption(doc, label)
        elif line == "[[DATA_TABLE]]":
            caption(doc, "TABLE I. DATA USED IN THE EXPERIMENTS", True)
            summary = doc.add_table(rows=0, cols=3)
            summary.style = "Table Grid"
            summary.autofit = False
            widths = (47, 18, 19)
            for col, width in zip(summary.columns, widths):
                col.width = Mm(width)
            for row in [
                ("View", "Images", "Boxes"),
                ("Original project train", "15,034", "8,225"),
                ("Overlap-screened project train", "15,030", "8,223"),
                ("External crops added to train", "536", "662"),
                ("Primary validation", "477", "215"),
            ]:
                for cell, value, width in zip(summary.add_row().cells, row, widths):
                    cell.width = Mm(width)
                    p = cell.paragraphs[0]
                    p.paragraph_format.keep_with_next = row[0] != "Primary validation"
                    p.add_run(value).font.size = Pt(9)
        elif line == "[[CURVES]]":
            for filename, label in [
                ("learning_ap50.png", "Fig. 3. Archived AP50 history on development validation."),
                ("learning_recall.png", "Fig. 4. Archived recall history on development validation."),
            ]:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.keep_with_next = True
                p.add_run().add_picture(str(HERE / "figures" / filename), width=Mm(84))
                caption(doc, label)
        elif line == "[[ARTIFACT_TABLE]]":
            caption(doc, "TABLE III. ARCHIVED EXPERIMENT VERSIONS", True)
            records = doc.add_table(rows=0, cols=2)
            records.style = "Table Grid"
            records.autofit = False
            for column, mm in zip(records.columns, (21, 64)):
                column.width = Mm(mm)
            for idx, texts in enumerate([
                ("Run", "Archived evidence"),
                ("16.64 v2 [5]", "CIoU vs. CIoU–NWD. JSON hash prefix 12a3272cc447."),
                ("16.70 v1 [6]", "Project-only vs. crop-added hybrid. JSON hash prefix f6e7cc7e3f36."),
                ("Data [4]", "Locked manifest hash prefix 38cba0719470. Primary 477 and sensitivity 473."),
            ]):
                for cell, value, mm in zip(records.add_row().cells, texts, (21, 64)):
                    cell.width = Mm(mm)
                    run = cell.paragraphs[0].add_run(value)
                    run.font.size = Pt(9)
                    run.bold = idx == 0
                    cell.paragraphs[0].paragraph_format.keep_with_next = idx < 3
        elif line == "[[COLUMN]]":
            doc.add_paragraph().add_run().add_break(WD_BREAK.COLUMN)
        elif line == "[[FINAL_PAGE]]":
            doc.add_section(WD_SECTION.NEW_PAGE)
        elif line == "[[QUAL_PAGE]]":
            wide = doc.add_section(WD_SECTION.NEW_PAGE)
            wide._sectPr.find(qn("w:cols")).set(qn("w:num"), "1")
            doc.add_paragraph("Matched prediction examples", "Heading 1")
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(str(HERE / "figures/paired_examples.png"), width=Mm(166))
            caption(doc, "Fig. 5. Ground truth in green and model outputs in amber. Numbers are confidence scores. Photos are cropped for display after full-image inference. Adapted from Okasha's Dental v1 dataset [7], CC BY 4.0.")
            narrow = doc.add_section(WD_SECTION.CONTINUOUS)
            narrow._sectPr.find(qn("w:cols")).set(qn("w:num"), "2")
        elif line == "[[TABLE]]":
            table(doc)
        elif line.startswith("## "):
            doc.add_paragraph(line[3:], "Heading 1")
        elif line.startswith("### "):
            doc.add_paragraph(line[4:], "Heading 2")
        elif line.startswith("**"):
            label, body = line[2:].split("**", 1)
            p = doc.add_paragraph()
            p.add_run(label).bold = True
            p.add_run(body)
        else:
            p = doc.add_paragraph(line)
            if re.match(r"^\[\d+\]", line):
                p.paragraph_format.left_indent = Mm(4)
                p.paragraph_format.first_line_indent = Mm(-4)
                p.runs[0].font.size = Pt(8)
    doc.save(OUT / "DentalSelfie_Spacing_IEEE_Draft.docx")


if __name__ == "__main__":
    draw_figures()
    build()





