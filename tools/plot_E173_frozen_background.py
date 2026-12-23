"""Render all frozen E173 constructions; no threshold fitting or case omission."""
from pathlib import Path
import os,json
os.environ['MPLCONFIGDIR']=str(Path.cwd()/'cache/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
O=Path('results/E173/v1');assert json.loads((O/'validation.json').read_text())['status']=='pass';p=O/'frame_and_sequence_preferences.png';assert not p.exists();A=[json.loads(s) for s in (O/'matrix_audits.jsonl').read_text().splitlines()];assert len(A)==320
arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');fig,axes=plt.subplots(2,2,figsize=(11,8),sharex=True,sharey=True);points=[]
for arm,ax in zip(arms,axes.flat):
 rows=[z for z in A if z['arm']==arm];assert len(rows)==80
 for nonempty,color,label in ((False,'#2166ac','Empty beam answer'),(True,'#b2182b','Nonempty beam answer')):
  S=[z for z in rows if (next(t for t in z['selected_transcripts'] if t['mode']=='beam32')['decoded_length']>0)==nonempty]
  ax.scatter([z['minimum_blank_minus_best_other'] for z in S],[z['maximum_singleton_log_ratio'] for z in S],s=35,c=color,alpha=.7,label=label,zorder=3)
 ax.axhline(0,color='#444444',linestyle='--',linewidth=1);ax.axvline(0,color='#444444',linestyle='--',linewidth=1);ax.set_title(arm.replace('_',' '));ax.grid(alpha=.18);ax.set_xlabel('Smallest blank minus other logit margin');ax.set_ylabel('Largest log P(single label) / P(empty)')
 for z in rows:points.append(dict(arm=arm,index=z['index'],x=z['minimum_blank_minus_best_other'],y=z['maximum_singleton_log_ratio'],beam_nonempty=next(t for t in z['selected_transcripts'] if t['mode']=='beam32')['decoded_length']>0))
axes[0,0].legend(loc='best',fontsize=9);fig.suptitle('E173: local blank preference and complete one-label probability',fontsize=14);fig.text(.5,.012,'All 80 constructions per arm retained. Duplicate rasters can overlap. Scores are not glyph truth or calibrated confidence.',ha='center',fontsize=9);fig.tight_layout(rect=(0,.035,1,.95));fig.savefig(p,dpi=160);plt.close(fig);(O/'figure_points.json').write_text(json.dumps(points,indent=2)+'\n');print(p.as_posix())
