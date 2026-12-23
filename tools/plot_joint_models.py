"""Plot frozen E006 results without refitting or changing numerical artifacts."""
import json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'results/E006/v1'
os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
NAMES=['ZL|strict-v1','ZL|uncertain-split-v1','ZL|uncertain-join-v1','IT|strict-v1']
LABELS=['ZL strict','ZL split doubtful spaces','ZL join doubtful spaces','IT (all three policies)']
MODELS=['M1P','M2P','M1P_LEX','M2P_LEX'];SEEDS=[20261011,20261012,20261013]
r=json.loads((BASE/'results.json').read_text());data={n:json.loads((ROOT/r['views'][n]['result_path']).read_text()) for n in NAMES}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.hashsalt':'E006-v1'})
def save(fig,name):
    for ext in ['png','svg']:fig.savefig(BASE/(name+'.'+ext),dpi=170,metadata={'Date':None} if ext=='svg' else None)
    plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(12,5.7),gridspec_kw={'width_ratios':[1.2,1]})
for i,(n,label,color) in enumerate(zip(NAMES,LABELS,['#0072B2','#009E73','#D55E00','#CC79A7'])):
    axes[0].plot(range(4),[data[n]['prediction'][m]['folio_weighted_bits'] for m in MODELS],'o-',color=color,label=label)
    c=next(c for c in data[n]['paired_contrasts'] if c['baseline']=='M2P' and c['candidate']=='M2P_LEX');v=c['mean_folio_improvement_bits'];lo,hi=c['fixed_score_folio_resampling_2.5_97.5']
    axes[1].errorbar(v,i,xerr=[[v-lo],[hi-v]],fmt='o',color=color,capsize=4)
axes[0].set_xticks(range(4),['1-character\n+ position','2-character\n+ position','1-character\n+ 50% copying','2-character\n+ 50% copying'])
axes[0].set_ylabel('Prediction penalty (bits per character; lower is better)');axes[0].set_ylim(1.79,2.08)
axes[0].set_title('Predictions on folios excluded from fitting',loc='left',fontsize=11);axes[0].legend(frameon=False,fontsize=8.5);axes[0].grid(axis='y',alpha=.2)
axes[1].set_yticks(range(4),['ZL strict','ZL split','ZL join','IT']);axes[1].invert_yaxis();axes[1].axvline(0,color='gray',lw=1)
axes[1].set_xlim(-.007,.024);axes[1].set_xlabel('Improvement in bits per character (positive is better)')
axes[1].set_title('Adding copying to the stronger character model',loc='left',fontsize=11);axes[1].grid(axis='x',alpha=.2)
fig.suptitle('E006: longer context helps; copying adds little predictive gain',fontsize=15,x=.06,ha='left')
fig.text(.06,.025,'Five development folds within train; equal weight per folio. All models receive token lengths and use position.\nWhiskers: 2.5–97.5% folio resampling of fixed scores; no refitting and no population confidence claim.',fontsize=9,color='#444444')
fig.tight_layout(rect=[.02,.11,1,.92]);save(fig,'prediction_comparison')
colors={'M1P':'#777777','M2P':'#0072B2','M1P_LEX':'#009E73','M2P_LEX':'#CC79A7','LEX':'#D55E00','observed':'#111111'}
labels={'M1P':'1-character + position','M2P':'2-character + position','M1P_LEX':'1-character + 50% copying','M2P_LEX':'2-character + 50% copying','LEX':'Copied fitting tokens','observed':'Manuscript'}
fig,axes=plt.subplots(2,2,figsize=(10,9),sharex=True,sharey=True)
for ax,n,label in zip(axes.flat,NAMES,LABELS):
    for kind in [*MODELS,'LEX','observed']:
        keys=['observed'] if kind=='observed' else [f'{kind}|{s}' for s in SEEDS];xs=[];ys=[]
        for key in keys:
            d=data[n]['generation_diagnostics'][key];xs.append(d['novelty']['novel_fraction'])
            ys.append(next(s for s in d['metrics'] if s['panel']=='tokens')['metrics']['type_token_ratio']['mean'])
        ax.scatter(xs,ys,c=colors[kind],marker='*' if kind=='observed' else 'o',s=170 if kind=='observed' else 40,label=labels[kind],alpha=.9)
    ax.set_title(label,loc='left');ax.grid(alpha=.18);ax.set_xlim(-.025,.535);ax.set_ylim(.70,.88)
    ax.set_xticks([0,.1,.2,.3,.4,.5],['0%','10%','20%','30%','40%','50%']);ax.set_yticks([.7,.75,.8,.85],['70%','75%','80%','85%'])
for ax in axes[1]:ax.set_xlabel('Tokens absent from corresponding fitting vocabulary')
for ax in axes[:,0]:ax.set_ylabel('Distinct fraction in samples of 256 tokens')
handles,legend=axes[0,0].get_legend_handles_labels();fig.legend(handles,legend,loc='upper center',bbox_to_anchor=(.5,.955),ncol=3,frameon=False,fontsize=9)
fig.suptitle('E006: improved repetition comes with a novelty tradeoff',fontsize=15,y=.99)
fig.text(.07,.025,'Each colored dot is one generated realization; vertical position averages 32 samples. Stars mark observed text.\nNovelty uses the fitting vocabulary for each excluded folio. All models receive observed token lengths.\nAll three IT spacing policies are identical and are shown once. No uncertainty interval is shown here.',fontsize=9,color='#444444')
fig.tight_layout(rect=[.02,.12,1,.875]);save(fig,'generation_comparison')
print('Created both E006 figures in PNG and SVG.')
