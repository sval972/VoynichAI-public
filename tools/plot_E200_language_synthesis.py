"""Plot only registered saved aggregate values; no corpus measurement."""
from pathlib import Path
import os,sys,json
ROOT=Path(__file__).resolve().parents[1];os.environ['MPLCONFIGDIR']=str(ROOT/'cache/matplotlib/E200');os.environ['TEMP']=str(ROOT/'cache/torch260_setup_tmp');os.environ['TMP']=os.environ['TEMP'];sys.path.insert(0,str(ROOT))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_positional_inventory import load,dump,sha
r=load(ROOT/'data/metadata/E200_preregistration.json');assert sha(ROOT/'experiments/E200_language_synthesis_protocol_v1.md')==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(ROOT/p)==h,p
O=ROOT/'papers/language_fingerprints/v0.3/figures';O.mkdir(parents=True,exist_ok=True);assert not (O/'recovered_source_and_allography.png').exists();D=load(ROOT/'results/E200/v1/figure_data.json');methods=['ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY'];labels=['Pattern','Frequency','Length'];colors=['#276c9a','#bd5b39','#5b8b48'];fig,axes=plt.subplots(1,2,figsize=(14,5.2),gridspec_kw={'width_ratios':[1,1.6]});plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
for ax,panel in zip(axes,('E194','E199')):
 groups=D[panel]['groups'];width=.24
 for j,(method,label,color) in enumerate(zip(methods,labels,colors)):
  values=[D[panel]['values'][g+'__'+method] for g in groups];xs=[i+(j-1)*width for i in range(len(groups))];bars=ax.bar(xs,values,width=width,color=color,label=label)
  for rect,value in zip(bars,values):ax.text(rect.get_x()+rect.get_width()/2,value+1.5,f'{value:.1f}',ha='center',va='bottom',fontsize=8,rotation=90 if panel=='E199' else 0)
 ax.set_ylim(0,110);ax.set_yticks([0,20,40,60,80,100]);ax.set_ylabel('Correct source IDs (% of 388 queries)');ax.set_xticks(list(range(len(groups))),D[panel]['labels']);ax.set_title(D[panel]['title'],fontweight='bold',fontsize=11);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);ax.spines[['top','right']].set_visible(False)
axes[0].legend(frameon=False,ncol=3,loc='upper center',bbox_to_anchor=(.5,-.15));axes[1].text(.5,-.22,'Query-only and both-sided operators are fixed; panels use different query roles.',transform=axes[1].transAxes,ha='center',fontsize=9);fig.subplots_adjust(left=.07,right=.99,top=.88,bottom=.25,wspace=.32)
for extension in ('png','svg'):fig.savefig(O/('recovered_source_and_allography.'+extension),dpi=150)
plt.close(fig);dump(ROOT/'results/E200/v1/figure_build.json',dict(status='pass',matplotlib_version=matplotlib.__version__,plotter_sha256=sha(__file__),figure_data_sha256=sha(ROOT/'results/E200/v1/figure_data.json'),figures={p.as_posix():sha(p) for p in O.glob('recovered_source_and_allography.*')},bars=21,source_measurements_rerun=False))
