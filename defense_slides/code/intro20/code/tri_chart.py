from pathlib import Path
import csv
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
p=Path(__file__).resolve().parents[1]/'assets/tri'
plt.rcParams.update({'font.family':'Calibri','font.size':16,'text.color':'#112F3A','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#8197A5','xtick.color':'#27444A','ytick.color':'#27444A'})
for out,files,labels,top in [('crowding',['fixed_640','multi_scale'],['Fixed size','Multi-scale'],1),('spacing',['ciou_control_results','ciou_nwd_results'],['CIoU','CIoU + NWD'],.8)]:
 fig,ax=plt.subplots(figsize=(7,4),layout='constrained')
 for name,c,label in zip(files,['#B65E23','#006D60'],labels):
  rows=list(csv.DictReader((p/(name+'.csv')).open()))
  ax.plot([int(r['epoch']) for r in rows],[float(r['metrics/mAP50(B)']) for r in rows],color=c,lw=2.2,label=label)
 ax.set(ylim=(0,top),xlabel='Epoch',ylabel='Validation AP50')
 ax.grid(axis='y',alpha=.3);ax.yaxis.set_major_formatter(PercentFormatter(1,0));ax.legend(ncol=2,loc='upper center',frameon=False)
 fig.savefig(p/(out+'.png'),transparent=True,dpi=180)
