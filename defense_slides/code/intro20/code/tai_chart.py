from pathlib import Path
import csv
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parents[1]/'assets/tai'
rows=list(csv.DictReader((p/'history.csv').open()))
plt.rcParams.update({'font.family':'Calibri','font.size':17,'text.color':'#112F3A','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#8197A5','xtick.color':'#27444A','ytick.color':'#27444A'})
fig,ax=plt.subplots(figsize=(7,3.8),layout='constrained')
for key,c,label in [('train_loss','#006D60','Training loss'),('val_loss','#B65E23','Validation loss')]:
 ax.plot([int(r['epoch']) for r in rows],[float(r[key]) for r in rows],color=c,lw=2.5,marker='o',label=label)
ax.axvline(5,ls='--',color='#8197A5')
ax.set(ylim=(.3,1.3),xlabel='Epoch',xticks=[1,3,5,7,9,11,13])
ax.grid(axis='y',alpha=.3);ax.legend(ncol=2,loc='upper center',frameon=False)
fig.savefig(p/'loss.png',transparent=True,dpi=180)
