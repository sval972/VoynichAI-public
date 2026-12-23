"""E062 evidence-only selector export and original aggregate figure."""
import sys,os
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from tools.run_positional_inventory import load,sha,dump,prior_checks
reg=load('data/metadata/E062_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
prior=prior_checks();out=ROOT/'results/E062/v1';paper=ROOT/'papers/language_fingerprints/v0.1';assert not out.exists() and not paper.exists();out.mkdir(parents=True);paper.mkdir(parents=True);(paper/'figures').mkdir();evidence=[]
def select(label,path,selector):
 value=load(path)
 for key in selector:value=value[key]
 evidence.append(dict(id=label,path=path,source_sha256=sha(path),selector=selector,value=value));return value
sorting=[]
for witness in ['ZL','IT']:
 for view in ['EVA_CODEPOINT','STA_CANONICAL']:
  key=witness+'|'+view;values={metric:select('sorting_'+key+'_'+metric,'results/E050/v1/results.json',['configurations',key,metric]) for metric in ['tokens','lower_bound','upper_bound','lower_fraction','upper_fraction']};sorting.append(dict(witness=witness,view=view,**values))
metrics=[];gaps=[]
for batch in ['B055','B057']:
 for panel in ['PRIMARY','FINAL_FOLDED','ABJAD','LITERAL']:
  row=dict(batch=batch,panel=panel)
  for method in ['ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY']:
   row[method]=select(batch+'_'+panel+'_'+method,'results/E061/v1/results.json',['configurations',batch+'|'+panel+'|'+method,'evaluation_summary','unique_correct'])
  agreement=load('results/E061/v1/results.json')['pattern_length_agreement'];idx=next(i for i,x in enumerate(agreement) if x['batch']==batch and x['panel']==panel and x['role']=='evaluation');row['agreement']=select(batch+'_'+panel+'_agreement','results/E061/v1/results.json',['pattern_length_agreement',idx,'same_unique']);metrics.append(row)
 for metric in ['max_known','min_absent']:
  value=select(batch+'_'+metric,'results/E061/v1/results.json',['configurations',batch+'|PRIMARY|ORIGINAL_PATTERN','calibration',metric]);gaps.append(dict(batch=batch,metric=metric,value=float(value)))
proxy=[]
for family in ['PARTITION','FREQUENCY','COMBINED']:
 correct=select('proxy_'+family,'results/E057/v1/results.json',['configurations','PRIMARY|'+family,'evaluation_summary','unique_correct']);zero=select('oracle_'+family,'results/E058/v1/results.json',['curves','E057|PRIMARY|'+family+'|evaluation','zero_error_max_correct']);target=select('oracle_target_'+family,'results/E058/v1/results.json',['curves','E057|PRIMARY|'+family+'|evaluation','target_minimum']);proxy.append(dict(family=family,correct=correct,zero_error=zero,target=target))
dump(out/'numeric_evidence.json',evidence);tables=dict(sorting=sorting,metrics=metrics,gaps=gaps,proxy=proxy);dump(out/'tables.json',tables)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.unicode_minus':False})
fig,(ax,bx)=plt.subplots(1,2,figsize=(10,4.0),gridspec_kw={'width_ratios':[1,1.1]});x=np.arange(2);methods=['ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY'];colors=['#155f78','#c37c25','#3d7960'];labels=['Joint pattern','Ranked frequency','Length only']
for j,method in enumerate(methods):
 values=[next(r[method] for r in metrics if r['batch']==batch and r['panel']=='PRIMARY') for batch in ['B055','B057']];bars=ax.bar(x+(j-1)*.23,values,.23,color=colors[j],label=labels[j])
 for bar,v in zip(bars,values):ax.text(bar.get_x()+bar.get_width()/2,v+.4,str(v),ha='center',fontsize=9)
ax.set_xticks(x,['Earlier batch','Later batch']);ax.set_ylim(0,36);ax.set_yticks([0,8,16,24,32]);ax.set_ylabel('Correct nearest-language ranks / 32');ax.set_title('Strong closed-set ranking',loc='left',fontsize=11);ax.legend(frameon=False,loc='lower left',fontsize=8);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
for i,batch in enumerate(['B055','B057']):
 hi=next(r['value'] for r in gaps if r['batch']==batch and r['metric']=='max_known');lo=next(r['value'] for r in gaps if r['batch']==batch and r['metric']=='min_absent');bx.plot([lo,hi],[i,i],color='#b54738',lw=3);bx.scatter([hi],[i],marker='o',color='#155f78',s=65,label='Farthest genuine match' if i==0 else None,zorder=3);bx.scatter([lo],[i],marker='x',color='#b54738',s=70,label='Closest absent-language match' if i==0 else None,zorder=3);bx.text(hi,i+.15,f'{hi:.4f}',ha='center',fontsize=8);bx.text(lo,i+.15,f'{lo:.4f}',ha='center',fontsize=8)
bx.set_yticks([0,1],['Earlier batch','Later batch']);bx.set_ylim(-.45,1.8);bx.set_xlim(0,.08);bx.set_xlabel('Original pattern distance (lower is closer)');bx.set_title('Calibration ranges overlap',loc='left',fontsize=11);bx.legend(frameon=False,loc='upper right',fontsize=7.5);bx.grid(axis='x',alpha=.15);fig.tight_layout(pad=1.6)
files=[]
for ext in ['png','svg']:
 p=paper/'figures'/('ranking_and_rejection.'+ext);fig.savefig(p,dpi=200,bbox_inches='tight');files.append(p.relative_to(ROOT).as_posix())
plt.close(fig);dump(out/'export.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),selectors=len(evidence),figure_files=files,hashes={p:sha(p) for p in files},exporter_sha256=sha('tools/export_language_methods_note.py'),new_corpus_computation=False));print('exported',len(evidence),'selectors')
