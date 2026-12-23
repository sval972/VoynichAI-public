from pathlib import Path
import os
os.environ['MPLCONFIGDIR']=str(Path.cwd()/'cache/matplotlib')
import sys,json,math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E164/v1');assert load(O/'validation.json')['status']=='pass';assert not (O/'singleton_probability.png').exists();outputs=[json.loads(s) for s in (O/'outputs.jsonl').read_text().splitlines()];toy=[.4096,.5008,.0896];sel=[z for z in outputs if z['arm']=='paired_varied' and z['role']=='score_repetition' and z['base_index']=='background:40:Gaussian_noise:64'];sel=sorted(sel,key=lambda z:z['repeat']);assert [z['repeat'] for z in sel]==[1,2,4,8];fig,axes=plt.subplots(1,2,figsize=(10,4.7),constrained_layout=True);bars=axes[0].bar(['Empty','One character','Two characters'],toy,color=['#4477aa','#cc6677','#999999']);axes[0].set_ylim(0,.6);axes[0].set_ylabel('Exact transcript probability');axes[0].set_title('Toy example: 4 positions, each 80% blank',fontsize=11)
for b,v in zip(bars,toy):axes[0].text(b.get_x()+b.get_width()/2,v+.014,f'{100*v:.2f}%',ha='center',fontsize=10)
axes[0].tick_params(axis='x',labelsize=9);axes[0].text(.5,-.22,'Two possible labels per position; no image is being read.',transform=axes[0].transAxes,ha='center',fontsize=9)
axes[1].plot([z['repeat'] for z in sel],[z['best_singleton_logratio'] for z in sel],'o-',color='#cc6677');axes[1].axhline(0,color='#444444',linestyle='--',linewidth=1);axes[1].set_xticks([1,2,4,8]);axes[1].set_xlabel('Repetitions of the same 40-position score block');axes[1].set_ylabel('Best one-character log probability minus empty');axes[1].set_title('Fixed noisy block, paired varied model',fontsize=11);axes[1].text(.5,-.22,'Above zero: a one-character transcript beats silence.',transform=axes[1].transAxes,ha='center',fontsize=9);fig.savefig(O/'singleton_probability.png',dpi=170);plt.close(fig);dump(O/'figure_values.json',dict(toy_probabilities=toy,repetitions=[z['repeat'] for z in sel],singleton_logratios=[z['best_singleton_logratio'] for z in sel],selected_base='background:40:Gaussian_noise:64',selected_arm='paired_varied'))
