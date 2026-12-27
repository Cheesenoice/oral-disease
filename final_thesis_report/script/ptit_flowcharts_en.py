"""Generate English versions of the 14 thesis flowcharts from the Vietnamese source."""

from pathlib import Path
import sys

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ptit_flowcharts as source  # noqa: E402
import translate_report_en as translator  # noqa: E402


def main():
    tokenizer = AutoTokenizer.from_pretrained(translator.MODEL)
    tokenizer.src_lang = 'vie_Latn'
    model = AutoModelForSeq2SeqLM.from_pretrained(translator.MODEL).eval()
    items = []
    locations = []
    for name, (rows, edges) in source.DIAGRAMS.items():
        for row_index, row in enumerate(rows):
            for col_index, (key, title, detail) in enumerate(row):
                for field, value in (('title', title), ('detail', detail)):
                    if value and translator.has_vietnamese(value):
                        locations.append((name, row_index, col_index, field))
                        items.append(translator.protect_terms(value))
    unique = list(dict.fromkeys(items))
    with torch.inference_mode():
        translated = translator.batch_translate(unique, tokenizer, model)
    mapping = dict(zip(unique, translated, strict=True))
    diagrams = {}
    for name, (rows, edges) in source.DIAGRAMS.items():
        out_rows = []
        for row_index, row in enumerate(rows):
            out_row = []
            for col_index, (key, title, detail) in enumerate(row):
                new = []
                for field, value in (('title', title), ('detail', detail)):
                    if value and translator.has_vietnamese(value):
                        new.append(mapping[translator.protect_terms(value)])
                    else:
                        new.append(value)
                out_row.append((key, new[0], new[1]))
            out_rows.append(out_row)
        diagrams[name] = (out_rows, edges)

    source.CARD_HEIGHT = 220
    source.ROW_HEIGHT = 285
    source.GAP = 48
    fonts = (source.ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 34),
             source.ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 40))
    output = HERE / 'en/figures/flowcharts'
    output.mkdir(parents=True, exist_ok=True)
    for name, (rows, edges) in diagrams.items():
        source.Flowchart(fonts, rows).save(name, edges, output)
    print(f'Generated {len(diagrams)} English flowcharts in {output}')


if __name__ == '__main__':
    main()
