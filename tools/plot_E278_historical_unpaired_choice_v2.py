from pathlib import Path
import os,json,hashlib,sys
root=Path.cwd();os.environ['MPLCONFIGDIR']=str(root/'cache/matplotlib/E278');os.environ['TEMP']=os.environ['TMP']=str(root/'cache/torch260_setup_tmp')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def j(p):return json.loads((root/p).read_text(encoding='utf-8'))
def h(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
new=j('results/E278/v1/summary.json');old=j('results/E272/v1/summary.json');v=j('results/E278/v1/validation.json');assert v['status']=='pass'
out=root/'results/E278/v1';assert not (out/'unpaired_rates_comparison_v2.png').exists()
groups=[new['groups']['UNIFORM'],new['groups']['LATENT'],old['groups']['OPPORTUNITY_POSITION']['LEX90_M2_10']]
names=['Uniform\npooled','Learned rates\npooled','Supervised\nposition'];changed=[g['CHANGED']['exact'] for g in groups];overall=[g['ALL']['exact'] for g in groups];losses=[g['ALL']['finite_canonical_metrics']['bits_per_surface'] for g in groups]+[groups[1]['ALL']['finite_RAW_metrics']['bits_per_surface']]
fig,axes=plt.subplots(1,2,figsize=(12.6,4.5));colors=['#8b9aad','#3279ae','#746ab0']
axes[0].bar(names,changed,color=colors)
for i,(n,a) in enumerate(zip(changed,overall)):axes[0].text(i,n+1,f'{n}/181\nall: {a}/500',ha='center',fontsize=10)
axes[0].set_ylim(0,196);axes[0].set_ylabel('Abbreviated words recovered exactly');axes[0].set_title('Recovery with known language and rule inventory',fontsize=11)
axes[1].bar(['Uniform\nrates','Latent\nrates','Supervised\nposition','Direct\nRAW'],losses,color=colors+['#40876b'])
for i,n in enumerate(losses):axes[1].text(i,n+.16,f'{n:.2f}',ha='center',fontsize=10)
axes[1].set_ylim(0,20);axes[1].set_ylabel('Bits per observed word; lower is better');axes[1].set_title('Prediction on the same 499 finite-support words',fontsize=11)
for ax in axes:ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.16);ax.set_axisbelow(True)
fig.suptitle('Old Norse development control: partial removal of annotation supervision',fontsize=12)
fig.text(.5,.035,'One unsupported original retains infinite full-set loss. Training budgets and model capacities differ.\nAll models use supplied source information; these are not Voynich readings.',ha='center',fontsize=9)
fig.subplots_adjust(bottom=.24,top=.82,wspace=.38);p=out/'unpaired_rates_comparison_v2.png';fig.savefig(p,dpi=170);plt.close(fig)
record=dict(status='generated',runtime=sys.executable,Python_version=sys.version,matplotlib_version=matplotlib.__version__,plot_sha256=h(p.relative_to(root).as_posix()),input_hashes={x:h(x) for x in ['results/E278/v1/summary.json','results/E272/v1/summary.json','results/E278/v1/validation.json']},plotted_values=dict(changed=changed,overall=overall,bits=losses),complete_support_warning=True,known_source_and_capacity_limit_caption=True,script_sha256=h('tools/plot_E278_historical_unpaired_choice_v2.py'))
(out/'plot_provenance_v2.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8');print(dict(status='generated',path=str(p)))
