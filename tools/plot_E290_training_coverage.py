from pathlib import Path
import json,os
os.environ.setdefault('MPLCONFIGDIR',str(Path.cwd()/'cache/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
old=json.loads(Path('results/E280/v1/summary.json').read_text());new=json.loads(Path('results/E290/v1/summary.json').read_text());O=Path('results/E290/v1');fig,axes=plt.subplots(1,2,figsize=(11.8,4.8))
x=list(range(5));axes[0].bar([i-.18 for i in x],new['old_positive_unit_counts'],.36,label='100 fitting occurrences/fold',color='#557ba6');axes[0].bar([i+.18 for i in x],new['expanded_positive_unit_counts'],.36,label='1,000 fitting occurrences/fold',color='#d68a42');axes[0].set_xticks(x,[str(i) for i in x]);axes[0].set_xlabel('Held-page development fold');axes[0].set_ylabel('Units present as raw substrings');axes[0].set_ylim(0,25);axes[0].set_title('Coverage grows, remains incomplete');axes[0].legend(fontsize=8,loc='upper left')
for i,a,b in zip(x,new['old_positive_unit_counts'],new['expanded_positive_unit_counts']):axes[0].text(i-.18,a+.4,str(a),ha='center',fontsize=9);axes[0].text(i+.18,b+.4,str(b),ha='center',fontsize=9)
ratios=[new['training_occurrences']/old['training_occurrences'],new['groups']/old['groups'],new['total_candidate_bindings']/old['total_candidate_bindings']];bars=axes[1].bar(['Occurrences','Distinct raw\nstrings','Candidate\nbindings'],ratios,color=['#a9bfd5','#7da6bd','#447a96']);axes[1].set_ylabel('Size relative to the original 100/fold sample');axes[1].set_ylim(0,12);axes[1].set_title('Complete inference grows more slowly')
for bar,value in zip(bars,ratios):axes[1].text(bar.get_x()+bar.get_width()/2,value+.2,f'{value:.2f}×',ha='center')
for ax in axes:ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
fig.suptitle('E290: expanded historical raw-training census',fontsize=14);fig.text(.5,.02,'Substring availability is not marker segmentation or a discovered meaning. Five folds overlap; this is exposed development.',ha='center',fontsize=9);fig.tight_layout(rect=(0,.065,1,.94));fig.savefig(O/'training_coverage.png',dpi=180);plt.close(fig)
print(dict(status='plot saved',path=str(O/'training_coverage.png')))
