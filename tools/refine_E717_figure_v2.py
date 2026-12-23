from pathlib import Path
from datetime import datetime,timezone
import os,sys,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
os.environ['MPLCONFIGDIR']=str(Path('cache/matplotlib/E717').resolve())
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=Path('papers/boundary_prediction/v0.2');dest=out/'inventory_and_information_v2.png';assert not dest.exists()
points=load('results/E717/v2/figure_points.json');configs=load('results/E712/v1/configurations.json')
fig,axes=plt.subplots(2,1,figsize=(12,7.6),sharex=True)
for p in points:
    axes[p['panel']].scatter(p['x'],p['value'],color={'FREE':'#cf7b20','FIXED_EDGE':'#168585'}[p['mode']],s=48,label=p['mode'] if p['panel']==0 and p['configuration']==configs[0]['configuration'] else None,zorder=3)
axes[0].set_title('Coarse END/START meeting rate: observed minus exact reference expectation',fontsize=11)
axes[0].set_ylabel('Percentage points')
axes[1].set_title('Fine endpoint identity: observed total MI minus mean reference MI',fontsize=11)
axes[1].set_ylabel('Bits per boundary')
for ax in axes:
    ax.axhline(0,color='#555555',lw=.7);ax.grid(axis='y',alpha=.2);ax.set_ylim(bottom=-.04 if ax is axes[0] else -.003)
axes[1].set_xticks(range(8),['\n'.join(c['configuration'].replace('|strict-v1','').split('|')) for c in configs],fontsize=9)
fig.suptitle('Same-word references separate coarse rates from fine ordering information',fontsize=13)
fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.94),frameon=False,ncol=2)
fig.text(.5,.012,'Strict TRAIN views overlap. Source-bound point contrasts; no confidence intervals or causal explained fractions.',ha='center',fontsize=9)
fig.tight_layout(rect=[0,.05,1,.90]);fig.savefig(dest,dpi=160);plt.close(fig)
old=out/'manuscript_build_v2.md';assert not old.exists();shutil.copyfile(out/'manuscript.md',old)
text=(out/'manuscript.md').read_text(encoding='utf8');assert text.count('inventory_and_information_v1.png')==1
(out/'manuscript.md').write_text(text.replace('inventory_and_information_v1.png','inventory_and_information_v2.png'),encoding='utf8')
dump(Path('results/E717/v2/figure_revision.json'),dict(utc=datetime.now(timezone.utc).isoformat(),reason='v1 legends overlap right-hand points in both panels; move one shared legend outside axes.',points_unchanged=True,source_points_sha256=sha('results/E717/v2/figure_points.json'),original_png_sha256=sha(out/'inventory_and_information_v1.png'),revised_png_sha256=sha(dest),original_compiled_manuscript=old.as_posix()))
