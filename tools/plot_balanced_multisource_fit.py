from pathlib import Path
import os,json
os.environ['MPLCONFIGDIR']=str(Path.cwd()/'cache/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
O=Path('results/E161/v1');p=O/'fit_and_refusal.png';assert not p.exists();metrics=json.loads((O/'metrics.json').read_text());get=lambda a,m,g:next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,m,g));fig,axes=plt.subplots(1,2,figsize=(12,4.8),gridspec_kw={'width_ratios':[1.65,1]});colors=['#376eae','#218778'];x=np.arange(4);groups=['fit01','fit02','fit03','fit04'];labels=['BnF héb. 1\n47 lines','BnF héb. 102\n8 lines','BnF héb. 103\n29 lines','BnF héb. 104\n8 lines']
for j,(arm,label) in enumerate([('paired_white','White supervision'),('paired_varied','Varied supervision')]):
 values=[100*get(arm,'beam32',g)['CER'] for g in groups];bars=axes[0].bar(x+(j-.5)*.34,values,width=.34,color=colors[j],label=label)
 for b,v in zip(bars,values):axes[0].text(b.get_x()+b.get_width()/2,v+1,f'{v:.1f}',ha='center',fontsize=9)
axes[0].set_xticks(x,labels);axes[0].axhline(50,color='#777777',linestyle='--',linewidth=1);axes[0].set_ylim(0,max(105,axes[0].get_ylim()[1]+5));axes[0].set_ylabel('Character edits per 100 reference characters');axes[0].set_title('Same-source FIT reading: beam32');axes[0].legend(loc='upper right',fontsize=9)
x=np.arange(2)
for j,(arm,label) in enumerate([('paired_white','White supervision'),('paired_varied','Varied supervision')]):
 values=[get(arm,m,'letter_free_background')['nonempty_outputs'] for m in ('greedy','beam32')];bars=axes[1].bar(x+(j-.5)*.34,values,width=.34,color=colors[j],label=label)
 for b,v in zip(bars,values):axes[1].text(b.get_x()+b.get_width()/2,v+.15,str(v),ha='center',fontsize=10)
axes[1].set_xticks(x,['Greedy','Beam32']);axes[1].set_ylim(0,max(4,axes[1].get_ylim()[1]+1));axes[1].set_ylabel('Nonempty outputs / 64 construction cases');axes[1].set_title('Letter-free background false output')
for ax in axes:ax.spines[['top','right']].set_visible(False);ax.set_axisbelow(True);ax.grid(axis='y',alpha=.15)
fig.suptitle('E161: balanced training and empty-input supervision',fontsize=14);fig.text(.5,.015,'FIT results and a known synthetic grid; neither measures unseen-manuscript reading.',ha='center',fontsize=10);fig.tight_layout(rect=(0,.045,1,.94));fig.savefig(p,dpi=150);plt.close(fig);print(p)
