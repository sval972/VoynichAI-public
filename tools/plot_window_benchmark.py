"""E015 full fixed unit alternatives at the larger registered window budget."""
import os,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];os.environ['MPLCONFIGDIR']=str(R/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
B=R/'results/E015/v1';r=json.loads((B/'results.json').read_text())
items=[]
for name,label in [('ZL|strict-v1','ZL strict'),('ZL|uncertain-split-v1','ZL split'),('ZL|uncertain-join-v1','ZL join'),('IT|strict-v1','IT (all policies)')]:
 for unit in ['EVA','STA']:items.append((name+'|native|'+unit,label+' / '+unit,'#3b719d' if unit=='EVA' else '#20847b'))
for level,label in [('facs','CW abbreviated'),('dipl','CW expanded')]:
 for unit in ['C','M']:items.append(('CW|'+level+'|'+unit,label+' / '+('codepoints' if unit=='C' else 'mark groups'),'#b17b2c' if level=='facs' else '#7852a0'))
fig,axes=plt.subplots(1,2,figsize=(12.3,7.3),sharey=True)
for ax,metric,title,xlabel in zip(axes,['within_conditional_entropy_bits','corrected_mi_bits'],['Local within-word uncertainty','Edge MI relative to the reference'],['Bits per adjacent unit pair','Raw MI minus reference mean, bits/boundary']):
 for i,(key,label,color) in enumerate(items):
  ss=r['configurations'][key]['summary']['256'][metric];y=len(items)-1-i
  ax.plot([ss['q025'],ss['q975']],[y,y],color=color,lw=2);ax.plot(ss['mean'],y,'o',color=color,ms=6)
 ax.set_title(title,fontweight='bold',pad=12);ax.set_xlabel(xlabel);ax.spines[['top','right']].set_visible(False);ax.grid(axis='x',alpha=.17);ax.axhline(3.5,color='#999999',lw=.6,ls='--');ax.set_ylim(-.8,len(items)-.2)
axes[0].set_yticks(list(range(len(items)-1,-1,-1)),[x[1] for x in items]);axes[0].tick_params(axis='y',length=0);axes[1].tick_params(axis='y',length=0)
fig.suptitle('Matched short windows: all fixed source and unit alternatives',fontsize=15,fontweight='bold',y=.99)
fig.text(.5,.075,'256 four-word windows per sample: 1,024 words and 768 boundaries; 32 fixed samples per configuration.',ha='center',fontsize=10)
fig.text(.5,.04,'Dots: means. Lines: 2.5–97.5 sample percentiles, not confidence intervals. IT policies coincide; all remain saved.',ha='center',fontsize=9.5)
fig.text(.5,.008,'Counts and window sizes match; alphabets, genres, source selection and historical glyph identity do not.',ha='center',fontsize=9,color='#444444')
fig.tight_layout(rect=[0,.11,1,.95]);fig.savefig(B/'matched_windows.png',dpi=150);fig.savefig(B/'matched_windows.svg');plt.close(fig)
print('E015 figure rendered')

