"""E090 verified-result figure; descriptive within-work comparisons only."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_positional_inventory import load
assert load('results/E090/v1/validation.json')['status']=='pass'
fig,axes=plt.subplots(1,2,figsize=(10,4.4),sharey=True);colors={'PREFIX':'#1464a5','BALANCED':'#df7918','BIBLE':'#72777f'}
for ax,lang,title in zip(axes,['LA','EN'],['Latin natural history','English herbal']):
 rows=load('results/E090/v1/'+lang+'/summary.json')
 for arm in ['PREFIX','BALANCED','BIBLE']:
  rr=[next(r for r in rows if r['arm']==arm and r['position']==p) for p in ['PREFIX','MIDDLE','TAIL']];ys=[100*r['bigram_correct']/r['n'] for r in rr];ax.plot(range(3),ys,marker='o',linewidth=2,color=colors[arm],label=arm.title()+' fitting')
 ax.set_xticks(range(3),['Beginning','Middle','Ending']);ax.set_ylim(0,100);ax.set_title(title);ax.grid(axis='y',alpha=.2);ax.set_xlabel('Position within reserved source groups');ax.spines[['top','right']].set_visible(False)
axes[0].set_ylabel('Correct known-key words (%)');axes[1].legend(loc='lower left',frameon=False);fig.suptitle('Fitting-source effects depend on passage position',fontsize=14);fig.text(.5,.01,'All models use 20,000 fitting words. Within-work groups; no language ranking or decipherment claim.',ha='center',fontsize=9);fig.tight_layout(rect=[0,.04,1,.94]);out=ROOT/'results/E090/v1/position_recovery.png';assert not out.exists();fig.savefig(out,dpi=170);plt.close(fig);print(out)
