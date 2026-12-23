"""Static scientific figure from immutable E003 aggregates; no new inference."""
import hashlib,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR']=str(ROOT/'.cache/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=ROOT/'results/E003/v1/results.json'
r=json.loads(p.read_text('utf-8'))['witnesses']['ZL']['paired_spacing']
fig,axes=plt.subplots(1,2,figsize=(9,4.4),sharey=True)
for ax,key,title in zip(axes,['first_minus_interior','last_minus_interior'],['Beginning token','Ending token']):
    for y,label in enumerate(['split_minus_join_common','split_minus_join_uncertain_only']):
        a=r[label]['left_summary']['mean_'+key];b=r[label]['right_summary']['mean_'+key]
        ax.plot([a,b],[y,y],color='#b2b2b2',lw=2,zorder=1)
        ax.scatter([a],[y],color='#166e9e',s=75,label='Split uncertain gaps' if y==0 else None,zorder=2)
        ax.scatter([b],[y],color='#bb4c23',marker='s',s=55,label='Join uncertain gaps' if y==0 else None,zorder=2)
        ax.annotate(f'{a:+.3f}',(a,y),xytext=(0,12),textcoords='offset points',ha='center',fontsize=10,color='#166e9e')
        ax.annotate(f'{b:+.3f}',(b,y),xytext=(0,-21),textcoords='offset points',ha='center',fontsize=10,color='#bb4c23')
    ax.axvline(0,color='#999999',ls='--',lw=1)
    ax.set_title(title,fontsize=13)
    ax.set_xlim(-.55,.8);ax.set_ylim(1.5,-.5)
    ax.set_xlabel('Endpoint minus interior mean\n(EVA codepoints)',fontsize=10)
    ax.spines[['top','right']].set_visible(False)
    ax.set_yticks([0,1],['Matched loci\nn = 1,211','Uncertain subset\nn = 529'])
fig.suptitle('Spacing policy changes the ending-token pattern',fontsize=15,y=.98)
axes[1].legend(loc='lower center',bbox_to_anchor=(-.15,-.43),ncol=2,frameon=False)
fig.text(.5,.015,'ZL training data; matched sets. Descriptive means, not glyph lengths or decoded words.',ha='center',fontsize=9)
fig.subplots_adjust(left=.16,right=.98,top=.83,bottom=.31,wspace=.2)
for ext in ['png','svg']:fig.savefig(ROOT/f'results/E003/v1/spacing_effects.{ext}',dpi=170)
plt.close(fig)
manifest={'source_result_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'matplotlib':matplotlib.__version__,'files':{f'spacing_effects.{e}':hashlib.sha256((ROOT/f'results/E003/v1/spacing_effects.{e}').read_bytes()).hexdigest() for e in ['png','svg']}}
(ROOT/'results/E003/v1/figure_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
