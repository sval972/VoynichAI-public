"""E009 scientific figures from fixed prediction and decoded-generation outputs."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_development_models import load
base=ROOT/'results/E009/v1';root=load(base/'results.json')
names=['ZL|strict-v1','ZL|uncertain-split-v1','ZL|uncertain-join-v1','IT|strict-v1'];labels=['ZL strict','ZL split','ZL join','IT (all policies)']
data={n:load(root['views'][n]['result_path']) for n in names};colors={'M2P':'#245780','SU':'#9c9c9c','S1P':'#c36328','observed':'#2b7453'}
fig,axs=plt.subplots(1,2,figsize=(12,5.5),layout='constrained')
for j,kind in enumerate(['M2P','SU','S1P']):
 x=[i+(j-1)*.16 for i in range(4)];y=[data[n]['prediction'][kind]['folio_weighted_bits'] for n in names]
 axs[0].scatter(x,y,color=colors[kind],s=65,label=kind);[axs[0].annotate(f'{v:.3f}',(a,v),xytext=(0,8 if kind!='M2P' else -17),textcoords='offset points',ha='center',fontsize=9) for a,v in zip(x,y)]
axs[0].set_xticks(range(4),labels,rotation=15);axs[0].set_ylabel('Bits per original EVA codepoint (lower is better)');axs[0].set_ylim(1.65,3.3);axs[0].set_title('Same surface target and supplied EVA lengths');axs[0].legend();axs[0].grid(axis='y',alpha=.2)
for i,n in enumerate(names):
 c=next(c for c in data[n]['paired_contrasts'] if c['baseline']=='M2P' and c['candidate']=='S1P');v=c['mean_folio_improvement_bits'];lo,hi=c['fixed_score_folio_resampling_2.5_97.5']
 axs[1].errorbar(v,i,xerr=[[v-lo],[hi-v]],fmt='s',color=colors['S1P'],capsize=4);axs[1].annotate(f'{v:+.4f}',(v,i),xytext=(0,10),textcoords='offset points',ha='center',fontsize=10)
axs[1].axvline(0,color='#3d4d59',ls='--');axs[1].set_yticks(range(4),labels);axs[1].set_ylim(3.5,-.5);axs[1].set_xlim(-.053,.008);axs[1].set_xlabel('M2P loss − S1P loss (positive would favor S1P)');axs[1].set_title('Paired equal-folio difference');axs[1].grid(axis='x',alpha=.2)
fig.suptitle('The fixed unit model falls short of the stronger character baseline',fontsize=15)
fig.supxlabel('Right: 2,000 fixed-score folio resamples; ranges omit refitting uncertainty and are not population confidence intervals.',fontsize=10)
fig.savefig(base/'surface_prediction.png',dpi=160);fig.savefig(base/'surface_prediction.svg')
fig,axs=plt.subplots(1,2,figsize=(12,5.5),layout='constrained')
for i,n in enumerate(names):
 prior=load(data[n]['reference_diagnostics_path'])
 for j,kind in enumerate(['observed','M2P','SU','S1P']):
  source=prior if kind in ['observed','M2P'] else data[n]
  ds=[v for k,v in source['generation_diagnostics'].items() if k==kind or k.startswith(kind+'|')]
  values=[[next(m for m in d['metrics'] if m['panel']=='tokens')['metrics']['type_token_ratio']['mean'] for d in ds], [d['novelty']['novel_fraction'] for d in ds]]
  for ax,vs in zip(axs,values):
   x=i+(j-1.5)*.16;mid=sum(vs)/len(vs)
   ax.errorbar(x,mid,yerr=[[mid-min(vs)],[max(vs)-mid]],fmt='*' if kind=='observed' else 'o',color=colors[kind],capsize=3,label=kind if i==0 else None,markersize=9 if kind=='observed' else 6)
for ax in axs:ax.set_xticks(range(4),labels,rotation=15);ax.grid(axis='y',alpha=.2)
axs[0].set_ylabel('Distinct-token fraction at 256 draws');axs[0].set_ylim(.68,1.03);axs[0].set_title('Too many distinct surface forms');axs[0].legend()
axs[1].set_ylabel('Fraction absent from fitting-folio vocabulary');axs[1].set_ylim(.1,1.03);axs[1].set_title('Too many unfamiliar surface forms')
fig.suptitle('Unit grouping does not recover the observed reuse/novelty balance',fontsize=15)
fig.supxlabel('Generated words are decoded to EVA. Ranges span three fixed seeds, not confidence intervals. M2P uses preserved E006 seeds.',fontsize=10)
fig.savefig(base/'surface_generation.png',dpi=160);fig.savefig(base/'surface_generation.svg')
print('Saved both figures')
