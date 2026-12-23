"""E048 evidence-only tables and original numerical figures from frozen selectors."""
import sys,os,json,math
from pathlib import Path
from fractions import Fraction
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E048/v1';assert not out.exists();reg=load('data/metadata/E048_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['selector_plan'])==reg['selector_plan_sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256'];prior=prior_checks();plan=load(reg['selector_plan']);out.mkdir(parents=True);paper=ROOT/'papers/terminal_mechanisms/v0.1';paper.mkdir(parents=True);figs=paper/'figures';figs.mkdir();evidence=[]
for s in plan['selectors']:
 assert sha(s['path'])==plan['source_hashes'][s['path']];value=load(s['path'])
 for key in s['selector']:value=value[key]
 evidence.append(dict(s,source_sha256=sha(s['path']),value=value))
dump(out/'numeric_evidence.json',evidence);by={s['id']:s['value'] for s in evidence};generator=[]
for i in range(6):generator.append(dict(variant=by[f'generator_{i}_variant'],seed=by[f'generator_{i}_seed'],words=by[f'generator_{i}_words'],m_words=by[f'generator_{i}_m_words'],rate=float(Fraction(by[f'generator_{i}_m_rate']))))
native=[];reversal=[]
for source in ['ZL','IT']:
 q=by[f'density_{source}_ALL_EVA_mean_folio_bpc']['Q']
 for model,label in [('RM_LINE','r/m'),('LM_LINE','l/m'),('IIN_M_LINE','iin/m'),('M_LINE','Unpaired m')]:
  values=by[f'control_{source}_mean_folio_bpc'];native.append(dict(source=source,model=model,label=label,gain_bpc=q-values[model]))
 for key,label in [('mean_folio_bpc','Equal folio mean'),('weighted_bpc','All characters pooled')]:
  values=by[f'control_{source}_{key}'];reversal.append(dict(source=source,aggregation=key,label=label,gain_bpc=values['RM_LINE']-values['M_LINE']))
plotdata=dict(generator=generator,native=native,reversal=reversal);dump(out/'figure_data.json',plotdata)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.unicode_minus':False,'figure.facecolor':'white','axes.facecolor':'white','savefig.facecolor':'white'})
colors={'ZL':'#1d617a','IT':'#bd641b'};exports=[]
def save(fig,name,title):
 fig.tight_layout(pad=1.5);files=[]
 for ext in ['png','svg']:
  path=figs/(name+'.'+ext);fig.savefig(path,dpi=200,bbox_inches='tight');files.append(path.relative_to(ROOT).as_posix())
 preview=ROOT/'results/E048/v1'/ (name+'_preview.jpg');fig.savefig(preview,dpi=105,bbox_inches='tight',format='jpg');plt.close(fig);exports.append(dict(name=name,title=title,files=files,preview=preview.relative_to(ROOT).as_posix()))
fig,ax=plt.subplots(figsize=(8,4.5));labels=['Original lookup','Full lookup disabled','Four r/l routes disabled'];variants=['BASE','IDENTITY','BLOCK_LR'];x=np.arange(3)
for j,seed in enumerate([19,55]):
 vals=[next(r['rate'] for r in generator if r['seed']==seed and r['variant']==v)*100 for v in variants];bars=ax.bar(x+(j-.5)*.32,vals,.32,label='Seed '+str(seed),color=['#1d617a','#bd641b'][j])
 for bar,value in zip(bars,vals):ax.text(bar.get_x()+bar.get_width()/2,value+.13,f'{value:.2f}%',ha='center',va='bottom',fontsize=9)
ax.set_xticks(x,labels);ax.set_ylim(0,8.5);ax.set_ylabel('Words ending in m (%)');ax.set_title('Terminal lookup interventions change generated m supply',loc='left',pad=15);ax.legend(frameon=False);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True);save(fig,'figure1_generator','Generated whole-output word rates; two fixed trajectories')
fig,ax=plt.subplots(figsize=(8,4.5));labels=['r/m','l/m','iin/m','Unpaired m'];x=np.arange(4)
for j,source in enumerate(['ZL','IT']):
 vals=[next(r['gain_bpc'] for r in native if r['source']==source and r['label']==label)*1000 for label in labels];bars=ax.bar(x+(j-.5)*.32,vals,.32,label=source,color=colors[source])
 for bar,value in zip(bars,vals):ax.text(bar.get_x()+bar.get_width()/2,value+.08,f'{value:.2f}',ha='center',va='bottom',fontsize=9)
ax.set_xticks(x,labels);ax.set_ylabel('Gain over Q (0.001 bits / character)');ax.set_ylim(0,6.7);ax.set_title('Several line-conditioned word densities improve prediction',loc='left',pad=15);ax.legend(frameon=False);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True);save(fig,'figure2_native','Equal-folio mean; correlated witnesses, adaptive development')
fig,ax=plt.subplots(figsize=(8,4.5));labels=['Equal folio mean','All characters pooled'];x=np.arange(2)
for j,source in enumerate(['ZL','IT']):
 vals=[next(r['gain_bpc'] for r in reversal if r['source']==source and r['label']==label)*1000 for label in labels];bars=ax.bar(x+(j-.5)*.26,vals,.26,label=source,color=colors[source])
 for bar,value in zip(bars,vals):ax.text(bar.get_x()+bar.get_width()/2,value+(.08 if value>=0 else -.08),f'{value:+.3f}',ha='center',va='bottom' if value>=0 else 'top',fontsize=10)
ax.axhline(0,color='#333333',linewidth=.8);ax.set_xticks(x,labels);ax.set_ylim(-2.15,1.15);ax.set_ylabel('RM_LINE to M_LINE gain (0.001 bits / character)');ax.set_title('Averaging reverses the apparent model preference',loc='left',pad=15);ax.legend(frameon=False,loc='lower right');ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True);save(fig,'figure3_aggregation','Positive favors unpaired m; negative favors r/m')
dump(out/'export.json',dict(status='exported',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),selector_count=len(evidence),protocol_sha256=reg['sha256'],selector_plan_sha256=reg['selector_plan_sha256'],script_sha256=sha('tools/export_terminal_paper.py'),figures=exports,hashes={p:sha(p) for e in exports for p in e['files']+[e['preview']]},new_native_computation=False));print('Exported',len(evidence),'selectors and',len(exports),'figures')
