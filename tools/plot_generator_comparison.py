"""E027 primary EVA matched-window descriptive figure."""
import os,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R));os.environ['MPLCONFIGDIR']=str(R/'logs/matplotlib_cache')
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_development_models import load
native=load('results/E015/v1/results.json')['configurations'];O=R/'results/E027/v1'
rows=[]
for key,label in [('IT|strict-v1|native|EVA','IT manuscript'),('ZL|strict-v1|native|EVA','ZL strict'),('ZL|uncertain-join-v1|native|EVA','ZL joined gaps'),('ZL|uncertain-split-v1|native|EVA','ZL split gaps')]:
 if key not in native:
  prefix='IT' if label.startswith('IT') else 'ZL';policy='strict' if 'strict' in key else 'join' if 'join' in key else 'split';matches=[k for k in native if k.startswith(prefix+'|') and policy in k and k.endswith('|EVA')];assert len(matches)==1;key=matches[0]
 rows.append((label,native[key]['summary']['256'],'#365e91'))
for seed in [19,55]:rows.append((f'Generator seed {seed}',load(O/f'{seed}_EVA/summary.json')['256'],'#bf602c'))
fig,axes=plt.subplots(1,3,figsize=(12,4.1),sharey=True)
for ax,metric,title in zip(axes,['within_conditional_entropy_bits','distinct_fraction','corrected_mi_bits'],['Within-word uncertainty\n(bits / character pair)','Distinct-word fraction','Neighbor-edge reference contrast\n(bits / boundary)']):
 for y,(label,s,color) in enumerate(rows):
  a=s[metric];ax.plot([a['minimum'],a['maximum']],[y,y],color=color,linewidth=2,alpha=.7);ax.plot(a['mean'],y,'o',color=color,markersize=5)
 ax.set_title(title,fontsize=10);ax.grid(axis='x',alpha=.2);ax.spines[['top','right']].set_visible(False)
 if metric=='corrected_mi_bits':ax.axvline(0,color='#777777',linewidth=.7,linestyle='--')
axes[0].set_yticks(range(len(rows)),[r[0] for r in rows]);axes[0].invert_yaxis()
fig.suptitle('Fixed generator outputs miss joint manuscript signatures',fontsize=13)
fig.text(.5,.03,'EVA, 256 four-word windows (1,024 words), 32 samples. Dots: means; bars: full sample ranges, not confidence intervals.\nOne document per generator seed; manuscript uses training folios only. IT spacing-policy duplicates omitted from this figure.',ha='center',fontsize=8)
fig.tight_layout(rect=(0,.13,1,.94));fig.savefig(O/'matched_comparison.png',dpi=155);fig.savefig(O/'matched_comparison.svg');plt.close(fig)
print('Figure saved')
c=load(O/'contrasts.json')
for metric in ['mean_units','distinct_fraction','unigram_entropy_bits','within_conditional_entropy_bits','raw_mi_bits','corrected_mi_bits']:
 a=[x['native_minus_generator'][metric] for x in c];print(metric,'mean',min(x['mean'] for x in a),max(x['mean'] for x in a),'sample_min',min(x['minimum'] for x in a),'sample_max',max(x['maximum'] for x in a))
ss=[load(O/f'{seed}_{unit}/summary.json')[str(b)] for seed in [19,55] for unit in ['EVA','STA_IT','STA_ZL'] for b in [128,256]]
print('generator reference contrast means',min(x['corrected_mi_bits']['mean'] for x in ss),max(x['corrected_mi_bits']['mean'] for x in ss))
