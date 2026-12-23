"""E010 scientific figure: every saved generation seed and observed correction."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_development_models import load
base=ROOT/'results/E010/v1';root=load(base/'results.json')
names=['ZL|strict-v1','ZL|uncertain-split-v1','ZL|uncertain-join-v1','IT|strict-v1'];labels=['ZL strict','ZL split','ZL join','IT (all policies)']
colors={'observed':'#216245','M2P':'#235b8a','M2P_LEX':'#8267aa','SU':'#9a9a9a','S1P':'#c56529'}
fig,axs=plt.subplots(1,2,figsize=(12,5.7),layout='constrained',sharey=False)
for ax,rep in zip(axs,['EVA','STA']):
 for i,n in enumerate(names):
  rows=root['views'][n]['summary']
  for j,kind in enumerate(colors):
   selected=[r for r in rows if r['representation']==rep and r['model']==kind];x=i+(j-2)*.14
   values=[r['corrected_mi_bits'] for r in selected]
   if kind=='observed':
    ax.scatter([x],values,marker='*',s=130,color=colors[kind],label=kind if i==0 else None,zorder=4)
    ax.annotate(f'{values[0]:.3f}',(x,values[0]),xytext=(0,9),textcoords='offset points',ha='center',fontsize=9)
   else:
    ax.scatter([x+(k-1)*.025 for k in range(3)],values,color=colors[kind],s=30,alpha=.85,label=kind if i==0 else None)
 ax.axhline(0,color='#333333',ls='--',lw=.8);ax.set_xticks(range(4),labels,rotation=15)
 ax.set_title('Original EVA codepoints' if rep=='EVA' else 'Canonical detailed STA units')
 ax.set_ylabel('MI minus mean within-line reference (bits / boundary)');ax.grid(axis='y',alpha=.2);ax.margins(y=.22)
axs[0].legend(ncol=3,loc='center',fontsize=9)
fig.suptitle('Neighboring token edges: observed versus saved model outputs',fontsize=15)
fig.supxlabel('Dots show all three saved generation seeds, not confidence intervals. Reference: 100 right-edge shuffles within each locus.\nCompare observed and generated values within each panel; alphabets differ between panels.',fontsize=10)
fig.savefig(base/'edge_coupling.png',dpi=160);fig.savefig(base/'edge_coupling.svg');print('Saved E010 figure')
