"""Build the English edition from the full, translated Vietnamese source."""

from pathlib import Path
import re
import unicodedata

from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Pt

from build_report import add_field

SOURCE = Path(__file__).resolve().parents[1] / 'en/report_en.md'


def add_content(doc, *, front_heading, heading, put, section):
    def start(label, fmt='decimal', page=None):
        section(doc, label, fmt, page, english_thesis=True)

    def insert_toc(styles):
        add_field(doc.add_paragraph(), f'TOC \\h \\z \\t "{styles}"')

    for level in (1, 2):
        name = f'TOC {level}'
        if name not in doc.styles:
            doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        style = doc.styles[name]
        style.font.name = 'Times New Roman'
        style.font.size = Pt(12)
        style.paragraph_format.space_before = Pt(0)
        style.paragraph_format.space_after = Pt(2)
        style.paragraph_format.line_spacing = 1.05

    source = SOURCE.read_text(encoding='utf-8')
    parts = re.split(r'^# (.+)\n', source, flags=re.M)
    blocks = dict(zip(parts[1::2], parts[2::2], strict=True))
    counts = {'Table': 0, 'Figure': 0}

    def signature():
        for text in ('Ho Chi Minh City, 11 December 2026',
                     'REPRESENTATIVE OF THE STUDENT TEAM', '(Signature and full name)'):
            p = doc.add_paragraph(text)
            p.alignment = 2
            p.paragraph_format.keep_with_next = True
        doc.add_paragraph().paragraph_format.space_after = Pt(35)

    start('Acknowledgements', 'lowerRoman', 1)
    front_heading(doc, 'ACKNOWLEDGEMENTS', False)
    put(doc, blocks.pop('ACKNOWLEDGEMENTS'), 'P', counts)
    signature()
    start('Declaration', 'lowerRoman')
    front_heading(doc, 'DECLARATION', False)
    put(doc, blocks.pop('DECLARATION'), 'P', counts)
    signature()
    start('Contents', 'lowerRoman')
    front_heading(doc, 'TABLE OF CONTENTS', False)
    insert_toc('PTIT Front Heading,1,PTIT Chapter,1,PTIT Section,2')
    start('List of tables and figures', 'lowerRoman')
    front_heading(doc, 'LIST OF TABLES, DIAGRAMS AND FIGURES', False)
    insert_toc('PTIT Table,1')
    insert_toc('PTIT Figure,1')
    blocks.pop('LIST OF TABLES')
    blocks.pop('LIST OF FIGURES AND DIAGRAMS')
    start('List of abbreviations', 'lowerRoman')
    front_heading(doc, 'LIST OF ABBREVIATIONS', False)
    put(doc, blocks.pop('LIST OF ABBREVIATIONS'), 'P', counts)

    opening = blocks.pop('INTRODUCTION')
    allocation = blocks.pop('TEAM WORK PLAN')
    conclusion = blocks.pop('CONCLUSION AND RECOMMENDATIONS')
    references = blocks.pop('REFERENCES')
    chapters = [(label, text) for label, text in blocks.items() if label.startswith('CHAPTER ')]
    appendices = [(label, text) for label, text in blocks.items() if label.startswith('APPENDIX ')]

    # Keep the same reference grouping and ordering as the Vietnamese edition.
    entries = {int(number): text for number, text in re.findall(r'^(\d+)\. (.+)$', references, re.M)}
    website_ids = {1, 2, 4, 14, 27, 29, 30}
    project_ids = {31, 32}
    groups = (('Project records', project_ids),
              ('Research literature', entries.keys() - website_ids - project_ids),
              ('Web resources', website_ids))
    ref_lines = []
    for label, ids in groups:
        ref_lines.append(f'**{label}**')
        values = sorted((entries[i] for i in ids if i in entries), key=lambda item:
                        unicodedata.normalize('NFKD', item.lstrip('[')).casefold())
        ref_lines.extend(f'{index}. {entry}' for index, entry in enumerate(values, 1))
    references = '\n'.join(ref_lines)

    ordered = [('INTRODUCTION', opening), ('TEAM TASK ALLOCATION', allocation),
               *chapters, ('CONCLUSION AND RECOMMENDATIONS', conclusion),
               ('REFERENCES', references), *appendices]
    for label, text in ordered:
        chapter = re.match(r'CHAPTER (\d+)\. (.*)', label)
        appendix = re.match(r'APPENDIX ([A-Z])\.', label)
        tag = chapter[1] if chapter else appendix[1] if appendix else 'P'
        if chapter:
            running = f'Chapter {chapter[1]}. {chapter[2].capitalize()}'
        elif appendix:
            running = f'Appendix {tag}'
        elif label == 'REFERENCES':
            running = 'References'
        elif label == 'CONCLUSION AND RECOMMENDATIONS':
            running = 'Conclusion and recommendations'
        elif label == 'TEAM TASK ALLOCATION':
            running = 'Team task allocation'
        else:
            running = 'Introduction'
        start(running, page=1 if label == 'INTRODUCTION' else None)
        heading(doc, label)
        counts = {'Table': 0, 'Figure': 0}
        chunks = re.split(r'^## (.+)\n', text, flags=re.M)
        put(doc, chunks[0], tag, counts)
        for subheading, content in zip(chunks[1::2], chunks[2::2], strict=True):
            heading(doc, subheading, 'PTIT Section')
            put(doc, content, tag, counts)
