from pathlib import Path
import os,json
os.environ['MPLCONFIGDIR']=str(Path('cache/matplotlib').resolve())
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
O=Path('results/E139/v1');s=json.loads((O/'summary.json').read_text());fig,axs=plt.subplots(1,2,figsize=(8,3.5));labels=['Old resize','Aspect preserved'];colors=['#d95f02','#1b9e77']
axs[0].bar(labels,[100*s[a]['correct_acceptance_fraction'] for a in ['old','aspect']],color=colors);axs[0].axhline(90,color='black',linestyle='--');axs[0].set_ylabel('Correctly accepted (%)');axs[0].set_title('Known shapes (864 each)');axs[0].set_ylim(0,105)
axs[1].bar(labels,[s[a]['blank_rejected'] for a in ['old','aspect']],color=colors);axs[1].axhline(6,color='black',linestyle='--');axs[1].set_ylabel('Blank controls rejected');axs[1].set_title('Blank backgrounds (6 each)');axs[1].set_ylim(0,7)
for ax in axs:
 ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
for i,a in enumerate(['old','aspect']):axs[0].text(i,100*s[a]['correct_acceptance_fraction']+2,str(s[a]['correctly_accepted'])+'/864',ha='center');axs[1].text(i,s[a]['blank_rejected']+.12,str(s[a]['blank_rejected'])+'/6',ha='center')
fig.suptitle('Frozen synthetic transport: both registered joint requirements fail');fig.tight_layout();fig.savefig(O/'transport_summary.png',dpi=160);plt.close(fig)