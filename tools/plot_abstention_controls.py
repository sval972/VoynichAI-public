from pathlib import Path
import os,json
os.environ['MPLCONFIGDIR']=str(Path('cache/matplotlib').resolve())
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
O=Path('results/E138/v1');data=json.loads((O/'scores_and_decisions.json').read_text());summary=json.loads((O/'summary.json').read_text());fig,axs=plt.subplots(1,2,figsize=(10,4.2),sharey=True)
for ax,arm,title in zip(axs,['old','aspect'],['Independent-axis resize','Aspect-preserving resize']):
 z=data[arm];s=summary[arm];rng=np.random.default_rng(138)
 known=[min(x['distances']) for x in z['known']];unknown=[min(x['distances']) for x in z['unsupported'] if not x['gate_rejected']]
 ax.scatter(known,rng.uniform(-.12,.12,len(known)),s=10,alpha=.25,color='#2166ac',label='360 known shapes')
 ax.scatter(unknown,1+rng.uniform(-.06,.06,len(unknown)),s=45,color='#b2182b',marker='x',label='8 unsupported, gate passes')
 ax.axvline(s['tau'],color='#555555',linestyle='--',label='All-known retention cutoff')
 ax.set_title(title);ax.set_xlabel('Nearest-template squared pixel distance');ax.set_yticks([0,1],['Known','Unsupported']);ax.set_ylim(-.35,1.35);ax.grid(axis='x',alpha=.2);ax.text(.98,.08,str(s['unsupported_accepted'])+' false acceptance(s)',transform=ax.transAxes,ha='right',fontsize=10)
fig.legend(*axs[1].get_legend_handles_labels(),loc='lower center',ncol=3,fontsize=8);fig.suptitle('Known and unsupported score ranges overlap: neither cutoff is safe on this finite set');fig.tight_layout(rect=(0,.12,1,.97));fig.savefig(O/'distance_separation.png',dpi=160);plt.close(fig)