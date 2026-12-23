from pathlib import Path
import os,json
os.environ['MPLCONFIGDIR']=str(Path.cwd()/'cache/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
O=Path('results/E162/v2');p=O/'budget_and_refusal.png';assert not p.exists();old=json.loads(Path('results/E161/v1/metrics.json').read_text());new=json.loads((O/'metrics.json').read_text());last=json.loads((O/'summary.json').read_text())['completed_rounds'];get=lambda rows,a,m,g:next(z for z in rows if (z['arm'],z['mode'],z['role'])==(a,m,g));fig,axes=plt.subplots(1,2,figsize=(12,4.8),gridspec_kw={'width_ratios':[1.65,1]});colors=['#729bb3','#218778'];x=np.arange(4);groups=['fit01','fit02','fit03','fit04'];labels=['BnF héb. 1\n47 lines','BnF héb. 102\n8 lines','BnF héb. 103\n29 lines','BnF héb. 104\n8 lines']
for j,(rows,label) in enumerate([(old,'Round 200'),(new,f'Round {last}')]):
 values=[100*get(rows,'paired_varied','beam32',g)['CER'] for g in groups];bars=axes[0].bar(x+(j-.5)*.34,values,width=.34,color=colors[j],label=label)
 for b,v in zip(bars,values):axes[0].text(b.get_x()+b.get_width()/2,v+1,f'{v:.1f}',ha='center',fontsize=9)
axes[0].set_xticks(x,labels);axes[0].tick_params(axis='x',labelsize=9);axes[0].axhline(50,color='#777777',linestyle='--',linewidth=1);axes[0].set_ylim(0,max(105,axes[0].get_ylim()[1]+5));axes[0].set_ylabel('Character edits per 100 reference characters');axes[0].set_title('Paired varied-supervision FIT reading: beam32',fontsize=10);axes[0].legend(loc='upper right',fontsize=9);x=np.arange(2)
for j,(rows,label) in enumerate([(old,'Round 200'),(new,f'Round {last}')]):
 values=[get(rows,'paired_varied',m,'letter_free_background')['nonempty_outputs'] for m in ('greedy','beam32')];bars=axes[1].bar(x+(j-.5)*.34,values,width=.34,color=colors[j],label=label)
 for b,v in zip(bars,values):axes[1].text(b.get_x()+b.get_width()/2,v+.08,str(v),ha='center',fontsize=10)
axes[1].set_xticks(x,['Greedy','Beam32']);axes[1].set_ylim(0,max(2,axes[1].get_ylim()[1]+.5));axes[1].set_ylabel('Nonempty outputs / 64 construction cases');axes[1].set_title('Letter-free background false output',fontsize=10)
for ax in axes:ax.spines[['top','right']].set_visible(False);ax.set_axisbelow(True);ax.grid(axis='y',alpha=.15)
fig.suptitle('E162: fixed training-budget continuation',fontsize=14);fig.text(.5,.015,'Same FIT examples and known background grid; additional updates, no new-source evaluation.',ha='center',fontsize=10);fig.tight_layout(rect=(0,.045,1,.94));fig.savefig(p,dpi=150);plt.close(fig);print(p)
