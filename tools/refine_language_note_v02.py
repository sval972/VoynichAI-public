"""Preserved v0.2 typography/figure refinement; no scientific result changes."""
import sys,re,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from tools.run_positional_inventory import load,sha,dump
old=ROOT/'papers/language_fingerprints/v0.1';paper=ROOT/'papers/language_fingerprints/v0.2';assert not paper.exists();paper.mkdir();(paper/'figures').mkdir();out=ROOT/'results/E062/v1';original=(old/'manuscript.md').read_text(encoding='utf-8');lines=[]
for line in original.splitlines():
 if 'http' not in line and not line.startswith('!['):
  line=line.replace('v0.1','DRAFT_VERSION_PLACEHOLDER');line=re.sub(r'([a-z])([0-9])',r'\1 \2',line);line=line.replace('DRAFT_VERSION_PLACEHOLDER','v0.2')
 line=line.replace("The user's Hebrew and juniper clues",'Reported Hebrew and juniper clues').replace('Linguistics4:75','Linguistics 4:75').replace('DOI10.1162','DOI 10.1162')
 lines.append(line)
(paper/'manuscript.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');(paper/'READINESS.md').write_text((old/'READINESS.md').read_text(encoding='utf-8').replace('v0.1','v0.2')+'\nVersion0.1 remains preserved. Version0.2 changes typography and legend contrast only; numerical results and inference limits are unchanged.\n',encoding='utf-8');tables=load('results/E062/v1/tables.json');metrics=tables['metrics'];gaps=tables['gaps']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.unicode_minus':False})
fig,(ax,bx)=plt.subplots(1,2,figsize=(10,4.0),gridspec_kw={'width_ratios':[1,1.1]});x=np.arange(2);methods=['ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY'];colors=['#155f78','#c37c25','#3d7960'];labels=['Joint pattern','Ranked frequency','Length only']
for j,method in enumerate(methods):
 values=[next(r[method] for r in metrics if r['batch']==batch and r['panel']=='PRIMARY') for batch in ['B055','B057']];bars=ax.bar(x+(j-1)*.23,values,.23,color=colors[j],label=labels[j])
 for bar,v in zip(bars,values):ax.text(bar.get_x()+bar.get_width()/2,v+.4,str(v),ha='center',fontsize=9)
ax.set_xticks(x,['Earlier batch','Later batch']);ax.set_ylim(0,36);ax.set_yticks([0,8,16,24,32]);ax.set_ylabel('Correct nearest-language ranks / 32');ax.set_title('Strong closed-set ranking',loc='left',fontsize=11);ax.legend(frameon=True,facecolor='white',framealpha=.95,edgecolor='none',loc='lower left',fontsize=8);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
for i,batch in enumerate(['B055','B057']):
 hi=next(r['value'] for r in gaps if r['batch']==batch and r['metric']=='max_known');lo=next(r['value'] for r in gaps if r['batch']==batch and r['metric']=='min_absent');bx.plot([lo,hi],[i,i],color='#b54738',lw=3);bx.scatter([hi],[i],marker='o',color='#155f78',s=65,label='Farthest genuine match' if i==0 else None,zorder=3);bx.scatter([lo],[i],marker='x',color='#b54738',s=70,label='Closest absent-language match' if i==0 else None,zorder=3);bx.text(hi,i+.15,f'{hi:.4f}',ha='center',fontsize=8);bx.text(lo,i+.15,f'{lo:.4f}',ha='center',fontsize=8)
bx.set_yticks([0,1],['Earlier batch','Later batch']);bx.set_ylim(-.45,1.8);bx.set_xlim(0,.08);bx.set_xlabel('Original pattern distance (lower is closer)');bx.set_title('Calibration ranges overlap',loc='left',fontsize=11);bx.legend(frameon=False,loc='upper right',fontsize=7.5);bx.grid(axis='x',alpha=.15);fig.tight_layout(pad=1.6)
files=[]
for ext in ['png','svg']:
 p=paper/'figures'/('ranking_and_rejection.'+ext);fig.savefig(p,dpi=200,bbox_inches='tight');files.append(p.relative_to(ROOT).as_posix())
plt.close(fig);
dump(out/'edition_v02.json',dict(original_manuscript_sha256=sha(old/'manuscript.md'),refined_manuscript_sha256=sha(paper/'manuscript.md'),changes=['Insert missing spaces between prose and numbers','Remove conversational source framing','Improve figure legend contrast'],scientific_changes=False,figure_files=files,hashes={p:sha(p) for p in files},refiner_sha256=sha('tools/refine_language_note_v02.py')))
