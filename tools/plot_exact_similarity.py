"""E023 score-changing support versus identity-changing upper bound."""
import os,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R));os.environ['MPLCONFIGDIR']=str(R/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_development_models import load
r=load('results/E023/v1/results.json');old=load('results/E022/v2/results.json');names=[s+'|'+u for s in ['IT|strict-v1','ZL|strict-v1','ZL|uncertain-join-v1','ZL|uncertain-split-v1'] for u in ['EVA','STA']];labels=[n.replace('|strict-v1',' strict').replace('|uncertain-join-v1',' joined').replace('|uncertain-split-v1',' split').replace('|',' / ') for n in names]
fig,axes=plt.subplots(1,2,figsize=(12.5,6.8),sharey=True)
for ax,scope in zip(axes,['FOLIO','LOCUS']):
 for i,name in enumerate(names):
  s=r['configurations'][name][scope]['summary'];n=s['pairs'];identity=100*old['configurations'][name]['scopes'][scope]['support']['affected_pairs']/n;metric=100*s['support']['near']['mutable_pairs']/n
  ax.barh(i,identity,height=.58,color='#d9e0e5',label='Word identity can change' if i==0 else None);ax.barh(i,metric,height=.3,color='#176781',label='Near-similarity score can change' if i==0 else None);ax.text(identity+.8,i,f'{metric:.2f}% / {identity:.1f}%',va='center',fontsize=8)
 ax.set_xlim(0,101);ax.set_title('Within folio' if scope=='FOLIO' else 'Within source locus');ax.set_xlabel('Percentage of all adjacent pairs');ax.spines[['top','right']].set_visible(False);ax.grid(axis='x',alpha=.13)
axes[0].set_yticks(range(len(names)),labels);axes[0].invert_yaxis();fig.suptitle('Changing a word often leaves the tested score unchanged',fontsize=14,y=.98)
fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.5,.095),ncol=2,fontsize=9);fig.text(.02,.03,'Exact attainable pair categories under the frozen E022 references. No new shuffle, model or source.\nCounts are marginal support, not independent observations, test power or a jointly attainable corpus range.',fontsize=9);fig.tight_layout(rect=(0,.17,1,.94));p=R/'results/E023/v1';fig.savefig(p/'exact_support.png',dpi=160);fig.savefig(p/'exact_support.svg');print('E023 figure saved')
