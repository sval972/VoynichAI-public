"""E014 raw edge MI under exact-word-conditioned variant reassignments."""
import os,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];os.environ['MPLCONFIGDIR']=str(R/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
b=R/'results/E014/v1';r=json.loads((b/'results.json').read_text());fig,axes=plt.subplots(1,2,figsize=(11.5,4.5));colors=['#496f9c','#238a76']
for ax,key,color,title in zip(axes,['W','WP'],colors,['Same expanded word','Same expanded word and page']):
 refs=json.loads((b/key/'references.json').read_text());values=[x['raw_mi'] for x in refs]
 if values:ax.hist(values,bins=18,color=color,alpha=.8,edgecolor='white')
 ax.axvline(r['observed_raw_mi'],color='#a83d32',linewidth=2,label='Observed abbreviation placement')
 ax.set_title(title,fontweight='bold');ax.set_xlabel('Raw neighboring-edge MI, bits/boundary');ax.set_ylabel('Reference count');ax.spines[['top','right']].set_visible(False);ax.ticklabel_format(axis='x',style='plain',useOffset=False)
fig.suptitle('Most raw edge association survives within-word variant reassignment',fontsize=14,fontweight='bold',y=.99)
handles,labels=axes[0].get_legend_handles_labels();fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.5,.92),frameon=False)
fig.text(.5,.085,'200 fixed reassignments per scheme; expanded sequence, whole token forms and source runs preserved.',ha='center',fontsize=10)
fig.text(.5,.025,'Only mutable variants are tested. W can alter 18,655 pairs; WP can alter 5,190 of 47,811. Reference distributions are not confidence intervals.',ha='center',fontsize=8.7,color='#444444')
fig.tight_layout(rect=[0,.15,1,.84]);fig.savefig(b/'variant_placement.png',dpi=150);fig.savefig(b/'variant_placement.svg');plt.close(fig)
print('E014 figure rendered')
