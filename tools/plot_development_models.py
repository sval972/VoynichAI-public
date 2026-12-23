"""Create publication-style figures from frozen E005 outputs; never rerun models."""
import json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
BASE=ROOT/'results/E005/v1'
NAMES=['ZL|strict-v1','ZL|uncertain-split-v1','ZL|uncertain-join-v1','IT|strict-v1']
LABELS=['ZL strict','ZL split doubtful spaces','ZL join doubtful spaces','IT (all three policies)']
MODELS=['U','P','M1','M2','M1P']
SEEDS=[20261001,20261002,20261003]
r=json.loads((BASE/'results.json').read_text())
d={n:json.loads((ROOT/r['views'][n]['result_path']).read_text()) for n in NAMES}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.hashsalt':'E005-v1'})
colors=['#0072B2','#009E73','#D55E00','#CC79A7']
fig,axes=plt.subplots(1,2,figsize=(12,5.7),gridspec_kw={'width_ratios':[1.2,1]})
for name,label,color in zip(NAMES,LABELS,colors):
    y=[d[name]['prediction'][m]['folio_weighted_bits'] for m in MODELS]
    axes[0].plot(range(5),y,'o-',label=label,color=color,lw=1.8,ms=5)
axes[0].set_xticks(range(5),['Common\ncharacters','Position\nonly','Previous\ncharacter','Previous\ntwo','Previous +\nposition'])
axes[0].set_ylabel('Prediction penalty (bits per character; lower is better)')
axes[0].set_title('Predictions on folios excluded from fitting',loc='left',fontsize=11)
axes[0].set_ylim(1.7,4.1);axes[0].grid(axis='y',alpha=.2)
axes[0].legend(loc='upper right',frameon=False,fontsize=8.5)
for i,(name,label,color) in enumerate(zip(NAMES,LABELS,colors)):
    c=next(c for c in d[name]['paired_contrasts'] if c['baseline']=='M2' and c['candidate']=='M1P')
    v=c['mean_folio_improvement_bits'];lo,hi=c['fixed_score_folio_resampling_2.5_97.5']
    axes[1].errorbar(v,i,xerr=[[v-lo],[hi-v]],fmt='o',color=color,capsize=4)
axes[1].set_yticks(range(4),['ZL strict','ZL split','ZL join','IT']);axes[1].invert_yaxis()
axes[1].axvline(0,color='gray',lw=1);axes[1].set_xlim(-.02,.33)
axes[1].set_title('Position model advantage over two-character history',loc='left',fontsize=10)
axes[1].set_xlabel('Improvement in bits per character (positive is better)')
axes[1].grid(axis='x',alpha=.2)
fig.suptitle('E005: position within a token improves prediction',fontsize=15,x=.06,ha='left')
fig.text(.06,.025,'Five development folds within train; equal weight per folio. Every model is given token lengths.\nWhiskers: 2.5–97.5% folio resampling of fixed scores; no refitting and no population confidence claim.',fontsize=9,color='#444444')
fig.tight_layout(rect=[.02,.11,1,.92])
for ext in ['png','svg']:fig.savefig(BASE/f'prediction_comparison.{ext}',dpi=170,metadata={'Date':None} if ext=='svg' else None)
plt.close(fig)

kind_colors={'U':'#777777','P':'#E69F00','M1':'#0072B2','M2':'#CC79A7','M1P':'#009E73','LEX':'#D55E00','observed':'#111111'}
kind_labels={'U':'Common characters','P':'Position only','M1':'Previous character','M2':'Previous two','M1P':'Previous + position','LEX':'Copied fitting tokens','observed':'Manuscript'}
fig,axes=plt.subplots(2,2,figsize=(10,9),sharex=True,sharey=True)
for ax,name,label in zip(axes.flat,NAMES,LABELS):
    for kind in ['U','P','M1','M2','M1P','LEX','observed']:
        keys=['observed'] if kind=='observed' else [f'{kind}|{seed}' for seed in SEEDS]
        xs=[];ys=[]
        for key in keys:
            g=d[name]['generation_diagnostics'][key];xs.append(g['novelty']['novel_fraction'])
            stat=next(s for s in g['metrics'] if s['panel']=='tokens')
            ys.append(stat['metrics']['type_token_ratio']['mean'])
        ax.scatter(xs,ys,c=kind_colors[kind],marker='*' if kind=='observed' else 'o',s=170 if kind=='observed' else 40,label=kind_labels[kind],alpha=.9)
    ax.set_title(label,loc='left');ax.grid(alpha=.18);ax.set_xlim(-.04,1.04);ax.set_ylim(.69,1.02)
    ax.set_xticks([0,.25,.5,.75,1],['0%','25%','50%','75%','100%'])
    ax.set_yticks([.7,.8,.9,1],['70%','80%','90%','100%'])
for ax in axes[1]:ax.set_xlabel('Tokens absent from the corresponding fitting vocabulary')
for ax in axes[:,0]:ax.set_ylabel('Distinct fraction in samples of 256 tokens')
handles,labels=axes[0,0].get_legend_handles_labels()
fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.5,.955),ncol=3,frameon=False,fontsize=9)
fig.suptitle('E005: better character prediction still misses token reuse',fontsize=15,y=.99)
fig.text(.07,.025,'Each colored dot is one generated realization; its vertical position averages 32 samples. Stars mark observed text.\nNovelty is measured against the fitting vocabulary for each excluded folio, never the full corpus.\nToken lengths are supplied. Three IT spacing policies are identical; they are shown once.',fontsize=9,color='#444444')
fig.tight_layout(rect=[.02,.12,1,.875])
for ext in ['png','svg']:fig.savefig(BASE/f'generation_comparison.{ext}',dpi=170,metadata={'Date':None} if ext=='svg' else None)
plt.close(fig)
print('Created two E005 figures in PNG and SVG.')
