"""Create an English mirror of the expanded Vietnamese thesis source.

Uses the public NLLB-200 distilled model locally. It does not send report text to
an online translation service. The output remains editable Markdown and keeps
the Vietnamese report's tables, figure references, order and section anchors.
"""

from __future__ import annotations

import re
from pathlib import Path

from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
import torch


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'vie/report_vi.md'
DETAIL = ROOT / 'vie/report_vi_technical.md'
OUTPUT = ROOT / 'en/report_en.md'
MODEL = 'facebook/nllb-200-distilled-600M'
BATCH_SIZE = 16
MAX_INPUT_TOKENS = 320

TOP_HEADINGS = {
    'LỜI CẢM ƠN': 'ACKNOWLEDGEMENTS',
    'LỜI CAM ĐOAN': 'DECLARATION',
    'DANH MỤC CÁC CHỮ VIẾT TẮT': 'LIST OF ABBREVIATIONS',
    'DANH MỤC CÁC BẢNG': 'LIST OF TABLES',
    'DANH MỤC HÌNH VẼ VÀ SƠ ĐỒ': 'LIST OF FIGURES AND DIAGRAMS',
    'KẾ HOẠCH THỰC HIỆN CÔNG VIỆC NHÓM': 'TEAM WORK PLAN',
    'MỞ ĐẦU': 'INTRODUCTION',
    'CHƯƠNG 1. TỔNG QUAN VÀ CƠ SỞ LÝ THUYẾT': 'CHAPTER 1. OVERVIEW AND THEORETICAL FOUNDATIONS',
    'CHƯƠNG 2. THU THẬP, KHÁM PHÁ VÀ CHUẨN BỊ DỮ LIỆU': 'CHAPTER 2. DATA COLLECTION, EXPLORATION AND PREPARATION',
    'CHƯƠNG 3. MÔ HÌNH CƠ SỞ VÀ GIAO THỨC THỰC NGHIỆM': 'CHAPTER 3. BASELINE MODELS AND EXPERIMENTAL PROTOCOL',
    'CHƯƠNG 4. CẢI TIẾN MÔ HÌNH THEO NHÃN': 'CHAPTER 4. MODEL IMPROVEMENTS BY LABEL',
    'CHƯƠNG 5. TRIỂN KHAI ANDROID NGOẠI TUYẾN': 'CHAPTER 5. OFFLINE ANDROID DEPLOYMENT',
    'CHƯƠNG 6. KIỂM CHỨNG HỆ THỐNG VÀ LUỒNG PHÒNG KHÁM': 'CHAPTER 6. SYSTEM VERIFICATION AND CLINIC WORKFLOW',
    'CHƯƠNG 7. TỔNG HỢP KẾT QUẢ VÀ THẢO LUẬN': 'CHAPTER 7. RESULTS AND DISCUSSION',
    'KẾT LUẬN VÀ KIẾN NGHỊ': 'CONCLUSION AND RECOMMENDATIONS',
    'PHỤ LỤC A. ĐỐI CHIẾU KẾT QUẢ LƯU TRỮ': 'APPENDIX A. ARCHIVED RESULTS RECONCILIATION',
    'PHỤ LỤC B. NOTEBOOK VÀ CÁCH TÁI LẬP': 'APPENDIX B. NOTEBOOKS AND REPRODUCTION',
    'TÀI LIỆU THAM KHẢO': 'REFERENCES',
}

TERM_MAP = [
    ('Huỳnh Hữu Trí', 'Huynh Huu Tri'),
    ('Nguyễn Việt Anh', 'Nguyen Viet Anh'),
    ('Đinh Trí Tài', 'Dinh Tri Tai'),
    ('Nguyễn Minh Tuấn', 'Nguyen Minh Tuan'),
    ('STT', 'No.'),
    ('Phụ trách', 'Owner'),
    ('Giai đoạn', 'Stage'),
    ('Kết quả', 'Deliverable'),
    ('Nội dung', 'Work item'),
    ('răng chen chúc', 'dental crowding'),
    ('chen chúc', 'crowding'),
    ('khe thưa', 'tooth spacing'),
    ('sâu răng', 'caries'),
    ('cao răng', 'calculus'),
    ('vùng nướu', 'gingival region'),
    ('viêm nướu', 'gingivitis'),
    ('nướu', 'gingiva'),
    ('bệnh răng', 'dental health'),
    ('thẩm mỹ răng', 'smile alignment'),
    ('ảnh cận', 'close-up image'),
    ('ảnh toàn khung', 'full-frame image'),
    ('ảnh toàn ảnh', 'full-image view'),
    ('ảnh trong miệng', 'intraoral image'),
    ('phân hoạch', 'split'),
    ('tập huấn luyện', 'training set'),
    ('tập validation', 'validation set'),
    ('tập đánh giá', 'evaluation set'),
    ('tập kiểm định', 'validation set'),
    ('suy luận ngoại tuyến', 'offline inference'),
    ('hộp dự đoán', 'predicted box'),
    ('hộp chú thích', 'annotation box'),
    ('khung dự đoán', 'predicted box'),
    ('ảnh điện thoại', 'phone image'),
]

TOKEN_RE = re.compile(
    r'\x01\d+\x01|`[^`]*`|'
    r'\[[^\]]+\]\([^)]*\)|https?://\S+|'
    r'(?<![\w])(?:[\w.-]+/)+[\w./-]+(?:\.\w+)?'
)
IMAGE_RE = re.compile(r'^(!\[)(.*?)(\]\()(.*?)(\)\s*)$')
LINK_RE = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
TABLE_SEPARATOR = re.compile(r'^\|(?:\s*:?-{3,}:?\s*\|)+\s*$')


def merge_sources() -> str:
    source = SOURCE.read_text(encoding='utf-8')
    detail = DETAIL.read_text(encoding='utf-8')
    for marker, block in re.findall(r'^<!-- ([^\n]+) -->[^\S\n]*\n(.*?)(?=^<!-- |\Z)',
                                    detail, re.M | re.S):
        anchor = f'\n# {marker}\n'
        if source.count(anchor) != 1:
            raise ValueError(f'Expected one source insertion point for {marker}')
        source = source.replace(anchor, '\n' + block.rstrip() + '\n' + anchor, 1)
    source = re.sub(r'^<!-- .*? -->\s*$', '', source, flags=re.M)
    source = source.replace('figure/flowcharts_vi/', 'vie/figures/flowcharts/')
    source = source.replace('figure/flowcharts_en/', 'en/figures/flowcharts/')
    return source


def protect_terms(text: str) -> str:
    for vi, en in TERM_MAP:
        text = re.sub(re.escape(vi), en, text, flags=re.I)
    return text


def has_vietnamese(text: str) -> bool:
    return bool(re.search(r'[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]',
                          text, re.I))


def batch_translate(texts: list[str], tokenizer, model) -> list[str]:
    if not texts:
        return []
    outputs = []
    for offset in range(0, len(texts), BATCH_SIZE):
        batch = texts[offset:offset + BATCH_SIZE]
        encoded = tokenizer(batch, return_tensors='pt', padding=True, truncation=True,
                            max_length=MAX_INPUT_TOKENS)
        with torch.inference_mode():
            generated = model.generate(**encoded, forced_bos_token_id=tokenizer.convert_tokens_to_ids('eng_Latn'),
                                        max_new_tokens=180, num_beams=1)
        outputs.extend(tokenizer.batch_decode(generated, skip_special_tokens=True))
    return outputs


def translate_line(line: str, queue: list[str]) -> str:
    image = IMAGE_RE.match(line)
    if image:
        alt = translate_line(image.group(2), queue)
        return f'{image.group(1)}{alt}{image.group(3)}{image.group(4)}{image.group(5)}'

    if line.startswith('# '):
        title = line[2:].strip()
        if title in TOP_HEADINGS:
            return '# ' + TOP_HEADINGS[title]

    prefix = ''
    content = line
    match = re.match(r'^(\s*(?:[-*+]\s+|\d+\.\s+|>\s+))', content)
    if match:
        prefix, content = match.group(1), content[match.end():]

    if content.startswith('|'):
        cells = content.split('|')
        translated = [translate_inline(cell, queue) for cell in cells]
        return prefix + '|'.join(translated)
    return prefix + translate_inline(content, queue)


def translate_inline(text: str, queue: list[str]) -> str:
    text = protect_terms(text)
    links = []
    def hold_link(match):
        label, target = match.groups()
        translated_label = queue_text(label, queue) if has_vietnamese(label) else label
        token = f'\x01{len(links)}\x01'
        links.append((token, f'[{translated_label}]({target})'))
        return token
    text = LINK_RE.sub(hold_link, text)
    fragments = TOKEN_RE.split(text)
    result = []
    for fragment in fragments:
        if not fragment:
            continue
        if fragment.startswith('`') or fragment.startswith('http') or re.match(r'\x01\d+\x01', fragment) or re.match(r'(?:[\w.-]+/)+', fragment):
            result.append(fragment)
        else:
            result.append(queue_text(fragment, queue))
    output = ''.join(result)
    for token, link in links:
        output = output.replace(token, link)
    return output


def queue_text(text: str, queue: list[str]) -> str:
    if not has_vietnamese(text):
        return text
    # Keep individual lines within the model context limit while preserving prose order.
    words = text.split()
    if len(words) < 170:
        queue.append(text)
        return f'\x00{len(queue) - 1}\x00'
    pieces, current = [], []
    for word in words:
        current.append(word)
        if len(current) >= 120 and re.search(r'[.!?;:]$', word):
            pieces.append(' '.join(current))
            current = []
    if current:
        pieces.append(' '.join(current))
    slots = [queue_text(piece, queue) for piece in pieces]
    return ' '.join(slots)


def main() -> None:
    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    tokenizer.src_lang = 'vie_Latn'
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL).eval()
    source_lines = merge_sources().splitlines()
    queue: list[str] = []
    templated = []
    in_code = False
    for line in source_lines:
        if line.startswith('```'):
            in_code = not in_code
            templated.append(line)
        elif in_code or TABLE_SEPARATOR.match(line.strip()):
            templated.append(line)
        else:
            templated.append(translate_line(line, queue))
    print(f'Translating {len(queue):,} text segments from {len(source_lines):,} Markdown lines...')
    unique = list(dict.fromkeys(queue))
    translated_unique = batch_translate(unique, tokenizer, model)
    lookup = dict(zip(unique, translated_unique, strict=True))
    translated = [lookup[item] for item in queue]
    output = '\n'.join(re.sub(r'\x00(\d+)\x00', lambda m: translated[int(m.group(1))], line)
                       for line in templated)
    OUTPUT.write_text(output.rstrip() + '\n', encoding='utf-8')
    print(f'Wrote {OUTPUT} ({len(output):,} characters)')


if __name__ == '__main__':
    main()
