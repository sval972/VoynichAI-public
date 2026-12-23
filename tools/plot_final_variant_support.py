"""Plot frozen E031 support counts; does not estimate an effect."""
import json,os
from pathlib import Path
R=Path(__file__).resolve().parents[1];os.environ['MPLCONFIGDIR']=str(R/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=R/'results/E031/v1/support_summary.png'
if out.exists():raise FileExistsError('Preserve original figure')
v=json.loads((R/'results/E031/v1/results.json').read_text())['configurations']
fig,axs=plt.subplots(1,2,figsize=(12,5.2),sharey=True)
for ax,panel,title in zip(axs,['ALL_EVA','STA_STANDALONE'],['All eligible EVA candidates','Compatible standalone STA variants']):
 for source,offset,color in [('ZL',-.18,'#087f8c'),('IT',.18,'#ba4b24')]:
  values=[v[f'{source}|strict-v1|witness_matched|{panel}|{scope}']['variable_occurrences'] for scope in ['BASE','BASE_FOLIO','BASE_FOLIO_PARAGRAPH']]
  ax.bar([i+offset for i in range(3)],values,width=.33,color=color,label=source)
  for i,n in enumerate(values):ax.text(i+offset,n+5,str(n),ha='center',fontsize=10,color=color)
 ax.axhline(100,linestyle='--',color='#555555',linewidth=1)
 ax.set_xticks(range(3),['Same base','Base + folio','Base + folio\n+ marker'])
 ax.set_title(title,fontsize=12,loc='left');ax.set_ylim(0,470)
 ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True);ax.spines[['top','right']].set_visible(False)
axs[0].set_ylabel('Occurrences in groups with variable table support')
axs[1].legend(frameon=False,title='Transcription')
fig.suptitle('E031: stricter matching leaves a much smaller comparison',x=.065,ha='left',fontsize=16)
fig.text(.065,.07,'Same 679 strict loci. Dashed line: 100-occurrence floor; other readiness gates also apply.\nA base is the literal preceding text, not a decoded stem. Counts overlap; no effect size or allograph identity is established.',fontsize=9)
fig.subplots_adjust(top=.81,bottom=.23,left=.075,right=.98,wspace=.13)
fig.savefig(out,dpi=110);plt.close(fig)
print('Saved support figure')
