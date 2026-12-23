"""Plot E020's conservative support losses and fixed thresholds."""
import os,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];os.environ['MPLCONFIGDIR']=str(R/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
b=R/'results/E020/v1';s=json.loads((b/'summary.json').read_text(encoding='utf-8'));c=s['counts']
fig,axes=plt.subplots(1,2,figsize=(12.5,5.7),gridspec_kw={'width_ratios':[1.35,1]})
labels=['Tokens in reconstructed blocks','Eligible paired interior tokens','In supported source groups','Tokens used in four-word windows'];vals=[c['tokens_before_trimming'],c['eligible_paired_tokens'],c['group_supported_paired_tokens'],4*s['windows']]
axes[0].barh(range(4),vals,color=['#176c91','#557f66','#557f66','#a54830']);axes[0].set_yticks(range(4),labels);axes[0].invert_yaxis();axes[0].set_xlim(0,4500)
for i,v in enumerate(vals):axes[0].text(v+45,i,str(v),va='center')
axes[0].set_title('Coverage after frozen exclusions',fontweight='bold');axes[0].set_xlabel('Paired token positions')
vals=[s['windows'],256];axes[1].bar(['Observed','S2 minimum'],vals,color=['#a54830','#b5bbc0']);axes[1].set_ylim(0,300)
for i,v in enumerate(vals):axes[1].text(i,v+7,str(v),ha='center')
axes[1].set_title('Four-word window support',fontweight='bold');axes[1].set_ylabel('Windows')
fig.suptitle('The conservative extraction does not support the planned prediction experiment',fontsize=14,fontweight='bold',y=.98)
fig.text(.5,.095,'239 of 256 cases pass role validation. Only 23 nonoverlapping windows survive in 18 source groups.',ha='center',fontsize=10)
fig.text(.5,.05,'S1, S2 and S3 all fail. Short-run tails account for 852 eligible grouped tokens that cannot form a four-word window.',ha='center',fontsize=9.5)
fig.tight_layout(rect=[0,.15,1,.94]);fig.savefig(b/'extraction_support.png',dpi=150);fig.savefig(b/'extraction_support.svg');plt.close(fig)
