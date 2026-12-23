from pathlib import Path
import os,json,hashlib,sys,platform
from fractions import Fraction
ROOT=Path.cwd();os.environ['MPLCONFIGDIR']=str(ROOT/'cache/matplotlib_E276')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
O=ROOT/'results/E276/v1';s=json.loads((O/'summary.json').read_text(encoding='utf-8'))['corpora']['TWO_TOPIC'];assert not (O/'order_information.png').exists()
def F(d):return float(Fraction(d['numerator'],d['denominator']))
vectors=[[11+i,1] for i in range(3)]+[[1,11+i] for i in range(3)]
ref=s['reference'];alt=s['alternating'];p=[v[0]/sum(v) for v in vectors]
fig,axes=plt.subplots(1,3,figsize=(12,3.8),gridspec_kw={'width_ratios':[1.2,1.2,.9]});colors=['#284d7c','#c86827']
for row,label,c,style in [(ref,'One switch',colors[0],'-'),(alt,'Five switches',colors[1],'--')]:axes[0].plot(range(1,7),[p[i] for i in row['order']],style,marker='o',color=c,label=label,linewidth=2)
axes[0].set(title='Known page order differs',xlabel='Position in generated sequence',ylabel='Share of payload type 1',ylim=(-.05,1.05));axes[0].legend(frameon=False)
values=[F(q) for q in s['profile_values']]
axes[1].plot(range(1,16),values,color=colors[0],linewidth=3,label='One switch')
axes[1].plot(range(1,16),values,'--',color=colors[1],linewidth=2,label='Five switches')
axes[1].set(title='Ranked pair list is identical',xlabel='Descending rank (all 15 pairs)',ylabel='Squared cosine similarity',ylim=(-.05,1.05));axes[1].legend(frameon=False)
means=[F(ref['adjacent_squared_cosine_mean']),F(alt['adjacent_squared_cosine_mean'])]
axes[2].bar(['One switch','Five switches'],means,color=colors,width=.6)
for i,m in enumerate(means):axes[2].text(i,m+.025,f'{m:.4f}',ha='center',fontsize=10)
axes[2].set(title='Adjacency retains order',ylabel='Mean adjacent squared cosine',ylim=(0,1.05))
for ax in axes:ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
fig.suptitle('Generated control: ranking similarities discards sequence information',fontsize=13)
fig.text(.5,.015,'Artificial count vectors; no manuscript data or historical chronology. Squared cosine is used throughout.',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.045,1,.94));fig.savefig(O/'order_information.png',dpi=170);fig.savefig(O/'order_information.pdf');plt.close(fig)
(O/'figure_provenance.json').write_text(json.dumps(dict(source_summary_sha256=hashlib.sha256((O/'summary.json').read_bytes()).hexdigest(),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),display_only_no_new_estimator=True,order_labels=ref['order'],alternating_labels=alt['order'],python_executable=sys.executable,python_version=platform.python_version(),matplotlib_version=matplotlib.__version__,existing_system_runtime_no_install=True),indent=2)+'\n',encoding='utf-8')
print(dict(status='plotted'))
