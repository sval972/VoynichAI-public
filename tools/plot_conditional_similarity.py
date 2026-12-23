"""Plot E022 conditional residuals; ranges are reference spreads, not CIs."""
import os,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R));os.environ['MPLCONFIGDIR']=str(R/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_development_models import load
r=load('results/E022/v2/results.json');names=[s+'|'+u for s in ['IT|strict-v1','ZL|strict-v1','ZL|uncertain-join-v1','ZL|uncertain-split-v1'] for u in ['EVA','STA']]
labels=[n.replace('|strict-v1',' strict').replace('|uncertain-join-v1',' joined').replace('|uncertain-split-v1',' split').replace('|',' / ') for n in names]
fig,axes=plt.subplots(1,2,figsize=(13,6.6),sharey=True)
for ax,scope,title in zip(axes,['FOLIO','LOCUS'],['Donors within physical folio','Donors within source locus']):
 ax.axvline(0,color='#8b959c',lw=1)
 for y,name in enumerate(names):
  row=r['configurations'][name]['scopes'][scope]
  if not row['scored']:ax.text(0,y,'Support gate failed',fontsize=9);continue
  s=row['summary']['equal_group'];near=s['near'];value=100*near['residual'];lo=100*(near['observed']-near['reference_max']);hi=100*(near['observed']-near['reference_min'])
  ax.plot([lo,hi],[y,y],color='#287a91',lw=2,alpha=.65);ax.scatter([value],[y],color='#155b75',s=45,zorder=3,label='Near: distance <= 1' if y==0 else None);ax.scatter([100*s['equal']['residual']],[y+.13],color='#b35439',marker='^',s=35,zorder=3,label='Exact repetition component' if y==0 else None)
 ax.set_title(title,fontsize=12);ax.set_xlabel('Observed minus reference mean (percentage points)');ax.grid(axis='x',alpha=.16);ax.spines[['top','right']].set_visible(False)
axes[0].set_yticks(range(len(names)),labels);axes[0].invert_yaxis();lo=min(ax.get_xlim()[0] for ax in axes);hi=max(ax.get_xlim()[1] for ax in axes)
for ax in axes:ax.set_xlim(lo,hi)
fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.5,.105),ncol=2,fontsize=9)
fig.suptitle('Does neighboring similarity remain when edges and lengths stay fixed?',fontsize=14,y=.99)
fig.text(.02,.035,'Points: equal-folio means. Lines: observed minus full 199-reference range, not confidence intervals.\nAll references preserve every boundary edge pair and folio token inventory. Identical IT policies shown once.',fontsize=9,color='#444444')
fig.tight_layout(rect=(0,.18,1,.95));p=R/'results/E022/v2';fig.savefig(p/'conditional_similarity.png',dpi=160);fig.savefig(p/'conditional_similarity.svg');print('E022 figures saved')
