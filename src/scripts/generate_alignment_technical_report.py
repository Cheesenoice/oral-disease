"""Generate teaching figures for the orthodontic-label technical report.

Only source validation/valid examples and collected validation outputs are
read. No training, test evaluation, or annotation changes are performed.
"""
from __future__ import annotations

import csv
import zipfile
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
import numpy as np
from PIL import Image, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/reports/alignment/technical_walkthrough/figures"
DEMO = ROOT / "data/demo_images"
OUT.mkdir(parents=True, exist_ok=True)
BG, INK, MUTED = "#F5F7F2", "#203631", "#66766D"
GREEN, TEAL, ORANGE, RED, PURPLE = "#227656", "#2A8990", "#D18B3C", "#B75B53", "#7865A3"
plt.rcParams.update({"font.family": "DejaVu Sans"})

def canvas(title, subtitle=""):
    fig, ax = plt.subplots(figsize=(13, 7.2), facecolor=BG)
    ax.set_facecolor(BG); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(.04, .95, title, va="top", fontsize=22, weight="bold", color=INK)
    if subtitle: ax.text(.04, .87, subtitle, va="top", fontsize=11, color=MUTED)
    return fig, ax

def card(ax, x, y, w, h, title, body, color=GREEN, face="white", fs=11):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=.012,rounding_size=.018",
                                linewidth=1.5, edgecolor=color, facecolor=face))
    ax.text(x+.018, y+h-.035, title, va="top", fontsize=fs, weight="bold", color=INK)
    if body: ax.text(x+.018, y+h-.085, body, va="top", fontsize=fs-1, color=MUTED, linespacing=1.4)

def arrow(ax, start, end, color=GREEN):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=14, linewidth=1.5, color=color))

def save(fig, filename):
    fig.savefig(OUT / filename, dpi=165, bbox_inches="tight", facecolor=BG)
    plt.close(fig)

def overview():
    fig, ax = canvas("Bài toán chỉnh nha nhìn thấy trên ảnh", "Phân nhánh theo nhãn nguồn; không gộp thuật ngữ gần nghĩa thành một class.")
    card(ax,.04,.49,.22,.23,"Ảnh trong miệng","Góc nhìn, ánh sáng và mức\nnhìn thấy ảnh hưởng đến nhãn.",TEAL)
    arrow(ax,(.27,.60),(.37,.60))
    card(ax,.38,.61,.26,.22,"A · Răng chen chúc","Nguồn chính: GigiKita\nMột class nguồn: crowded\n5,516 train / 1,357 validation",GREEN,"#EFF7EF")
    card(ax,.38,.30,.26,.22,"B · Khe / khoảng thưa","Nguồn có class khác nhau:\ndiastema, spacing, gap_or_spacing.",ORANGE,"#FBF4E9")
    arrow(ax,(.65,.70),(.77,.70),GREEN); arrow(ax,(.65,.40),(.77,.40),ORANGE)
    card(ax,.78,.59,.19,.22,"Detector","Box + class\n+ confidence",PURPLE)
    card(ax,.78,.29,.19,.22,"Bằng chứng","AP validation\nkhác nguồn thì không\ngộp thành một điểm.",RED,"#FBF0EE")
    ax.text(.04,.13,"Câu hỏi: model có định vị đúng vùng theo annotation của từng nguồn không?",fontsize=13,weight="bold",color=INK)
    save(fig,"01_project_map.png")

def concepts():
    fig, axes = plt.subplots(3,1,figsize=(13,8.5),facecolor=BG)
    specs=[
        ("A · Răng chen chúc","Răng chồng lấn, xoay hoặc lệch trong cung. Đây là phenotype rộng; box nguồn không phải lúc nào cũng theo cùng một quy tắc.",GREEN,"crowding"),
        ("B · Midline diastema","Khe giữa hai răng cửa giữa hàm trên. Đây là một dạng khe cụ thể, không phải mọi khoảng thưa.",ORANGE,"diastema"),
        ("C · Spacing","Khoảng không tiếp xúc giữa răng nói chung. Paper định nghĩa riêng và loại midline diastema khỏi lớp này.",PURPLE,"spacing"),
    ]
    for ax,(title,note,color,kind) in zip(axes,specs):
        ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis("off");ax.set_facecolor("white")
        ax.add_patch(FancyBboxPatch((.015,.08),.97,.82,boxstyle="round,pad=.008,rounding_size=.02",facecolor="white",edgecolor="#DDE5DD"))
        ax.text(.04,.77,title,fontsize=15,weight="bold",color=INK)
        ax.text(.04,.47,note,fontsize=10.5,color=MUTED,wrap=True,va="center")
        centers=np.array([.65,.71,.77,.83,.89]); widths=np.array([.05]*5)
        if kind=="crowding": centers=np.array([.65,.70,.755,.79,.865])
        if kind=="diastema": centers=np.array([.66,.73,.83,.90]); widths=np.array([.055]*4)
        if kind=="spacing": centers=np.array([.64,.71,.80,.88,.94]); widths=np.array([.047]*5)
        for x,w in zip(centers,widths):
            ax.add_patch(FancyBboxPatch((x-w/2,.24),w,.49,boxstyle="round,pad=.002,rounding_size=.018",facecolor="#FFFDF8",edgecolor="#A8AAA0",linewidth=1.2))
        if kind=="crowding": x0,x1,label=.62,.91,"box vùng răng chen chúc"
        elif kind=="diastema": x0,x1,label=.70,.82,"box khe giữa"
        else: x0,x1,label=.67,.85,"box spacing theo nhãn"
        ax.add_patch(Rectangle((x0,.20),x1-x0,.58,fill=False,edgecolor=color,linewidth=2.5))
        ax.text((x0+x1)/2,.13,label,ha="center",fontsize=9,color=color)
    fig.suptitle("Ba khái niệm gần nhau nhưng không đồng nghĩa",x=.04,ha="left",y=.99,fontsize=21,weight="bold",color=INK)
    fig.text(.04,.005,"Sơ đồ răng là hình vẽ tổng hợp để học khái niệm, không phải ảnh bệnh nhân hay ground truth mới.",fontsize=9,color=MUTED)
    fig.tight_layout(rect=(0,.035,1,.96),h_pad=.5);save(fig,"02_label_concepts.png")

def sources():
    fig,ax=canvas("Mỗi nguồn có label và độ hỗ trợ khác nhau","Chỉ cộng số liệu trong cùng nguồn / cùng split; không trộn boxes để tạo metric chung.")
    rows=[
        ("GigiKita → crowded","5,559/1,584 source → 5,516/1,357 sau grouping",GREEN),
        ("OCCLSAL → diastema + source crowded","Validation: 6 diastema + 36 crowding boxes",ORANGE),
        ("Dental App v8 → diastema / spacing","117/30 images; valid có 2 diastema + 5 spacing boxes",PURPLE),
        ("Visible alignment → gap / malposition","15,034 train views / 477 valid; nhãn rộng, có ảnh tăng cường",TEAL),
        ("FIPDZ → crowded","801/147 train/valid; near-duplicate với GigiKita, không gộp",RED),
    ]
    y=.69
    for title,body,color in rows:
        card(ax,.05,y,.90,.14,title,body,color,fs=9.7);y-=.145
    ax.text(.05,.025,"Validation box là support nhãn, không đồng nghĩa số người độc lập. Nguồn: audit notebook 16.20 và các báo cáo run.",fontsize=9,color=MUTED)
    save(fig,"03_source_audit.png")

def parse_yolo(text,width,height,target=None):
    boxes=[]
    for line in text.splitlines():
        p=line.split()
        if len(p)<5: continue
        cid=int(float(p[0]))
        if target is not None and cid!=target: continue
        vals=list(map(float,p[1:]))
        if len(vals)==4:
            xc,yc,bw,bh=vals
            box=((xc-bw/2)*width,(yc-bh/2)*height,(xc+bw/2)*width,(yc+bh/2)*height)
        else:
            xs,ys=vals[0::2],vals[1::2]
            if len(xs)<3: continue
            box=(min(xs)*width,min(ys)*height,max(xs)*width,max(ys)*height)
        boxes.append(box)
    return boxes

def get_source_label(filename):
    with (DEMO/"demo_manifest.csv").open(encoding="utf-8-sig",newline="") as f:
        rows={r["filename"]:r for r in csv.DictReader(f)}
    source=rows[filename]["source"]
    if "::" in source:
        archive,rest=source.split("::",1);member=rest.split(" (",1)[0]
        label=member.replace("/images/","/labels/").rsplit(".",1)[0]+".txt"
        with zipfile.ZipFile(ROOT/archive) as z:return z.read(label).decode("utf-8",errors="replace")
    relative=Path(source.split(": ",1)[1])
    label=ROOT/relative.parent.parent/"labels"/(relative.stem+".txt")
    return label.read_text(encoding="utf-8",errors="replace")

def annotation_examples():
    specs=[("04_crowding.jpg","crowded · GigiKita",0),("05_gap_or_spacing.jpg","gap_or_spacing",0),("07_midline_diastema.jpg","diastema · Dental App",3)]
    fig,axes=plt.subplots(2,3,figsize=(15,8.4),facecolor=BG)
    for col,(filename,title,cid) in enumerate(specs):
        image=Image.open(DEMO/"images"/filename).convert("RGB")
        boxes=parse_yolo(get_source_label(filename),image.width,image.height,cid)
        union=(min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes))
        pad_x=max(12,(union[2]-union[0])*.35);pad_y=max(12,(union[3]-union[1])*.35)
        crop_box=(max(0,int(union[0]-pad_x)),max(0,int(union[1]-pad_y)),min(image.width,int(union[2]+pad_x)),min(image.height,int(union[3]+pad_y)))
        cropped=image.crop(crop_box)
        crop_boxes=[(max(0,b[0]-crop_box[0]),max(0,b[1]-crop_box[1]),min(cropped.width,b[2]-crop_box[0]),min(cropped.height,b[3]-crop_box[1])) for b in boxes]
        axes[0,col].imshow(cropped);axes[0,col].set_title("Ảnh crop quanh box\n"+title,fontsize=10.5,weight="bold",color=INK)
        axes[1,col].imshow(image)
        axes[1,col].cla();axes[1,col].imshow(cropped)
        for b in crop_boxes[:8]:
            axes[1,col].add_patch(Rectangle((b[0],b[1]),b[2]-b[0],b[3]-b[1],fill=False,edgecolor=ORANGE,linewidth=max(1.5,image.width/550)))
        axes[1,col].set_title(f"Annotation nguồn · {len(boxes)} box",fontsize=10,color=GREEN)
        axes[0,col].axis("off");axes[1,col].axis("off")
    fig.suptitle("Ảnh thật từ validation/valid: object detection phải trả box",x=.035,ha="left",fontsize=21,weight="bold",color=INK)
    fig.text(.035,.012,"Ảnh được crop cục bộ quanh vùng box để giảm phần mặt không liên quan; box được dịch theo crop, nhãn nguồn giữ nguyên.",fontsize=9.5,color=MUTED)
    fig.tight_layout(rect=(0,.035,1,.94),h_pad=.4);save(fig,"04_real_annotation_boxes.png")

def box_geometry():
    fig,ax=canvas("YOLO lưu vị trí box bằng tọa độ chuẩn hóa","Nội dung annotation vẫn là box; chỉ chuyển pixel sang tỷ lệ theo kích thước ảnh.")
    card(ax,.05,.59,.24,.21,"Ảnh W × H","Box pixel: (x1,y1,x2,y2)\nVí dụ: (240,140,510,430)",TEAL)
    arrow(ax,(.30,.70),(.40,.70));card(ax,.41,.59,.25,.21,"Chuẩn hóa","xc=(x1+x2)/2W; yc=(y1+y2)/2H\nw=(x2−x1)/W; h=(y2−y1)/H",GREEN,"#EFF7EF",10)
    arrow(ax,(.67,.70),(.77,.70));card(ax,.78,.59,.18,.21,"Một dòng YOLO","class_id xc yc w h\n0 0.47 0.50 0.34 0.40",ORANGE,"#FBF4E9",10)
    ax.add_patch(Rectangle((.12,.15),.36,.30,facecolor="white",edgecolor=INK,linewidth=1.5))
    ax.plot([.12,.48],[.30,.30],color="#AEBBB0",lw=.8);ax.plot([.30,.30],[.15,.45],color="#AEBBB0",lw=.8)
    ax.add_patch(Rectangle((.205,.20),.16,.19,facecolor="#F4BD6A55",edgecolor=ORANGE,linewidth=2.5))
    ax.text(.30,.10,"Ảnh + box nguồn",ha="center",fontsize=10,color=MUTED)
    ax.text(.60,.30,"→",ha="center",fontsize=26,color=GREEN)
    ax.text(.79,.31,"Tọa độ 0…1\ndùng được ở nhiều\nkích thước ảnh",ha="center",va="center",fontsize=13,weight="bold",color=INK)
    ax.text(.05,.035,"Nếu lật / scale / letterbox ảnh, box phải đi theo cùng phép biến đổi.",fontsize=10,weight="bold",color=RED)
    save(fig,"05_yolo_box_encoding.png")

def preprocessing():
    source=Image.open(DEMO/"images/04_crowding.jpg").convert("RGB")
    side=640;scale=min(side/source.width,side/source.height);rw,rh=round(source.width*scale),round(source.height*scale)
    px,py=(side-rw)//2,(side-rh)//2
    resized=source.resize((rw,rh),Image.Resampling.BILINEAR);letterbox=Image.new("RGB",(side,side),(114,114,114));letterbox.paste(resized,(px,py))
    fig,axes=plt.subplots(1,3,figsize=(15,5.6),facecolor=BG)
    axes[0].imshow(source);axes[0].set_title(f"1 · JPG RGB\n{source.width} × {source.height}",weight="bold",color=INK)
    axes[1].imshow(letterbox);axes[1].set_title("2 · Letterbox 640 × 640\ngiữ tỉ lệ, padding xám",weight="bold",color=INK)
    axes[2].imshow(np.asarray(letterbox).astype(np.float32)/255);axes[2].set_title("3 · Tensor RGB\npixel 0…255 → 0…1",weight="bold",color=INK)
    for a in axes:a.axis("off")
    fig.suptitle("Tiền xử lý lúc detector nhận ảnh",x=.035,ha="left",fontsize=21,weight="bold",color=INK)
    fig.text(.035,.025,"Ultralytics tự resize/letterbox. Không kéo méo ảnh; box phải dùng cùng phép đổi tọa độ. Hình là minh họa pipeline.",fontsize=9.5,color=MUTED)
    fig.tight_layout(rect=(0,.06,1,.91));save(fig,"06_image_preprocessing.png")

def augmentation():
    image=Image.open(DEMO/"images/04_crowding.jpg").convert("RGB")
    boxes=parse_yolo(get_source_label("04_crowding.jpg"),image.width,image.height,0)
    variants=[image,ImageOps.mirror(image),ImageEnhance.Brightness(image).enhance(1.2)]
    titles=["Nguồn validation","Lật ngang: box đảo vị trí","Tăng sáng minh họa"]
    fig,axes=plt.subplots(1,3,figsize=(15,5.5),facecolor=BG)
    for i,(ax,im,title) in enumerate(zip(axes,variants,titles)):
        ax.imshow(im)
        for x1,y1,x2,y2 in boxes[:6]:
            if i==1:x1,x2=image.width-x2,image.width-x1
            ax.add_patch(Rectangle((x1,y1),x2-x1,y2-y1,fill=False,edgecolor=ORANGE,linewidth=max(1.5,image.width/600)))
        ax.set_title(title,fontsize=11,weight="bold",color=INK);ax.axis("off")
    fig.suptitle("Augmentation: box luôn phải đi theo ảnh",x=.035,ha="left",fontsize=21,weight="bold",color=INK)
    fig.text(.035,.025,"Hình flip/brightness là minh họa. Recipe 16.23: hsv_h=.005, hsv_s=.25, hsv_v=.15, mosaic=.5, close_mosaic=5; validation không augment.",fontsize=9.2,color=MUTED)
    fig.tight_layout(rect=(0,.06,1,.91));save(fig,"07_augmentation_and_boxes.png")

def dedupe_split():
    fig,ax=canvas("Audit chống trùng trước khi chia tập","Nhánh crowding GigiKita được chuẩn hóa từ train/valid nguồn; test không được mở.")
    steps=[(.04,"1 · Chọn GigiKita","Không gộp FIPDZ\nhoặc Dental App",TEAL),(.235,"2 · Lọc class","crowded → ID 0\nchỉ một class",GREEN),(.43,"3 · Nhóm gần trùng","pHash / ORB\nreview candidate",PURPLE),(.625,"4 · Quarantine","265 dư bỏ\n5 nhóm conflict",ORANGE),(.82,"5 · Khóa split","5,516 / 1,357\n0 group overlap",RED)]
    for x,title,body,color in steps:card(ax,x,.50,.15,.22,title,body,color,fs=9.8)
    for i in range(4):arrow(ax,(steps[i][0]+.155,.61),(steps[i+1][0]-.01,.61),MUTED)
    card(ax,.08,.16,.36,.20,"Train","2,224 ảnh positive\n4,165 boxes",GREEN,"#EFF7EF")
    card(ax,.55,.16,.36,.20,"Validation","571 ảnh positive\n1,093 boxes · test chưa mở",RED,"#FBF0EE")
    ax.text(.05,.05,"Không có box chỉ nghĩa là nguồn không gán crowded; không chứng minh răng bình thường.",fontsize=10,weight="bold",color=INK)
    save(fig,"08_dedup_split.png")

def model_design():
    fig,ax=canvas("Baseline là pretrained YOLO11n rồi fine-tune","Một pass qua detector đưa ra box + class + confidence cho mỗi vùng được phát hiện.")
    cards=[(.04,"Input","RGB, letterbox\n640 × 640",TEAL),(.28,"Backbone","Trích đặc trưng\nCOCO pretrained",PURPLE),(.56,"Neck","Trộn đặc trưng\nnhiều độ phân giải",TEAL),(.80,"Detection head","tọa độ box\nclass, confidence",ORANGE)]
    for x,title,body,color in cards:card(ax,x,.51,.17,.24,title,body,color)
    for x in [.215,.495,.735]:arrow(ax,(x,.63),(x+.055,.63))
    card(ax,.11,.16,.31,.19,"Baseline","YOLO11n · 640 px\nít tham số hơn",GREEN,"#EFF7EF")
    card(ax,.57,.16,.31,.19,"Ablation","YOLO11s = capacity lớn hơn\n960 px = ảnh đầu vào lớn hơn",RED,"#FBF0EE")
    ax.text(.05,.055,"Không thêm attention, loss mới hay classifier riêng. Đây là so sánh model size / resolution / data protocol.",fontsize=10,weight="bold",color=INK)
    save(fig,"09_model_design.png")

def timeline():
    fig,ax=canvas("Ba đường thực nghiệm, ba câu hỏi riêng","Không ghép metric từ các dataset và định nghĩa box khác nhau.")
    tracks=[
        ("OCCLSAL\n2 class nguồn",["YOLO11n\n640 baseline","YOLO11s\n640 compare","YOLO11n\n960 + batch change"],"960 đổi batch nên không tách riêng tác động resolution.",ORANGE),
        ("Visible alignment\n2 nhãn rộng",["YOLO11n\n640 baseline","YOLO11s\n640 compare","Cross-view\nchưa có kết quả"],"Class: gap_or_spacing / malposition_present.",TEAL),
        ("GigiKita\ncrowded 1 class",["YOLO11s\n640 cũ","YOLO11s\n960 candidate","YOLO11s\n640 matched"],"Cặp matched 640/960 dùng cùng lịch học.",GREEN),
    ]
    y=.70
    for name,labels,note,color in tracks:
        ax.text(.05,y+.055,name,fontsize=10.5,weight="bold",color=INK,va="center")
        for i,label in enumerate(labels):
            x=.30+i*.23;card(ax,x,y-.025,.19,.15,label,"",color,fs=9.2)
            if i<2:arrow(ax,(x+.195,y+.045),(x+.225,y+.045),color)
        ax.text(.30,y-.095,note,fontsize=8.7,color=MUTED);y-=.25
    ax.text(.05,.04,"Notebook IDs: 16.3–16.6 OCCLSAL; 16.17–16.20 visible/source audit; 16.21–16.23 focused crowding.",fontsize=9.5,color=MUTED)
    save(fig,"10_experiment_timeline.png")

def results():
    fig,axes=plt.subplots(1,3,figsize=(16,6.5),facecolor=BG)
    panels=[
        ("OCCLSAL · overall validation",["Y11n 640","Y11s 640","Y11n 960"],[70.01,66.69,56.60],[32.89,33.73,33.54],"Per-class AP50: diastema 83.0 / 69.9 / 61.0; crowding 57.0 / 63.5 / 52.2. Diastema support: 6 boxes."),
        ("Visible alignment · broad labels",["Y11n","Y11s"],[41.30,44.09],[18.31,20.85],"Δ +2.80 pp mAP50 and +2.54 pp mAP50-95; values from saved epoch rows."),
        ("GigiKita · matched resolution",["Y11s 960","Y11s 640"],[65.95,66.63],[30.69,30.70],"Training 1.536 h vs 0.761 h. mAP tied; no phone inference speed measured."),
    ]
    for ax,(title,names,ap50,ap95,note) in zip(axes,panels):
        xx=np.arange(len(names));w=.34
        ax.bar(xx-w/2,ap50,w,color=GREEN,label="mAP50");ax.bar(xx+w/2,ap95,w,color=ORANGE,label="mAP50-95")
        for x,v in zip(xx-w/2,ap50):ax.text(x,v+1,f"{v:.1f}",ha="center",fontsize=8,color=INK)
        for x,v in zip(xx+w/2,ap95):ax.text(x,v+1,f"{v:.1f}",ha="center",fontsize=8,color=INK)
        ax.set_title(title,loc="left",fontsize=11.5,weight="bold",color=INK);ax.set_ylim(0,82);ax.set_xticks(xx,names);ax.set_ylabel("Validation (%)");ax.grid(axis="y",alpha=.17);ax.spines[["top","right","left"]].set_visible(False);ax.legend(frameon=False,fontsize=8)
        ax.text(.02,-.25,note,transform=ax.transAxes,fontsize=8,color=MUTED,va="top",wrap=True)
    fig.suptitle("Kết quả: đọc từng track, không xếp chung",x=.03,ha="left",fontsize=21,weight="bold",color=INK)
    fig.text(.03,.015,"Mỗi số là validation của task riêng; nguồn ảnh, view, support và split khác nhau.",fontsize=9.5,color=RED,weight="bold")
    fig.tight_layout(rect=(0,.09,1,.89),w_pad=2);save(fig,"11_validation_results.png")

def predictions():
    paths=[
        ("Crowding · source validation labels",ROOT/"data/runs/alignment_gigikita_crowding_640_matched_v1/val_batch0_labels.jpg"),
        ("Crowding · YOLO11s 640 predictions",ROOT/"data/runs/alignment_gigikita_crowding_640_matched_v1/val_batch0_pred.jpg"),
        ("Diastema + source crowding · OCCLSAL",ROOT/"data/runs/alignment_occlusal_v1/runs/occlusal_yolo11n/val_batch0_pred.jpg"),
    ]
    fig,axes=plt.subplots(1,3,figsize=(16,7),facecolor=BG)
    for ax,(title,path) in zip(axes,paths):
        if path.exists():
            source=Image.open(path).convert("RGB")
            # Ultralytics validation mosaics are 4x4 here. Crop each tile to
            # the oral field before publishing the teaching figure so full
            # face context is not reproduced in the report.
            tile_w,tile_h=source.width//4,source.height//4
            safe=Image.new("RGB",(tile_w*4,tile_h*4),(245,247,242))
            for row in range(4):
                for col in range(4):
                    tile=source.crop((col*tile_w,row*tile_h,(col+1)*tile_w,(row+1)*tile_h))
                    oral=tile.crop((int(tile_w*.08),int(tile_h*.22),int(tile_w*.92),int(tile_h*.86)))
                    oral.thumbnail((tile_w,tile_h),Image.Resampling.LANCZOS)
                    x=col*tile_w+(tile_w-oral.width)//2;y=row*tile_h+(tile_h-oral.height)//2
                    safe.paste(oral,(x,y))
            ax.imshow(safe);ax.set_title(title,loc="left",fontsize=12,weight="bold",color=INK)
        else:ax.text(.5,.5,f"Collected image unavailable: {path.name}",ha="center")
        ax.axis("off")
    fig.suptitle("Prediction mosaics lưu từ các run Kaggle",x=.03,ha="left",fontsize=21,weight="bold",color=INK)
    fig.text(.03,.015,"Các tile được crop quanh vùng miệng từ validation mosaic; chỉ minh họa định tính, metric tính trên toàn bộ validation.",fontsize=9.5,color=MUTED)
    fig.tight_layout(rect=(0,.04,1,.94),w_pad=.8);save(fig,"12_saved_predictions.png")

def metrics():
    fig,axes=plt.subplots(1,2,figsize=(13,5.8),facecolor=BG)
    ax=axes[0];ax.set_xlim(0,10);ax.set_ylim(0,7);ax.set_aspect("equal");ax.set_facecolor("white")
    ax.add_patch(Rectangle((2,2),4.4,3.3,facecolor="#27795835",edgecolor=GREEN,linewidth=2.8,label="Ground truth"))
    ax.add_patch(Rectangle((3.1,1.6),4.3,3.2,facecolor="#DC963C40",edgecolor=ORANGE,linewidth=2.8,label="Prediction"))
    ax.grid(alpha=.1);ax.legend(frameon=False,loc="upper left");ax.set_title("IoU = vùng giao / vùng hợp",loc="left",fontsize=14,weight="bold",color=INK)
    ax.text(5,.65,"mAP50: match nếu IoU ≥ 0.50\nmAP50-95: trung bình nhiều ngưỡng 0.50…0.95",ha="center",fontsize=9.5,color=MUTED)
    ax=axes[1];ax.set_facecolor("white");r=np.linspace(0,1,100);p=1-.35*r-.15*r**3
    ax.plot(r,p,color=GREEN,lw=3);ax.fill_between(r,p,alpha=.15,color=GREEN);ax.set_xlim(0,1);ax.set_ylim(0,1.05);ax.set_xlabel("Recall");ax.set_ylabel("Precision");ax.grid(alpha=.18)
    ax.set_title("AP = diện tích dưới PR curve",loc="left",fontsize=14,weight="bold",color=INK)
    ax.text(.5,-.2,"mAP trung bình AP của các class trong cùng task.",transform=ax.transAxes,ha="center",fontsize=9.5,color=MUTED)
    fig.suptitle("Hiểu metric detector",x=.04,ha="left",fontsize=21,weight="bold",color=INK)
    fig.text(.04,.025,"Confidence không phải xác suất bệnh. Accuracy/F1 phân loại ảnh không thay cho mAP detection.",fontsize=9.5,color=RED,weight="bold")
    fig.tight_layout(rect=(0,.06,1,.90),w_pad=2);save(fig,"13_metrics_explained.png")

def conclusion():
    fig,ax=canvas("Kết luận: có baseline, chưa có nhãn chỉnh nha đủ sạch để gộp","Kết quả là source-validation evidence, chưa phải hiệu năng lâm sàng hay ảnh điện thoại.")
    card(ax,.05,.56,.42,.25,"Đã có bằng chứng","Crowding YOLO11s 640: 66.63 / 30.70\n640 và 960: mAP gần bằng nhau\nManifest chống trùng; test chưa mở",GREEN,"#EFF7EF",10)
    card(ax,.53,.56,.42,.25,"Còn yếu / khác nghĩa","Diastema: 6 validation boxes OCCLSAL\nSpacing: chỉ 5 validation boxes Dental App\nGap/malposition: metric thấp, label rộng",RED,"#FBF0EE",10)
    card(ax,.05,.19,.42,.24,"Cải tiến đã thử","YOLO11n sang YOLO11s\n640 sang 960 pixel\nDuplicate-group split\nKhông thêm kiến trúc/loss mới",ORANGE,"#FBF4E9",10)
    card(ax,.53,.19,.42,.24,"Việc tiếp theo hợp lý","Định nghĩa riêng từng nhãn\nBổ sung view và ảnh negative đã review\nGroup split theo người/ảnh\nThêm seed, test đúng góc",PURPLE,face="white",fs=10)
    ax.text(.05,.07,"Cách nói: “Chúng em có source-label baseline tái lập được; bước cần làm tiếp là chuẩn hóa annotation và thu validation đúng góc.”",fontsize=10,weight="bold",color=INK)
    save(fig,"14_conclusion_and_gaps.png")

def main():
    builders=[overview,concepts,sources,annotation_examples,box_geometry,preprocessing,augmentation,dedupe_split,model_design,timeline,results,predictions,metrics,conclusion]
    for build in builders:build()
    print(f"Generated {len(builders)} figures in {OUT}")
    for path in sorted(OUT.glob("*.png")):print(path.name,path.stat().st_size)

if __name__=="__main__":main()

