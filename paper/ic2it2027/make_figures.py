"""Create the anonymous submission figures from archived annotations and histories."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

here = Path(__file__).resolve().parent
work = here.parents[1] / ".venv/work/kaggle"
out = here / "figures"
plt.rcParams.update({"font.size":9, "pdf.fonttype":42})
boxes = pd.read_csv(work/"spacing_data_audit/audit_outputs/box_geometry_manifest.csv")
fig, ax = plt.subplots(figsize=(5.15,2.05))
for split, color in [("train","#176858"),("valid","#ae4926")]:
    w=np.sort(boxes.loc[(boxes.split==split)&(boxes.class_id==0),"width_norm"].to_numpy()*640)
    ax.step(w, np.arange(1,len(w)+1)/len(w),where="post",color=color,label=f"{split} ({len(w):,} boxes)")
    ax.plot(np.median(w),.5,"o",color=color)
ax.set(xscale="log",xlabel="Annotated gap width at 640-pixel input (pixels, log scale)",ylabel="Fraction of boxes")
ax.grid(alpha=.2); ax.legend(loc="lower right")
fig.tight_layout(); fig.savefig(out/"widths.pdf"); plt.close(fig)

fig, axs=plt.subplots(1,2,figsize=(5.3,2.12),sharex=True)
for arm,color,name in [("ciou_control","#176858","CIoU"),("ciou_nwd","#ae4926","Hybrid")]:
    df=pd.read_csv(work/f"nwd_artifact_verify_v2/spacing_nwd/{arm}_results.csv")
    for ax,col,label in zip(axs,["metrics/mAP50(B)","metrics/recall(B)"],["AP50 (%)","Recall (%)"]):
        ax.plot(df.epoch,100*df[col],label=name,color=color)
        ax.set(xlabel="Epoch",ylabel=label);ax.grid(alpha=.2)
for ax in axs:ax.axvline(36,ls=":",color="0.4")
axs[0].legend(fontsize=8); fig.tight_layout();fig.savefig(out/"histories.pdf");plt.close(fig)

fig,ax=plt.subplots(figsize=(5.35,2.45));ax.set(xlim=(0,10),ylim=(0,4));ax.axis("off")
def box(x,y,w,h,t,color):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.05",edgecolor=color,facecolor="#f6f8fa"))
    ax.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=8)
def edge(a,b):ax.annotate("",xy=b,xytext=a,arrowprops={"arrowstyle":"->","color":"#405663"})
for x,w,t in [(0.1,1.5,"RGB image\n640 input"),(2.1,2.5,"YOLO26s backbone\nand feature fusion"),(5.2,2.2,"Detection head\nbox + class score"),(8.1,1.7,"Candidate\ngap boxes")]:box(x,2.55,w,.85,t,"#176858")
for a,b in [(1.65,2.05),(4.65,5.16),(7.45,8.05)]:edge((a,2.98),(b,2.98))
box(.2,.45,2.8,.9,"Anatomy initialization\n468 compatible tensors","#526878");edge((1.8,1.42),(3.4,2.5))
box(3.8,.45,2.15,.9,"Matched target boxes\nand class scores","#526878")
box(6.65,.45,3.0,.9,"Training-only loss\nCIoU or CIoU + NWD","#ae4926")
edge((5.99,.9),(6.6,.9));edge((6.45,2.5),(7.65,1.42))
fig.tight_layout(pad=.15);fig.savefig(out/"detector.pdf",bbox_inches="tight",pad_inches=.02);plt.close(fig)

# Translate two equal boxes horizontally. Vertical and size terms cancel.
offset = np.linspace(0, 16, 161)
fig, axes = plt.subplots(1, 2, figsize=(5.35, 1.85), sharey=True)
for width, color in [(8, "#ae4926"), (16, "#176858"), (32, "#4a5479")]:
    overlap = np.maximum(width - offset, 0)
    axes[0].plot(offset, overlap / (2 * width - overlap), color=color, label=f"{width} px")
axes[0].axhline(.5, color="0.5", linestyle=":", linewidth=1)
axes[0].set_ylabel("IoU")
axes[0].legend(fontsize=7, ncol=3, handlelength=.8, columnspacing=.6)
axes[1].plot(offset, np.exp(-np.sqrt(offset**2 + 1e-9)/17.7878), color="#176858")
axes[1].set_ylabel("NWD similarity")
for ax in axes:
    ax.set(xlabel="Horizontal shift (pixels)", ylim=(0, 1.04), xticks=[0, 4, 8, 12, 16])
    ax.grid(alpha=.18)
fig.tight_layout()
fig.savefig(out/"displacement.pdf")
plt.close(fig)
