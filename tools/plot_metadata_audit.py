"""Render E007's support audit; figure is explanatory, not an additional test."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from tools.run_development_models import load
base=ROOT/'results/E007/v1'
views=['ZL|strict-v1','ZL|uncertain-split-v1','ZL|uncertain-join-v1','IT|strict-v1']
sections=list('ABCHPSTZ');labels=['Astron.','Biolog.','Cosmol.','Herbal','Pharma.','Stars','Text','Zodiac']
rows=[(h,l) for h in '12345' for l in 'AB'];rows.insert(8,('4','<missing>'))
fig,axs=plt.subplots(2,2,figsize=(14,11),layout='constrained')
for ax,name in zip(axs.flat,views):
    data=load(base/(name.replace('|','_')+'.json'));idx={(c['H'],c['L'],c['I']):c['folio_groups'] for c in data['cells']}
    values=np.array([[idx[h,l,i] for i in sections] for h,l in rows]);im=ax.imshow(values,cmap='Blues',vmin=0,vmax=20,aspect='auto')
    for y in range(len(rows)):
        for x in range(len(sections)):
            val=values[y,x]
            ax.text(x,y,str(val) if val else '–',ha='center',va='center',fontsize=10,color='white' if val>12 else ('#17334a' if val else '#9da8b0'))
    title=name.replace('|',' / ')
    if name.startswith('IT'):title+=' (all three policies identical)'
    ax.set_title(title,fontsize=12,pad=10);ax.set_xticks(range(8),labels,rotation=35,ha='right',fontsize=10)
    ax.set_yticks(range(len(rows)),[f'Hand {h} · '+('unlabeled' if l=='<missing>' else l) for h,l in rows],fontsize=10)
    ax.set_xticks(np.arange(-.5,8),minor=True);ax.set_yticks(np.arange(-.5,len(rows)),minor=True)
    ax.grid(which='minor',color='white',linewidth=1);ax.tick_params(which='minor',bottom=False,left=False)
fig.suptitle('Few comparable folios remain when hand, Currier category and section are separated\nUnique physical-folio groups per cell • main training partition only',fontsize=16)
fig.supxlabel('Counts across cells are not additive. Full tables retain every zero and missing state.\nNo comparison passes ≥5 exclusive folios per arm in ≥3 folds; shared folios are removed before that gate.',fontsize=11)
fig.savefig(base/'metadata_support.png',dpi=160);fig.savefig(base/'metadata_support.svg')
print('Saved metadata_support.png and .svg')
