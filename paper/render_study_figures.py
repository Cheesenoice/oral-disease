"""Draw illustrative geometry for the Vietnamese presentation guide."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "figures/study"
BLUE, AMBER, INK = "#1e5483", "#a34d20", "#142434"


def label(draw, x, y, message, size=28, bold=False, color=INK):
    font = ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)
    draw.text((x, y), message, font=font, fill=color, anchor="mm")


def iou_diagram():
    image = Image.new("RGB", (1120, 360), "white")
    d = ImageDraw.Draw(image)
    label(d, 560, 34, "Cùng lệch 4 px, box hẹp mất nhiều phần giao hơn", 32, True)
    for x, width in [(103, 16), (715, 8)]:
        unit = 21
        top = 143
        d.rectangle((x, top, x + width*unit, top+95), fill="#c8e1f1", outline=BLUE, width=4)
        d.rectangle((x + width*unit, top, x + (width+4)*unit, top+95), fill="#f6d4bc")
        d.rectangle((x + 4*unit, top, x + (width+4)*unit, top+95), outline=AMBER, width=4)
        center = x + (width+4)*unit/2
        label(d, center, 112, f"Box rộng {width} px", 28, True)
        overlap, union = width-4, width+4
        label(d, center, 275, f"IoU = {overlap}/{union} ≈ {overlap/union:.2f}")
    label(d, 560, 333, "Viền xanh: nhãn gốc     ·     Viền cam: dự đoán", 23)
    image.save(OUT / "iou_gap_geometry.png")


def crop_diagram():
    image = Image.new("RGB", (1120, 435), "white")
    d = ImageDraw.Draw(image)
    for i, title in enumerate(("1. Ảnh đầu vào", "2. Cắt quanh khe", "3. Đặt vào nền đen")):
        label(d, 200+360*i, 38, title, 28, True)
    source = (80, 83, 320, 323)
    d.rectangle(source, fill="#e1ebf4", outline=BLUE, width=4)
    d.rectangle((171, 111, 291, 231), fill="#a8c7e0", outline=BLUE, width=3)
    d.rectangle((224, 151, 238, 191), outline=AMBER, width=4)
    d.rectangle((500, 143, 620, 263), fill="#a8c7e0", outline=BLUE, width=3)
    d.rectangle((553, 183, 567, 223), outline=AMBER, width=4)
    d.rectangle((800, 83, 1040, 323), fill="#252c37")
    d.rectangle((860, 143, 980, 263), fill="#a8c7e0")
    d.rectangle((913, 183, 927, 223), outline=AMBER, width=4)
    for a,b in ((340,455),(665,780)):
        d.line((a,203,b,203),fill=INK,width=4)
        d.polygon(((b-13,195),(b-13,211),(b,203)),fill=INK)
    for i,text in enumerate(("640 × 640", "320 × 320", "640 × 640")):
        label(d, 200+360*i, 349, text, 25)
    label(d, 560, 401, "Box dời vị trí theo phần ảnh được cắt, giữ nguyên rộng và cao theo pixel.", 25)
    image.save(OUT / "train_context_crop.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    iou_diagram()
    crop_diagram()
