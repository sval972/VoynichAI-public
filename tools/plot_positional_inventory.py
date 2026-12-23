"""Render saved E030 counts; no new native analysis or fitting."""
import json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=json.loads((ROOT/'results/E030/v1/results.json').read_text())['configurations']
fig,axes=plt.subplots(1,2,figsize=(12,5.4),gridspec_kw={'width_ratios':[1.6,1]})
colors={'ZL':'#087f8c','IT':'#ba4b24'}
letters=sorted({u['unit'] for s in ('ZL','IT') for u in R[s+'|strict-v1|witness_matched|EVA']['units'] if u['occurrences']})
for s,offset in [('ZL',-.13),('IT',.13)]:
 v=R[s+'|strict-v1|witness_matched|EVA'];lookup={u['unit']:u for u in v['units']}
 for j,u in enumerate(letters):
  a=lookup[u]
  if a['occurrences']:
   axes[0].scatter(j+offset,a['p_final_given_unit']*100,s=30,facecolors=colors[s] if a['classification']!='insufficient_support' else 'white',edgecolors=colors[s],label=s if j==0 else None,zorder=3)
 vals=[]
 for role in ('first','interior','last'):
  pairs=[a for a in v['rm_final_pair'] if a['line_role']==role]
  m=sum(a['m_final'] for a in pairs);both=sum(a['r_final']+a['m_final'] for a in pairs)
  vals.append(m/both*100)
 axes[1].bar([j+offset for j in range(3)],vals,width=.25,color=colors[s],label=s)
 for j,value in enumerate(vals):axes[1].text(j+offset,value+1.5,f'{value:.1f}',ha='center',va='bottom',fontsize=8,color=colors[s])
axes[0].set_xticks(range(len(letters)),letters);axes[0].set_ylim(-3,105)
axes[0].set_ylabel('Occurrences at token end (%)')
axes[0].set_title('All observed EVA characters\nSame 679 strict eligible loci',loc='left',fontsize=12)
axes[0].text(.01,-.19,'Hollow markers: below registered support floor.\nCharacters are transcription labels, not decoded sounds.',transform=axes[0].transAxes,fontsize=9,va='top')
axes[1].set_xticks(range(3),['First token','Interior token','Last token']);axes[1].set_ylim(0,100)
axes[1].set_ylabel('m among token-final {r, m} (%)')
axes[1].set_title('Preselected r/m candidate\nLine position changes their balance',loc='left',fontsize=12)
axes[1].legend(frameon=False,title='Transcription')
for ax in axes:ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);ax.spines[['top','right']].set_visible(False)
fig.suptitle('E030: word endings and line endings are different signals',fontsize=16,x=.06,ha='left')
fig.text(.06,.015,'Training-only descriptive audit. Overlapping witnesses; no significance, allography, or language-identification claim.',fontsize=9)
fig.subplots_adjust(top=.79,bottom=.24,left=.065,right=.98,wspace=.3)
output=ROOT/'results/E030/v1/positional_summary.png'
if output.exists():raise FileExistsError('Preserve the original E030 figure; choose a new path for a new version.')
fig.savefig(output,dpi=110)
plt.close(fig)
print('Saved E030 positional_summary.png')
