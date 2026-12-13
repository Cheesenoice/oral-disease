"""Render paper diagnostics from saved histories and verified paired predictions."""
import csv
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
WORK = HERE.parent / ".venv/work"
FONTS = {n: ImageFont.truetype("arial.ttf", n) for n in (24, 27, 30)}


def iou(a, b):
    x = max(0, min(a[2], b[2])-max(a[0], b[0]))
    y = max(0, min(a[3], b[3])-max(a[1], b[1]))
    return x*y/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-x*y)


def render_pairs():
    path = WORK / "ieee-pairs"
    cases = json.loads((path / "predictions.json").read_text())
    arms = ("ciou_control", "ciou_nwd")
    categories = {(False, True): "Hybrid match only", (True, False): "Control match only",
                  (False, False): "Missed by both"}
    chosen = {}
    for case, row in sorted(cases.items()):
        if len(row["reference"]) != 1:
            continue
        box = row["reference"][0]
        flags = tuple(any(iou(box, p[:4]) >= .5 for p in row[k]) for k in arms)
        if flags in categories:
            chosen.setdefault(flags, (case, row))
    print("Illustrative categories:", list(chosen))
    assert len(chosen) >= 2
    canvas = Image.new("RGB", (1080, 55 + len(chosen)*365), "white")
    draw = ImageDraw.Draw(canvas)
    selections = []
    for j, name in enumerate(("Source annotation", "Native CIoU", "CIoU–NWD")):
        draw.text((j*360+180, 23), name, anchor="mm", font=FONTS[30], fill="black")
    for i, flags in enumerate(k for k in categories if k in chosen):
        case, row = chosen[flags]
        box = row["reference"][0]
        cx, cy = (box[0]+box[2])/2, (box[1]+box[3])/2
        side = max(74, 2.8*max(box[2]-box[0], box[3]-box[1]))
        im = Image.open(path / f"{case}.jpg").convert("RGB")
        left = min(max(0, cx-side/2), max(0, im.width-side))
        top = min(max(0, cy-side/2), max(0, im.height-side))
        bounds = (int(left), int(top), int(left+side), int(top+side))
        selections.append({"category":categories[flags], "sample_id":case, "crop_xyxy":bounds, **row})
        y = 55 + i*365
        draw.text((540, y+16), f"{categories[flags]}  |  {case[:8]}", anchor="mm", font=FONTS[27], fill="black")
        for j, key in enumerate(("reference", *arms)):
            tile = im.crop(bounds).resize((316,316))
            ink = ImageDraw.Draw(tile)
            for coords in row[key]:
                a,b,c,d = coords[:4]
                if c <= bounds[0] or d <= bounds[1] or a >= bounds[2] or b >= bounds[3]:
                    continue
                scale = 316/(bounds[2]-bounds[0])
                xy = [(a-bounds[0])*scale,(b-bounds[1])*scale,(c-bounds[0])*scale,(d-bounds[1])*scale]
                ink.rectangle(xy, outline="#87ff4c" if j == 0 else "#ffbd45", width=4)
                if j:
                    ink.text((max(2,xy[0]), max(2,xy[1]-25)), f"{coords[4]:.2f}", font=FONTS[24],
                             fill="#ffdf80", stroke_width=2, stroke_fill="black")
            canvas.paste(tile,(j*360+22,y+38))
    canvas.save(HERE / "figures/paired_examples.png")
    (HERE / "paired_examples_receipt.json").write_text(json.dumps(selections, indent=2), encoding="utf-8")


def render_curves():
    base = WORK / "kaggle/nwd_artifact_verify_v2/spacing_nwd"
    for metric, label, name in (("metrics/mAP50(B)", "Validation AP50 (%)", "learning_ap50"),
                                ("metrics/recall(B)", "Validation recall (%)", "learning_recall")):
        im = Image.new("RGB", (910,465), "white")
        d = ImageDraw.Draw(im)
        for tick in range(0,81,20):
            y=390-tick*4
            d.line((82,y,872,y),fill="#b3bdc5",width=2)
            d.text((71,y),str(tick),anchor="rm",font=FONTS[24],fill="black")
        for epoch in range(0,61,10):
            d.text((82+epoch*13.1,402),str(epoch),anchor="mt",font=FONTS[24],fill="black")
        d.text((480,438),"Epoch",anchor="mm",font=FONTS[24],fill="black")
        d.text((85,30),label,font=FONTS[27],fill="black")
        for i,(arm,color,title) in enumerate((("ciou_control","#23445e","CIoU"),
                                              ("ciou_nwd","#b04a14","CIoU–NWD"))):
            with (base/f"{arm}_results.csv").open(newline="") as stream:
                rows=list(csv.DictReader(stream))
            assert len(rows)==(36,59)[i]
            d.line([(82+int(r["epoch"])*13.1,390-float(r[metric])*400) for r in rows],fill=color,width=5)
            x=525+i*165
            d.line((x,43,x+38,43),fill=color,width=5)
            d.text((x+45,43),title,anchor="lm",font=FONTS[24],fill="black")
        im.save(HERE / "figures" / f"{name}.png")


if __name__ == "__main__":
    render_pairs()
    render_curves()
