from pathlib import Path
import csv
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
p=Path(__file__).resolve().parents[1]/'assets/va'
rows=list(csv.DictReader((p/'train.csv').open()))
plt.rcParams.update({'font.family':'Calibri','font.size':16,'text.color':'#112F3A','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#8197A5','xtick.color':'#27444A','ytick.color':'#27444A'})
fig,ax=plt.subplots(figsize=(6.8,3.5),layout='constrained')
for k,c in [('50','#006D60'),('50-95','#B65E23')]:
 ax.plot([int(r['epoch']) for r in rows],[float(r['metrics/mAP'+k+'(B)']) for r in rows],color=c,lw=2.4,label='AP'+k)
ax.set(xlim=(1,80),ylim=(0,1),xlabel='Epoch',xticks=[1,20,40,60,80])
ax.grid(axis='y',alpha=.35);ax.yaxis.set_major_formatter(PercentFormatter(1,0));ax.legend(ncol=2,loc='upper center',frameon=False)
fig.savefig(p/'curve.png',transparent=True,dpi=180)
