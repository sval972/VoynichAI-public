from pathlib import Path
import os,json
root=Path.cwd();os.environ['MPLCONFIGDIR']=str(root/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
rows=json.loads((root/'results/E104/v1/summary.json').read_text());fig,ax=plt.subplots(figsize=(9,4.8),layout='constrained')
for i,r in enumerate(rows):
 ax.plot([r['reference_min'],r['reference_max']],[i,i],color='#99a7b6',lw=5,solid_capstyle='round')
 ax.plot(r['reference_mean'],i,'o',color='#44576b',ms=6)
 ax.plot(r['actual_gain'],i,'D',color='#087e8b',ms=8)
ax.axvline(0,color='#222222',lw=.8);ax.set_yticks(range(6),['Voynich IT / EVA','Voynich IT / STA','Voynich ZL / EVA','Voynich ZL / STA','Latin source','English source']);ax.invert_yaxis();ax.set_xlabel('CTX loss minus EDGE loss (bits per boundary)');ax.set_title('Negative raw gain can still exceed conditional references',loc='left',fontsize=13,pad=18);ax.grid(axis='x',alpha=.15);ax.spines[['top','right','left']].set_visible(False)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([],[],marker='D',color='none',markerfacecolor='#087e8b',markeredgecolor='#087e8b',label='Actual'),Line2D([],[],marker='o',color='#99a7b6',markerfacecolor='#44576b',markeredgecolor='#44576b',lw=5,label='Reference mean and full range')],loc='lower right',frameon=False)
fig.text(.01,-.045,'Five fixed development folds, first draw only. Range of 99 references is not a confidence interval.',fontsize=9,color='#444444');fig.savefig(root/'results/E104/v1/gain_reference.png',dpi=170,bbox_inches='tight');plt.close(fig)
