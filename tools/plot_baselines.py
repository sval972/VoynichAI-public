"""Optional publication-style static figure of the E002 training pilot."""
import json
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR']=str(ROOT/'.cache/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=json.loads((ROOT/'results/E002_training_baselines.json').read_text('utf-8'))
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(9,4.6),layout='constrained')
colors={'ZL':'#22577A','IT':'#C16D2C'}
for source,offset in [('ZL',.12),('IT',-.12)]:
    p=r['witnesses'][source]['position']
    vals=[p['endpoints'][k] for k in ['first_minus_interior','last_minus_interior']]
    effect=[v['effect_eva_codepoints'] for v in vals]
    lower=[x-v['folio_bootstrap_95_interval'][0] for x,v in zip(effect,vals)]
    upper=[v['folio_bootstrap_95_interval'][1]-x for x,v in zip(effect,vals)]
    ax.errorbar(effect,[1+offset,0+offset],xerr=[lower,upper],fmt='o',capsize=4,color=colors[source],label=f'{source}: {p["lines"]:,} loci / {p["folio_groups"]} folio groups')
ax.axvline(0,color='#555555',linestyle='--',linewidth=1)
ax.set_yticks([0,1],['Last minus interior','First minus interior'])
ax.set_xlabel('Mean within-locus length difference (EVA codepoints)')
ax.set_ylim(-.5,1.5)
ax.grid(axis='x',alpha=.18)
ax.legend(loc='lower right',frameon=False)
fig.suptitle('Line-edge length patterns in the training subset',fontweight='bold')
ax.set_title('Strict eligible loci; 95% folio bootstrap intervals; witnesses are correlated',fontsize=10,pad=15)
fig.savefig(ROOT/'results/E002_line_position.png',dpi=180)
fig.savefig(ROOT/'results/E002_line_position.svg')
print('Saved static PNG and SVG figures.')
