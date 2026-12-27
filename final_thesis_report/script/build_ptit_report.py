"""Build the English DentalSelfie report using the original PTIT instructions."""

import argparse
from copy import deepcopy
from datetime import datetime
from io import BytesIO
from math import ceil
from pathlib import Path
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image, ImageDraw, ImageFont

import build_report as legacy
from ptit_montages import enlarged_montages


HERE = legacy.HERE
CONFIG = legacy.CONFIG
DEFAULT_TEMPLATE = (
    Path.home() / 'Desktop/skillset/gen_report/mẫu gốc - Báo cáo thực tập tốt nghiệp.docx'
)
COVER_LOGO = HERE / 'references/ptit-logo.png'
OUTPUT = HERE / 'en/DentalSelfie_PTIT_Report_EN.docx'
VI_OUTPUT = HERE / 'vie/DentalSelfie_PTIT_Report_VI.docx'
ASSIGNMENT_OUTPUT = HERE / 'vie/forms/DentalSelfie_Task_Assignment.docx'
legacy.TEXT_W = 16 / 2.54
legacy.MID_BLUE = '000000'
HEADING_STYLES = {1: 'PTIT Chapter', 2: 'PTIT Section', 3: 'PTIT Subsection'}
VI_NAMES = ('HUỲNH HỮU TRÍ', 'NGUYỄN VIỆT ANH', 'ĐINH TRÍ TÀI')
EN_NAMES = ('HUYNH HUU TRI', 'NGUYEN VIET ANH', 'DINH TRI TAI')
VI_SUPERVISOR = 'TS. NGUYỄN MINH TUẤN'
VI_COHORT = '2022–2026'
VI_TOPIC = ('Xây dựng ứng dụng di động tích hợp AI để sàng lọc các vấn đề răng miệng '
            'và theo dõi sức khỏe')
EN_SUPERVISOR = 'Nguyen Minh Tuan, Ph.D.'
EN_TOPIC = ('Development of an AI-Integrated Mobile Application for Oral Disease Screening '
            'and Health Monitoring')


def element(parent, tag, **attrs):
    node = OxmlElement(f'w:{tag}')
    for name, value in attrs.items():
        node.set(qn(f'w:{name}'), str(value))
    parent.append(node)
    return node


def styles(doc):
    normal = doc.styles['Normal']
    normal.font.name = legacy.FONT
    normal.font.size = Pt(12)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_before = Pt(3)
    normal.paragraph_format.space_after = Pt(3)
    for name in (*HEADING_STYLES.values(), 'PTIT Front Heading', 'PTIT Table',
                 'PTIT Figure', 'PTIT Running Text'):
        if name not in doc.styles:
            doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        st = doc.styles[name]
        st.base_style = normal
        st.font.name = legacy.FONT
        st.font.size = Pt(14 if name in ('PTIT Chapter', 'PTIT Front Heading') else
                         12 if name in ('PTIT Subsection', 'PTIT Table', 'PTIT Figure') else 13)
        st.font.bold = name != 'PTIT Figure'
        st.font.italic = name == 'PTIT Figure'
        st.paragraph_format.alignment = (WD_ALIGN_PARAGRAPH.LEFT if name in
                                         ('PTIT Section', 'PTIT Subsection') else WD_ALIGN_PARAGRAPH.CENTER)
        st.paragraph_format.page_break_before = False
        st.paragraph_format.keep_with_next = name != 'PTIT Figure'
        st.paragraph_format.space_before = Pt(8)
        st.paragraph_format.space_after = Pt(5)
        for prop in st.element.xpath('./w:pPr/w:pBdr|./w:pPr/w:numPr'):
            prop.getparent().remove(prop)
    running = doc.styles['PTIT Running Text']
    running.font.size, running.font.bold = Pt(10), False
    running.paragraph_format.keep_with_next = False
    running.paragraph_format.space_before = Pt(0)
    running.paragraph_format.space_after = Pt(0)
    for level, name in HEADING_STYLES.items():
        element(doc.styles[name].element.get_or_add_pPr(), 'outlineLvl', val=level - 1)


def section_geometry(section):
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin, section.right_margin = Cm(3), Cm(2)
    section.top_margin = section.bottom_margin = Cm(2)
    section.header_distance = section.footer_distance = Cm(1)


def section(doc, label='', fmt=None, start=None, *, vietnamese=False, english_thesis=False):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    section_geometry(sec)
    for tag in ('pgBorders', 'pgNumType'):
        existing = sec._sectPr.find(qn(f'w:{tag}'))
        if existing is not None:
            sec._sectPr.remove(existing)
    for part in (sec.header, sec.footer):
        part.is_linked_to_previous = False
        part.paragraphs[0].clear()
    if fmt:
        attrs = {'fmt': fmt}
        if start is not None:
            attrs['start'] = start
        numbering = element(sec._sectPr, 'pgNumType', **attrs)
        sec._sectPr.insert_element_before(numbering, 'w:cols', 'w:docGrid')
        header, footer = sec.header.paragraphs[0], sec.footer.paragraphs[0]
        for p in (header, footer):
            if p._p.pPr is not None:
                p._p.remove(p._p.pPr)
            p.style = 'PTIT Running Text'
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.tab_stops.add_tab_stop(Cm(16), WD_TAB_ALIGNMENT.RIGHT)
            p.paragraph_format.space_after = Pt(0)
        report_title = ('Đồ án tốt nghiệp Đại học' if vietnamese else
                        'Undergraduate Graduation Project')
        team_name = 'Nhóm E11' if vietnamese else 'Team E11' if english_thesis else 'Team DentalSelfie'
        legacy.set_font(header.add_run(f'{report_title}\t{label}'), 10)
        legacy.set_font(footer.add_run(f'{team_name}\t'), 10)
        legacy.add_field(footer, 'PAGE')
    return sec


def add_spine(paragraph, *, english=False):
    """Place the outer-cover spine in the binding margin."""
    width, height = 156, 3140
    spine = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(spine)
    draw.rectangle((1, 1, width - 2, height - 2), outline='black', width=5)
    font_dir = Path('C:/Windows/Fonts')
    regular = ImageFont.truetype(str(font_dir / 'times.ttf'), 42)
    small = ImageFont.truetype(str(font_dir / 'timesbd.ttf'), 38)
    names = EN_NAMES if english else VI_NAMES
    major = 'MAJOR: INFORMATION TECHNOLOGY' if english else 'CHUYÊN NGÀNH: CÔNG NGHỆ THÔNG TIN'
    cohort = '2022–2026' if english else VI_COHORT
    for text, y in (('\n'.join(names), 690), (major, 1700), (cohort, 2410)):
        bounds = draw.multiline_textbbox((0, 0), text, font=regular, spacing=2, align='center')
        label = Image.new('RGB', (ceil(bounds[2] - bounds[0]) + 8, ceil(bounds[3] - bounds[1]) + 8), 'white')
        ImageDraw.Draw(label).multiline_text((4 - bounds[0], 4 - bounds[1]), text, font=regular,
                                            fill='black', spacing=2, align='center')
        label = label.transpose(Image.Transpose.ROTATE_270)
        spine.paste(label, ((width - label.width) // 2, y - label.height // 2))
    city = 'HCMC\n2026' if english else 'TP.\nHCM\n2026'
    draw.multiline_text((width // 2, 2840), city, font=small, fill='black', anchor='mm', align='center')
    png = BytesIO()
    spine.save(png, 'PNG')
    png.seek(0)
    inline = paragraph.add_run().add_picture(png, width=Cm(1.29), height=Cm(25.27))._inline
    inline.tag = qn('wp:anchor')
    for key, value in {'distT': '0', 'distB': '0', 'distL': '0', 'distR': '0', 'simplePos': '0',
                       'relativeHeight': '1', 'behindDoc': '0', 'locked': '0', 'layoutInCell': '1',
                       'allowOverlap': '1'}.items():
        inline.set(key, value)
    inline.insert(0, OxmlElement('wp:simplePos'))
    inline[0].set('x', '0')
    inline[0].set('y', '0')
    for index, (axis, offset) in enumerate((('H', Cm(1.49)), ('V', Cm(2.94))), 1):
        position = OxmlElement(f'wp:position{axis}')
        position.set('relativeFrom', 'page')
        value = OxmlElement('wp:posOffset')
        value.text = str(int(offset))
        position.append(value)
        inline.insert(index, position)
    inline.insert(inline.index(inline.find(qn('wp:docPr'))), OxmlElement('wp:wrapNone'))


def cover(doc, samples, inner=False, *, vietnamese=False, english_thesis=False):
    qd449 = vietnamese or english_thesis
    institution = (('BỘ KHOA HỌC VÀ CÔNG NGHỆ',
                    'HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG',
                    'CƠ SỞ TẠI THÀNH PHỐ HỒ CHÍ MINH') if vietnamese else
                   ('MINISTRY OF SCIENCE AND TECHNOLOGY',
                    'POSTS AND TELECOMMUNICATIONS INSTITUTE OF TECHNOLOGY',
                    'HO CHI MINH CITY CAMPUS') if english_thesis else CONFIG['institution'][:3])
    faculty = 'KHOA CÔNG NGHỆ THÔNG TIN 2' if vietnamese else (
        'FACULTY OF INFORMATION TECHNOLOGY 2' if english_thesis else CONFIG['institution'][3])
    cover_lines = ((60, institution[0]), (61, institution[1]), (63, '------------------------------')) if qd449 else zip(
        (60, 61, 62, 62, 63), (*institution, faculty, '------------------------------'))
    for index, value in cover_lines:
        p = doc.add_paragraph()
        p._p.insert(0, deepcopy(samples[index]._p.pPr))
        p.paragraph_format.line_spacing = 1
        p.paragraph_format.space_before = Pt((39 if inner else 52) if qd449 and index == 60 else
                                             12 if index == 60 else 0)
        p.paragraph_format.space_after = Pt(2)
        legacy.set_font(p.add_run(value), 15 if english_thesis and index == 61 else
                        16 if vietnamese and index in (61, 62) else
                        13 if index == 61 else 14, bold=True)
        if index == 60 and qd449 and not inner:
            add_spine(p, english=english_thesis)
        if index == 60:
            p.paragraph_format.page_break_before = inner
            # Keep the sample's thin frame at its original distances from the paper edges.
            frame = deepcopy(samples[index]._p.xpath('.//w:pict')[-1])
            rect = frame[0]
            rect.set('id', '_x0000_s2102' if inner else '_x0000_s2101')
            if qd449:
                # Page-relative frame bounds measured from QD 449, samples 1 and 2.
                left, top, width, height = (2.30, 2.61, 17.24, 24.87) if inner else (3.42, 2.94, 16.43, 25.27)
                geometry = (f'margin-left:{Cm(left).pt:.2f}pt;margin-top:{Cm(top).pt:.2f}pt;'
                            f'width:{Cm(width).pt:.2f}pt;height:{Cm(height).pt:.2f}pt;')
            else:
                geometry = 'margin-left:78pt;margin-top:30pt;width:474pt;height:783pt;'
            rect.set('style', f'position:absolute;{geometry}z-index:-251660288;'
                     'mso-position-horizontal-relative:page;mso-position-vertical-relative:page')
            rect.set('filled', 'f')
            p.add_run()._r.append(frame)
    logo = doc.add_paragraph()
    logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    logo.paragraph_format.space_before = Pt(15)
    logo.paragraph_format.space_after = Pt(19)
    logo.add_run().add_picture(str(COVER_LOGO), width=Pt(94.2))
    titles = ('ĐỒ ÁN', 'TỐT NGHIỆP ĐẠI HỌC') if vietnamese else (
        ('UNDERGRADUATE', 'GRADUATION PROJECT') if english_thesis else (
        'UNDERGRADUATE', 'GRADUATION PROJECT')
        )
    for index, title in zip((67, 68), titles):
        p = doc.add_paragraph()
        p._p.insert(0, deepcopy(samples[index]._p.pPr))
        p.paragraph_format.line_spacing = 1
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        legacy.set_font(p.add_run(title), 36, bold=True)
    if not vietnamese and not english_thesis:
        major = doc.add_paragraph()
        major.alignment = WD_ALIGN_PARAGRAPH.CENTER
        major.paragraph_format.space_before = Pt(6)
        legacy.set_font(major.add_run('MAJOR IN INFORMATION TECHNOLOGY'), 14, bold=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(0.9)
    p.paragraph_format.right_indent = Cm(0.8)
    p.paragraph_format.space_before = Pt(31)
    topic = VI_TOPIC if vietnamese else EN_TOPIC if english_thesis else CONFIG['research_topic']
    legacy.set_font(p.add_run('Đề tài: ' if vietnamese else 'Research topic: '), 16, bold=True, italic=True)
    legacy.set_font(p.add_run(f'“{topic.upper()}”'), 16, bold=True)
    if vietnamese or english_thesis:
        if english_thesis:
            names = EN_NAMES
            supervisor = EN_SUPERVISOR
            lines = (f'Supervisor: {supervisor}', 'Student team:',
                     *(f"Student ID: {student['student_id']}\tName: {name}"
                       for name, student in zip(names, CONFIG['students'], strict=True)))
        else:
            names = VI_NAMES
            lines = (f'Giáo viên hướng dẫn: {VI_SUPERVISOR}', 'Nhóm sinh viên thực hiện:',
                     *(f"Mã SV: {student['student_id']}\tHọ và tên: {name}"
                       for name, student in zip(names, CONFIG['students'], strict=True)))
        for i, line in enumerate(lines):
            item = doc.add_paragraph()
            item.paragraph_format.left_indent = Cm(0.9)
            item.paragraph_format.tab_stops.add_tab_stop(Cm(7.3))
            item.paragraph_format.space_before = Pt(28 if i == 0 else 1)
            item.paragraph_format.space_after = Pt(2)
            legacy.set_font(item.add_run(line), 13, bold=i < 2)
        fields = []
    else:
        fields = [
            (f'Student {i}', f"{student['name']}  (ID {student['student_id']})")
            for i, student in enumerate(CONFIG['students'], 1)
        ]
        fields.extend((('Class', CONFIG['class']), ('Supervisor', CONFIG['supervisor'])))
    for i, (label, value) in enumerate(fields):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(0.9)
        p.paragraph_format.space_before = Pt(25 if i == 0 else 1)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(4.4))
        p.paragraph_format.tab_stops.add_tab_stop(Cm(4.9))
        legacy.set_font(p.add_run(f'{label}\t:\t{value}'), 13, bold=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt((162 if inner else 141) if qd449 else 91)
    month_year = CONFIG['report_date'].split(' ', 1)[1]
    if vietnamese or english_thesis:
        date = datetime.strptime(CONFIG['report_date'].title(), '%d %B %Y')
        location_date = (f'HO CHI MINH CITY, {date.year}' if english_thesis else
                         f'TP. HỒ CHÍ MINH, NĂM {date.year}')
    else:
        location_date = f"{CONFIG['city']}, {month_year}"
    legacy.set_font(p.add_run(location_date), 13, bold=True)


def heading(doc, title, style='PTIT Chapter'):
    return doc.add_paragraph(title, style)


def body(doc, text):
    p = doc.add_paragraph()
    legacy.set_run_markup(p, text, 12)
    return p


def front_heading(doc, title, page_break=True, indexed=True):
    if indexed:
        p = heading(doc, title, 'PTIT Front Heading')
    else:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        legacy.set_font(p.add_run(title), 14, bold=True)
    p.paragraph_format.page_break_before = page_break
    return p


def add_assignment_form(doc, *, qd449=False):
    """Build the standalone Vietnamese assignment sheet for supervisor review."""
    institution = doc.add_paragraph()
    institution.alignment = WD_ALIGN_PARAGRAPH.CENTER
    legacy.set_font(institution.add_run('HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG\n'
                                        'CƠ SỞ TẠI THÀNH PHỐ HỒ CHÍ MINH\n'
                                        'KHOA CÔNG NGHỆ THÔNG TIN 2'), 12, bold=True)
    title = front_heading(doc, 'PHIẾU GIAO NHIỆM VỤ ĐỒ ÁN TỐT NGHIỆP', False, indexed=False)
    title.paragraph_format.space_before = Pt(14)
    title.paragraph_format.space_after = Pt(12)

    body(doc, '**1. Nhóm sinh viên thực hiện**')
    for index, (name, student) in enumerate(zip(VI_NAMES, CONFIG['students'], strict=True)):
        role = 'Nhóm trưởng' if index == 0 else 'Thành viên'
        body(doc, f"{name} ({student['student_id']}) — {role}")
    for label, value in (
        ('2. Lớp và ngành đào tạo', f"{CONFIG['class']}, Công nghệ thông tin"),
        ('3. Giảng viên hướng dẫn', VI_SUPERVISOR),
        ('4. Tên đồ án tốt nghiệp', VI_TOPIC),
        ('5. Thời gian thực hiện', 'Ngày giao ____ / ____ / ________     Ngày nộp 11/12/2026' if qd449 else
         'Ngày giao ____ / ____ / ________     Ngày nộp ____ / ____ / ________'),
    ):
        field = body(doc, f'**{label}**\n{value}')
        field.alignment = WD_ALIGN_PARAGRAPH.LEFT

    body(doc, '**6. Nhiệm vụ và sản phẩm bàn giao**' if qd449 else '**6. Nhiệm vụ dự kiến và sản phẩm bàn giao**')
    duties = (
        'Điều phối tiến độ, thiết kế hệ thống và tích hợp năm mô hình phát hiện vào ứng dụng Android ngoại tuyến.',
        'Rà nguồn và chú thích, lọc ảnh trùng, chuẩn bị và lập hồ sơ phân hoạch dữ liệu.',
        'So sánh mô hình cơ sở với các mô hình theo nhãn, tổng hợp kết quả đánh giá và hồ sơ trọng số.',
    )
    if qd449:
        duties = (
            'Xử lý dữ liệu và mô hình chen chúc, khe thưa, phát triển luồng chụp và nhập ảnh.',
            'Xử lý dữ liệu và mô hình sâu răng, cao răng, tích hợp ONNX, kết quả và lịch sử.',
            'Xử lý dữ liệu và mô hình vùng nướu, phân loại ROI, phát triển luồng phòng khám.',
        )
    for name, duty in zip(VI_NAMES, duties, strict=True):
        body(doc, f'**{name}** — {duty}')
    body(doc, '**Sản phẩm chung** — Notebook tái lập, hồ sơ đánh giá, nguyên mẫu Android, '
              'luồng phòng khám minh họa và quyển đồ án.')

    for label, gap in (
        ('TP. Hồ Chí Minh, ngày ____ tháng ____ năm ________', 13),
        ('GIẢNG VIÊN HƯỚNG DẪN', 1),
        ('Ký và ghi rõ họ tên', 0),
        (VI_SUPERVISOR, 38),
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.right_indent = Cm(0.6)
        p.paragraph_format.space_before = Pt(gap)
        legacy.set_font(p.add_run(label), 12, bold=label == 'GIẢNG VIÊN HƯỚNG DẪN',
                        italic=label == 'Ký và ghi rõ họ tên')


def add_assignment_form_en(doc):
    institution = doc.add_paragraph()
    institution.alignment = WD_ALIGN_PARAGRAPH.CENTER
    legacy.set_font(institution.add_run(
        'POSTS AND TELECOMMUNICATIONS INSTITUTE OF TECHNOLOGY\n'
        'HO CHI MINH CITY CAMPUS\nFACULTY OF INFORMATION TECHNOLOGY 2'), 12, bold=True)
    title = front_heading(doc, 'GRADUATION PROJECT ASSIGNMENT', False, indexed=False)
    title.paragraph_format.space_before = Pt(14)
    title.paragraph_format.space_after = Pt(12)

    body(doc, '**1. Student team**')
    for index, (name, student) in enumerate(zip(EN_NAMES, CONFIG['students'], strict=True)):
        role = 'Team leader' if index == 0 else 'Team member'
        body(doc, f"{name} ({student['student_id']}) — {role}")
    for label, value in (
        ('2. Class and major', f"{CONFIG['class']}, Information Technology"),
        ('3. Supervisor', EN_SUPERVISOR),
        ('4. Graduation project title', EN_TOPIC),
        ('5. Project dates', 'Completion: 2 December 2026     Submission: 11 December 2026'),
    ):
        field = body(doc, f'**{label}**\n{value}')
        field.alignment = WD_ALIGN_PARAGRAPH.LEFT

    body(doc, '**6. Assigned work and deliverables**')
    duties = (
        'Prepare data and models for crowding and spacing; develop the photo capture and import workflow.',
        'Prepare data and models for caries and calculus; integrate ONNX inference, results and history.',
        'Prepare data and models for gingival regions and ROI classification; develop the clinic workflow.',
    )
    for name, duty in zip(EN_NAMES, duties, strict=True):
        body(doc, f'**{name}** — {duty}')
    body(doc, '**Shared deliverables** — Reproducible notebooks, evaluation records, Android prototype, '
              'demonstration clinic workflow and graduation project report.')

    for label, gap in (
        ('Ho Chi Minh City, date ____ / ____ / ________', 13),
        ('SUPERVISOR', 1),
        ('Signature and printed name', 0),
        (EN_SUPERVISOR, 38),
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.right_indent = Cm(0.6)
        p.paragraph_format.space_before = Pt(gap)
        legacy.set_font(p.add_run(label), 12, bold=label == 'SUPERVISOR',
                        italic=label == 'Signature and printed name')


def write_assignment_form(output):
    doc = Document()
    section_geometry(doc.sections[0])
    styles(doc)
    add_assignment_form(doc)
    doc.core_properties.title = 'Phiếu giao nhiệm vụ đồ án tốt nghiệp DentalSelfie'
    doc.core_properties.author = 'DentalSelfie Research Team'
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)


def caption(doc, title, style):
    return heading(doc, title, style)


def table(doc, rows):
    result = legacy.add_table(doc, rows)
    widths = None
    if rows[0] == ['Khoảng số', 'Nhánh', 'Chức năng']:
        widths = (3.0, 3.1, 9.9)
    elif rows[0] == ['STT', 'Nội dung', 'Phụ trách', 'Giai đoạn', 'Kết quả']:
        widths = (0.9, 6.4, 2.75, 2.3, 3.65)
    elif rows[0] == ['No.', 'Work item', 'Owner', 'Stage', 'Deliverable']:
        widths = (0.8, 7.0, 2.5, 2.6, 3.6)
    if widths:
        for column, width in zip(result.columns, widths, strict=True):
            column.width = Cm(width)
            for cell in column.cells:
                cell.width = Cm(width)
    legacy.set_table_borders(result, '000000', '4')
    for row in result.rows:
        for cell in row.cells:
            legacy.shade(cell, 'FFFFFF')
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.name = legacy.FONT
                    run.font.size = Pt(9.5 if len(rows[0]) > 4 else 10.5)
    return result


def subsection(source, name, index=0):
    matches = list(re.finditer(rf'^### {re.escape(name)}\s*$', source, re.M))
    start = matches[index].end()
    end = re.search(r'^###? ', source[start:], re.M)
    return source[start:start + end.start()] if end else source[start:]


def table_source(source, label):
    match = re.search(rf'^\*\*Table \d+\. {re.escape(label)}\.\*\*\n((?:\|[^\n]*\n)+)',
                      source, re.M)
    return match.group(1)


def put(doc, text, number, counts, *, vietnamese=False, english_thesis=False):
    """Render the subset of the report Markdown used by the PTIT edition."""
    lines = iter(text.splitlines())
    line = next(lines, None)
    while line is not None:
        value = line.strip()
        if value.startswith('|'):
            rows = []
            while line is not None and line.strip().startswith('|'):
                rows.append(line.strip())
                line = next(lines, None)
            table(doc, legacy.md_table_rows(rows))
            continue
        if value.startswith('```'):
            code = []
            for line in lines:
                if line.strip().startswith('```'):
                    break
                code.append(line)
            if code and not value.startswith('```mermaid'):
                p = doc.add_paragraph()
                legacy.set_font(p.add_run('\n'.join(code)), 10, name='Consolas')
        elif value.startswith('!['):
            alt, path = re.fullmatch(r'!\[(.*?)\]\((.*?)\)', value).groups()
            panels = enlarged_montages(HERE / path)
            figure = 'Hình' if vietnamese else 'Figure'
            if not panels:
                if (vietnamese and path.startswith(('figure/emulator_vietnamese/', 'vie/figures/flowcharts/',
                                                    'figure/review_charts_vi/')) or
                        english_thesis and path.startswith(('figure/emulator_vietnamese/',
                                                            'en/figures/flowcharts/',
                                                            'figure/review_charts_vi/'))):
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.keep_with_next = True
                    if path.startswith('figure/emulator_vietnamese/'):
                        p.add_run().add_picture(str(HERE / path), height=Cm(15.2))
                    else:
                        p.add_run().add_picture(str(HERE / path), width=Cm(15.8))
                else:
                    legacy.add_picture(doc, alt, path)
            for index, panel in enumerate(panels or [None], 1):
                if panel is not None:
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.keep_with_next = True
                    p.add_run().add_picture(panel, width=Cm(15.8))
                counts['Figure'] += 1
                suffix = (f' (phần {index}/{len(panels)})' if vietnamese else
                          f' (part {index}/{len(panels)})') if len(panels) > 1 else ''
                caption(doc, f"{figure} {number}.{counts['Figure']}. {alt.rstrip('.')}{suffix}", 'PTIT Figure')
        elif value.startswith(('**Table ', '**Bảng ')):
            counts['Table'] += 1
            title = re.sub(r'^\*\*(?:Table|Bảng) \S+\s*|\*\*$', '', value)
            label = 'Bảng' if vietnamese else 'Table'
            caption(doc, f"{label} {number}.{counts['Table']}. {title}", 'PTIT Table')
        elif value.startswith('### '):
            heading(doc, value[4:], HEADING_STYLES[3])
        elif value and not value.startswith(('**Figure ', '#### ', '---')):
            body(doc, value.removeprefix('> '))
        line = next(lines, None)


def main(template, output, *, vietnamese=False, english_thesis=False):
    doc = Document(template)
    samples = list(doc.paragraphs)
    if 'MỤC LỤC' != samples[96].text.rstrip():
        raise ValueError('The selected DOCX does not match the original PTIT sample.')
    doc._element.body.clear_content()
    section_geometry(doc.sections[0])
    styles(doc)
    for part in (doc.sections[0].header, doc.sections[0].footer):
        part.paragraphs[0].clear()
    if english_thesis:
        from ptit_english import add_content

        cover(doc, samples, english_thesis=True)
        section(doc, english_thesis=True)
        section(doc, english_thesis=True)
        cover(doc, samples, inner=True, english_thesis=True)
        section(doc, english_thesis=True)
        add_assignment_form_en(doc)
        doc.styles['PTIT Subsection'].font.size = Pt(13)
        add_content(doc, front_heading=front_heading, heading=heading,
                    put=lambda d, t, n, c: put(d, t, n, c, english_thesis=True),
                    section=section)
        doc.core_properties.title = 'DentalSelfie Undergraduate Graduation Project'
        doc.core_properties.subject = EN_TOPIC
        doc.core_properties.author = 'DentalSelfie Team E11'
        doc.save(output)
        return
    if vietnamese:
        from ptit_vietnamese import add_content

        cover(doc, samples, vietnamese=True)
        section(doc, vietnamese=True)
        section(doc, vietnamese=True)
        cover(doc, samples, inner=True, vietnamese=True)
        section(doc, vietnamese=True)
        add_assignment_form(doc, qd449=True)
        doc.styles['PTIT Subsection'].font.size = Pt(13)
        add_content(doc, front_heading=front_heading, heading=heading,
                    put=put, section=section)
        doc.core_properties.title = 'Đồ án tốt nghiệp đại học DentalSelfie'
        doc.core_properties.subject = VI_TOPIC
        doc.core_properties.author = 'Nhóm DentalSelfie'
        doc.save(output)
        return
    cover(doc, samples)
    cover(doc, samples, inner=True)
    section(doc, 'Preliminary pages', 'lowerRoman', 1)
    front_heading(doc, 'TABLE OF CONTENTS', False, indexed=False)
    legacy.add_field(doc.add_paragraph(), 'TOC \\h \\z \\t "PTIT Front Heading,1,PTIT Chapter,1,PTIT Section,2"')
    source = (HERE / 'report.md').read_text(encoding='utf-8-sig')
    front_heading(doc, 'ACKNOWLEDGEMENTS')
    body(doc, source.split('## ACKNOWLEDGEMENTS', 1)[1].split('## ABSTRACT', 1)[0].strip())
    front_heading(doc, 'LIST OF ABBREVIATIONS')
    table(doc, legacy.md_table_rows(source.split('## ABBREVIATIONS', 1)[1]
                                  .split('## TEAM WORK PLAN', 1)[0].strip().splitlines()))
    for name in ('Table', 'Figure'):
        front_heading(doc, 'LIST OF TABLES' if name == 'Table' else 'LIST OF FIGURES AND DIAGRAMS')
        legacy.add_field(doc.add_paragraph(), f'TOC \\h \\z \\t "PTIT {name},1"')
    front_heading(doc, 'TEAM WORK PLAN')
    work_plan = source.split('## TEAM WORK PLAN', 1)[1].split('\n# ', 1)[0]
    table(doc, legacy.md_table_rows(
        [line for line in work_plan.splitlines() if line.strip().startswith('|')]
    ))
    section(doc, 'Introduction', 'decimal', 1)
    heading(doc, 'INTRODUCTION')
    body(doc, 'DentalSelfie investigates whether mobile photographs can support localization of visible dental findings. The project evaluates five specialist detectors for caries, gingival regions, calculus, crowding and spacing. It also studies whether a classifier can grade an already localized gingival region. The intended output is a marked region for review by the patient or dentist.')
    body(doc, 'The work begins with annotation audits and fixed validation cohorts. It then compares controlled baselines and specialist methods, integrates selected model exports in an Android prototype and verifies the offline and clinic workflows. Independent phone-photo performance remains an open measurement.')
    body(doc, 'The seven chapters cover theory, data preparation, baselines, specialist improvements, Android deployment, system verification, and comparative findings.')
    build_chapters(doc)
    section(doc, 'Conclusion and recommendations', 'decimal')
    heading(doc, 'CONCLUSION AND RECOMMENDATIONS')
    conclusion = (HERE / 'chapters/09.md').read_text(encoding='utf-8').split('\n', 1)[1]
    for paragraph in conclusion.split('\n\n'):
        if paragraph.strip():
            body(doc, paragraph.strip())
    add_back_matter(doc, source)
    doc.core_properties.title = 'DentalSelfie Undergraduate Graduation Project'
    doc.core_properties.subject = CONFIG['research_topic']
    doc.core_properties.author = 'DentalSelfie Research Team'
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)


def build_chapters(doc):
    # The chapter map follows the BRCA report's theory-to-validation narrative.
    from ptit_chapter_map import chapters

    for number, (title, sections) in enumerate(chapters(HERE, subsection, table_source), 1):
        section(doc, f'Chapter {number}. {title}', 'decimal')
        heading(doc, f'CHAPTER {number}. {title.upper()}')
        counts = {'Table': 0, 'Figure': 0}
        for index, (label, text) in enumerate(sections, 1):
            heading(doc, f'{number}.{index}. {label}', HEADING_STYLES[2])
            put(doc, text, number, counts)


def add_back_matter(doc, source):
    for letter, filename, title in (
        ('A', 'metric_audit.md', 'METRIC VERIFICATION'),
    ):
        section(doc, f'Appendix {letter}', 'decimal')
        heading(doc, f'APPENDIX {letter}. {title}')
        raw = (HERE / 'references' / filename).read_text(encoding='utf-8').split('\n', 1)[1]
        raw = raw.replace('input register in Appendix A', 'input register in Appendix B')
        raw = raw.replace('\n| Target', '\n**Table 1. Selected archived evaluations.**\n| Target', 1)
        put(doc, raw, letter, {'Table': 0, 'Figure': 0})
    section(doc, 'Appendix B', 'decimal')
    heading(doc, 'APPENDIX B. NOTEBOOK AND ARTIFACT INDEX')
    raw = source.split('## APPENDIX A. REPRODUCTION AND CHECKPOINT PROVENANCE', 1)[1]
    for index, label in enumerate(
        ('Reproduction map: source data, Kaggle inputs, notebooks and result records',
         'Artifact map for selected checkpoints'), 1
    ):
        title = re.search(rf'^#{{3,4}} {re.escape(label)}\s*$', raw, re.M)
        following = raw[title.end():]
        next_heading = re.search(r'^#{2,4} ', following, re.M)
        heading(doc, f'B.{index}. {label}', HEADING_STYLES[2])
        put(doc, following[:next_heading.start()], 'B', {'Table': index - 1, 'Figure': 0})
    body(doc, 'The full notebook register is available in report/06_notebook_register/README.md. '
              'Each selected validation value traces to the dataset revision, fixed cohort, checkpoint and evaluator.')
    section(doc, 'References', 'decimal')
    heading(doc, 'REFERENCES')
    raw = source.split('## REFERENCES', 1)[1].split('## APPENDIX A.', 1)[0].strip()
    put(doc, raw, 'R', {'Table': 0, 'Figure': 0})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--template', type=Path, default=DEFAULT_TEMPLATE)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--language', choices=('en', 'vi'), default='en')
    parser.add_argument('--assignment-output', type=Path, default=ASSIGNMENT_OUTPUT)
    args = parser.parse_args()
    vietnamese = args.language == 'vi'
    output = args.output or (VI_OUTPUT if vietnamese else OUTPUT)
    output.parent.mkdir(parents=True, exist_ok=True)
    main(args.template, output, vietnamese=vietnamese, english_thesis=args.language == 'en')
