"""Render the Vietnamese edition with the shared PTIT document components."""

from pathlib import Path
import re
import unicodedata

from build_report import add_field
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt


SOURCE = Path(__file__).resolve().parents[1] / 'vie/report_vi.md'
DETAIL = SOURCE.with_name('report_vi_technical.md')


def add_content(doc, *, front_heading, heading, put, section):
    def start(label, fmt='decimal', page=None):
        section(doc, label, fmt, page, vietnamese=True)

    def insert_toc(styles):
        add_field(doc.add_paragraph(), f'TOC \\h \\z \\t "{styles}"')

    for level in (1, 2):
        name = f'TOC {level}'
        if name not in doc.styles:
            doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        toc_style = doc.styles[name]
        toc_style.font.name = 'Times New Roman'
        toc_style.font.size = Pt(12)
        toc_style.paragraph_format.space_before = Pt(0)
        toc_style.paragraph_format.space_after = Pt(2)
        toc_style.paragraph_format.line_spacing = 1.05

    source = SOURCE.read_text(encoding='utf-8')
    detail = DETAIL.read_text(encoding='utf-8')
    for marker, block in re.findall(r'^<!-- ([^\n]+) -->[^\S\n]*\n(.*?)(?=^<!-- |\Z)',
                                    detail, re.M | re.S):
        anchor = f'\n# {marker}\n'
        if source.count(anchor) != 1:
            raise ValueError(f'Expected one report insertion point for {marker}')
        source = source.replace(anchor, '\n' + block.rstrip() + '\n' + anchor, 1)
    parts = re.split(r'^# (.+)\n', source, flags=re.M)
    blocks = dict(zip(parts[1::2], parts[2::2], strict=True))
    counts = {'Table': 0, 'Figure': 0}

    def signature():
        for text in ('TP. Hồ Chí Minh, ngày 11 tháng 12 năm 2026',
                     'ĐẠI DIỆN NHÓM SINH VIÊN', '(Ký và ghi rõ họ tên)'):
            p = doc.add_paragraph(text)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.keep_with_next = True
        doc.add_paragraph().paragraph_format.space_after = Pt(35)

    start('Lời cảm ơn', 'lowerRoman', 1)
    front_heading(doc, 'LỜI CẢM ƠN', False)
    put(doc, blocks.pop('LỜI CẢM ƠN'), 'P', counts, vietnamese=True)
    signature()
    start('Lời cam đoan', 'lowerRoman')
    front_heading(doc, 'LỜI CAM ĐOAN', False)
    put(doc, blocks.pop('LỜI CAM ĐOAN'), 'P', counts, vietnamese=True)
    signature()
    start('Mục lục', 'lowerRoman')
    front_heading(doc, 'MỤC LỤC', False)
    insert_toc('PTIT Front Heading,1,PTIT Chapter,1,PTIT Section,2')
    start('Danh mục các bảng, sơ đồ, hình vẽ', 'lowerRoman')
    front_heading(doc, 'DANH MỤC CÁC BẢNG, SƠ ĐỒ, HÌNH VẼ', False)
    insert_toc('PTIT Table,1')
    insert_toc('PTIT Figure,1')
    blocks.pop('DANH MỤC CÁC BẢNG')
    blocks.pop('DANH MỤC HÌNH VẼ VÀ SƠ ĐỒ')
    start('Danh mục các ký hiệu và chữ viết tắt', 'lowerRoman')
    front_heading(doc, 'DANH MỤC CÁC KÝ HIỆU VÀ CHỮ VIẾT TẮT', False)
    put(doc, blocks.pop('DANH MỤC CÁC CHỮ VIẾT TẮT'), 'P', counts, vietnamese=True)

    opening = blocks.pop('MỞ ĐẦU')
    allocation = blocks.pop('KẾ HOẠCH THỰC HIỆN CÔNG VIỆC NHÓM')
    references = blocks.pop('TÀI LIỆU THAM KHẢO')
    entries = {int(number): text for number, text in re.findall(r'^(\d+)\. (.+)$', references, re.M)}
    vietnamese_refs = {31, 32}
    websites = {1, 2, 4, 14, 27, 29, 30}
    groups = (('Tiếng Việt', vietnamese_refs), ('Tiếng Anh', entries.keys() - vietnamese_refs - websites),
              ('Danh mục các website tham khảo', websites))
    reference_lines = []
    for title, members in groups:
        reference_lines.append(f'**{title}**')
        sorted_entries = sorted((entries[number] for number in members), key=lambda text:
                                unicodedata.normalize('NFKD', text.lstrip('[')).casefold())
        reference_lines.extend(f'{index}. {text}' for index, text in enumerate(sorted_entries, 1))
    references = '\n'.join(reference_lines)
    chapters = [(label, text) for label, text in blocks.items() if not label.startswith('PHỤ LỤC ')]
    appendices = [(label, text) for label, text in blocks.items() if label.startswith('PHỤ LỤC ')]
    ordered = [('MỞ ĐẦU', opening), ('BẢNG PHÂN CÔNG NHIỆM VỤ NHÓM THỰC HIỆN', allocation),
               *chapters, ('DANH MỤC TÀI LIỆU THAM KHẢO', references), *appendices]
    for label, text in ordered:
        chapter = re.match(r'CHƯƠNG (\d+)\. (.*)', label)
        appendix = re.match(r'PHỤ LỤC ([A-Z])\.', label)
        tag = chapter[1] if chapter else appendix[1] if appendix else 'P'
        running = (f'Chương {chapter[1]}. {chapter[2].capitalize()}' if chapter else
                   f'Phụ lục {tag}' if appendix else label.capitalize())
        start(running, page=1 if label == 'MỞ ĐẦU' else None)
        heading(doc, label)
        counts = {'Table': 0, 'Figure': 0}
        chunks = re.split(r'^## (.+)\n', text, flags=re.M)
        put(doc, chunks[0], tag, counts, vietnamese=True)
        for subheading, content in zip(chunks[1::2], chunks[2::2], strict=True):
            heading(doc, subheading, 'PTIT Section')
            put(doc, content, tag, counts, vietnamese=True)
