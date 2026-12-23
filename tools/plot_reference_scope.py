"""E016 all fixed alternatives, mean reference contrasts by scope."""
import os,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];os.environ['MPLCONFIGDIR']=str(R/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
B=R/'results/E016/v1';r=json.loads((B/'results.json').read_text());items=[]
for name,label in [('ZL|strict-v1','ZL strict'),('ZL|uncertain-split-v1','ZL split'),('ZL|uncertain-join-v1','ZL join'),('IT|strict-v1','IT (all policies)')]:
 for unit in ['EVA','STA']:items.append((name+'|native|'+unit,label+' / '+unit))
for level,label in [('facs','CW abbreviated'),('dipl','CW expanded')]:
 for unit in ['C','M']:items.append(('CW|'+level+'|'+unit,label+' / '+('codepoints' if unit=='C' else 'mark groups')))
scopes=['WINDOW','SEGMENT','GROUP','POOLED'];matrices={budget:[[r['configurations'][key]['summary'][scope][str(budget)]['reference_contrast']['mean'] for scope in scopes] for key,label in items] for budget in [128,256]}
limit=max(abs(v) for matrix in matrices.values() for row in matrix for v in row);norm=TwoSlopeNorm(vmin=-limit,vcenter=0,vmax=limit)
fig,axes=plt.subplots(1,2,figsize=(13.5,8.0),sharey=True)
for ax,budget in zip(axes,[128,256]):
 matrix=matrices[budget];im=ax.imshow(matrix,cmap='RdBu',norm=norm,aspect='auto')
 ax.set_title(str(budget)+' windows / '+str(4*budget)+' words',fontweight='bold',pad=12);ax.set_xticks(range(4),['Window','Source\nsegment','Source\ngroup','Pooled']);ax.set_yticks(range(len(items)),[x[1] for x in items]);ax.tick_params(axis='both',length=0)
 for i,row in enumerate(matrix):
  for j,v in enumerate(row):ax.text(j,i,f'{v:+.3f}',ha='center',va='center',color='white' if abs(v)>.72*limit else '#161616',fontsize=10)
 ax.axhline(7.5,color='white',lw=2)
axes[1].tick_params(labelleft=False)
fig.suptitle('Same observed pairs, different reference scopes',fontsize=16,fontweight='bold',y=.99)
fig.text(.5,.09,'Cell values: mean raw MI minus reference mean, bits/boundary, over 32 fixed samples. All original raw MI values are unchanged.',ha='center',fontsize=9.5)
fig.text(.5,.055,'Only the scope for shuffling right endpoints changes. Source group means native folio or historical page occurrence.',ha='center',fontsize=9.5)
fig.text(.5,.02,'These are reference contrasts, not unbiased MI estimates or historical confidence intervals. Identical IT policies are shown once.',ha='center',fontsize=9,color='#444444')
fig.tight_layout(rect=[0,.12,1,.95]);fig.savefig(B/'reference_scopes.png',dpi=150);fig.savefig(B/'reference_scopes.svg');plt.close(fig)
print('E016 figure rendered')
