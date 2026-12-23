"""Plot the frozen E072 common-interval comparison, without aggregating languages."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache');sys.path.insert(0,str(ROOT))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_positional_inventory import load
out=ROOT/'results/E072/v1';rows=load(out/'evaluation.json');views=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];labels=['Arabic','English','Hebrew','Latin']
selected={(r['view'],r['budget']):r for r in rows if r['selected'] and r['stage']=='evaluation'}
fig,ax=plt.subplots(figsize=(10,4.8),layout='constrained');x=list(range(4));colors=['#7B8794','#2477A8']
for budget,offset,color,label in [(5000,-.17,colors[0],'5,000 proposals'),(50000,.17,colors[1],'50,000 proposals')]:
 values=[100*selected[v,budget]['counts']['correct']/selected[v,budget]['counts']['n'] for v in views];bars=ax.bar([i+offset for i in x],values,width=.30,color=color,label=label);ax.bar_label(bars,labels=[f'{v:.2f}%' for v in values],padding=4,fontsize=9)
values=[100*selected[v,50000]['counts']['correct_key_correct']/selected[v,50000]['counts']['n'] for v in views];ax.scatter(x,values,color='#141B24',marker='D',s=34,label='True key, same word decoder',zorder=4)
ax.set(xticks=x,xticklabels=labels,ylim=(0,100),ylabel='Exactly recovered words (%)',title='More search helps some controls, but does not make decoding reliable')
ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);ax.legend(frameon=False,loc='upper left',fontsize=9);fig.supxlabel('2,000 reserved words per language; the correct language is supplied.',fontsize=10)
for ext in ['png','svg']:
 p=out/f'common_interval_comparison.{ext}';assert not p.exists();fig.savefig(p,dpi=180)
plt.close(fig)
