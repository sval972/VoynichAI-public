"""Plot every fixed E017 alternative and the synthetic calibration."""
import os,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];os.environ['MPLCONFIGDIR']=str(R/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
B=R/'results/E017/v1';r=json.loads((B/'results.json').read_text())
items=[]
for key,label in [('ZL|strict-v1','ZL strict'),('ZL|uncertain-split-v1','ZL split'),('ZL|uncertain-join-v1','ZL join'),('IT|strict-v1','IT (all policies)')]:
 for unit in ['EVA','STA']:items.append((key+'|native|'+unit,label+' / '+unit))
for level,label in [('facs','CW abbreviated'),('dipl','CW expanded')]:
 for unit in ['C','M']:items.append(('CW|'+level+'|'+unit,label+' / '+('codepoints' if unit=='C' else 'mark groups')))
limits=[r['configurations'][key]['summary'][str(b)]['gains']['CTX_minus_EDGE'][stat] for key,label in items for b in [128,512] for stat in ['minimum','maximum']]
fig,axes=plt.subplots(1,2,figsize=(14,8),sharey=True)
for ax,budget in zip(axes,[128,512]):
 for i,(key,label) in enumerate(items):
  s=r['configurations'][key]['summary'][str(budget)];g=s['gains']['CTX_minus_EDGE'];c='#176c91' if i<8 else '#a54830'
  ax.plot([g['minimum'],g['maximum']],[i,i],color=c,alpha=.3,lw=1)
  ax.plot([g['q025'],g['q975']],[i,i],color=c,alpha=.5,lw=4)
  ax.scatter([g['mean']],[i],s=55,color=c,zorder=4)
  ax.scatter([v['CTX_minus_EDGE'] for v in s['fold_mean_gains'].values()],[i]*5,s=22,marker='|',color='black',zorder=5)
 ax.axvline(0,color='#555555',lw=1);ax.axhline(7.5,color='#999999',lw=.5);ax.set_title(f'{budget} fitting windows / {budget*3:,} boundaries',fontweight='bold');ax.set_yticks(range(12),[x[1] for x in items]);ax.set_xlabel('CTX loss minus EDGE loss (bits / boundary)');ax.grid(axis='x',alpha=.15);ax.set_xlim(min(limits)-.02,max(limits)+.02)
axes[0].invert_yaxis();fig.suptitle('Ending context helps Voynich prediction on average; individual folds and samples vary',fontsize=14,fontweight='bold',y=.985)
fig.text(.5,.07,'Dots: 80-sample means. Black ticks: five fold means. Thick lines: 2.5-97.5 sampling percentiles; thin lines: full ranges.',ha='center',fontsize=10)
fig.text(.5,.035,'Positive = extra ending context helps. Ranges are not confidence intervals. All evaluation source groups excluded from fitting.',ha='center',fontsize=10)
fig.tight_layout(rect=[0,.10,1,.95]);fig.savefig(B/'prediction_gains.png',dpi=150);fig.savefig(B/'prediction_gains.svg');plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(12,5.5),sharey=True)
for ax,k in zip(axes,[8,32]):
 for eta,c,label in [(0.0,'#a54830','Independent'),(.25,'#176c91','Known coupling')]:
  ss=r['synthetic_summary'][str(k)+'|'+str(eta)];xx=[0,1];ys=[]
  for x,budget in zip(xx,[128,512]):
   g=ss['summary'][str(budget)]['gains']['CTX_minus_EDGE'];ys.append(g['mean']);ax.plot([x,x],[g['minimum'],g['maximum']],color=c,alpha=.3);ax.plot([x,x],[g['q025'],g['q975']],color=c,lw=4,alpha=.5)
  ax.plot(xx,ys,'o-',color=c,label=label);ax.axhline(ss['population_mi'],color=c,ls=':',alpha=.7)
 ax.axhline(0,color='#555555',lw=.7);ax.set_xticks([0,1],['128','512']);ax.set_xlim(-.25,1.25);ax.set_title(f'{k} symbols',fontweight='bold');ax.set_xlabel('Fitting windows');ax.grid(axis='y',alpha=.15)
axes[0].set_ylabel('CTX loss minus EDGE loss (bits / boundary)');axes[0].legend(loc='upper left');fig.suptitle('Synthetic calibration: fixed models carry a finite-data penalty',fontsize=15,fontweight='bold',y=.98)
fig.text(.5,.09,'Dots: means over 32 streams. Thick / thin lines: sampling percentiles / ranges, not confidence intervals.',ha='center',fontsize=9.5)
fig.text(.5,.045,'Dotted lines: known population MI, not expected model gain. Larger fitting samples need not improve the extra-context gain.',ha='center',fontsize=9.5)
fig.tight_layout(rect=[0,.14,1,.94]);fig.savefig(B/'synthetic_calibration.png',dpi=150);fig.savefig(B/'synthetic_calibration.svg');plt.close(fig)
print('E017 figures rendered')
