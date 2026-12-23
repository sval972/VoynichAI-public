"""E011 figures: fixed prediction contrasts and joint generation diagnostics."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_development_models import load
base=ROOT/'results/E011/v1';root=load(base/'results.json')
names=['ZL|strict-v1','ZL|uncertain-split-v1','ZL|uncertain-join-v1','IT|strict-v1'];labels=['ZL strict','ZL split','ZL join','IT (all policies)']
data={n:load(root['views'][n]['result_path']) for n in names}
colors={'observed':'#246347','M2P':'#777777','CTX':'#24618d','EDGE_EVA':'#c16b2c','EDGE_STA':'#8b62a3'}
fig,axs=plt.subplots(1,2,figsize=(12,5.5),layout='constrained')
for j,k in enumerate(['M2P','CTX','EDGE_EVA','EDGE_STA']):
 x=[i+(j-1.5)*.13 for i in range(4)];y=[data[n]['prediction'][k]['folio_weighted_boundary_bits'] for n in names]
 axs[0].scatter(x,y,color=colors[k],s=50,label=k)
axs[0].set_xticks(range(4),labels,rotation=15);axs[0].set_ylabel('Equal-folio bits / non-initial first character');axs[0].set_title('Prediction at the token boundary (lower is better)');axs[0].legend(fontsize=9);axs[0].grid(axis='y',alpha=.2)
for i,n in enumerate(names):
 for j,k in enumerate(['EDGE_EVA','EDGE_STA']):
  c=next(x for x in data[n]['paired_contrasts'] if (x['baseline'],x['candidate'],x['endpoint'])==('CTX',k,'bits_per_boundary'))
  mid=c['mean_folio_improvement_bits'];lo,hi=c['fixed_score_folio_resampling_2.5_97.5'];y=i+(j-.5)*.18
  axs[1].errorbar(mid,y,xerr=[[mid-lo],[hi-mid]],fmt='o',color=colors[k],capsize=3,label=k if i==0 else None)
axs[1].axvline(0,ls='--',color='#444444');axs[1].set_yticks(range(4),labels);axs[1].invert_yaxis();axs[1].set_xlabel('CTX loss − edge-model loss (positive favors edge)');axs[1].set_title('Added ending information beyond length / position');axs[1].legend(fontsize=9);axs[1].grid(axis='x',alpha=.2)
fig.suptitle('Does the preceding token ending improve excluded-folio prediction?',fontsize=15)
fig.supxlabel('Right: 2,000 fixed-score folio resamples; ranges omit refitting uncertainty and are not population confidence intervals.',fontsize=10)
fig.savefig(base/'boundary_prediction.png',dpi=160);fig.savefig(base/'boundary_prediction.svg')
fig,axes=plt.subplots(2,2,figsize=(12,9),layout='constrained');axs=list(axes.flat)
for i,n in enumerate(names):
 d=data[n];old=load(d['reference_diagnostics_path']);edgeold=load(d['reference_edge_path'])
 for j,k in enumerate(colors):
  source=edgeold['summary'] if k in ['observed','M2P'] else d['edge_diagnostics']
  values=[[x['corrected_mi_bits'] for x in source if x['model']==k and x['representation']==rep] for rep in ['EVA','STA']]
  ds=old['generation_diagnostics'] if k in ['observed','M2P'] else d['generation_diagnostics']
  selected=[v for key,v in ds.items() if key==k or key.startswith(k+'|')]
  values.append([next(x for x in v['metrics'] if x['panel']=='tokens')['metrics']['type_token_ratio']['mean'] for v in selected])
  values.append([v['novelty']['novel_fraction'] for v in selected])
  for ax,vs in zip(axs,values):
   x=i+(j-2)*.13;xx=[x] if len(vs)==1 else [x+(a-1)*.025 for a in range(3)]
   ax.scatter(xx,vs,marker='*' if k=='observed' else 'o',color=colors[k],s=100 if k=='observed' else 25,label=k if i==0 else None,zorder=4 if k=='observed' else 2)
for ax in axs:ax.set_xticks(range(4),labels,rotation=15);ax.grid(axis='y',alpha=.2)
for ax in axs[:2]:ax.axhline(0,color='#444444',ls='--',lw=.7);ax.set_ylabel('Corrected edge MI (bits / boundary)')
axs[0].set_title('Adjacent edges: EVA');axs[1].set_title('Adjacent edges: canonical STA')
axs[2].set_title('Token reuse');axs[2].set_ylabel('Distinct-token fraction at 256 draws')
axs[3].set_title('Unfamiliar tokens');axs[3].set_ylabel('Fraction absent from fitting vocabulary')
handles,legendlabels=axs[0].get_legend_handles_labels();fig.legend(handles,legendlabels,loc='outside upper center',ncol=5,fontsize=10)
fig.supxlabel('Every generation seed is shown. These are descriptive realizations, not confidence intervals.\nM2P and observed references are preserved from E006 / E010; new models generate using their own previous output.',fontsize=10)
fig.savefig(base/'boundary_generation.png',dpi=160);fig.savefig(base/'boundary_generation.svg');print('Saved E011 figures')
