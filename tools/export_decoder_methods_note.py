"""E080 frozen-result selectors, tables and original summary figures."""
import sys,os,shutil,statistics
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E080/v1';paper=ROOT/'papers/decoder_controls/v0.1';assert not out.exists() and not paper.exists();reg=load('data/metadata/E080_preregistration.json')
for p,h in reg['input_hashes'].items():assert sha(p)==h
prior=prior_checks();out.mkdir(parents=True);(paper/'figures').mkdir(parents=True);evidence=[]
def select(label,path,selector):
 value=load(path)
 for k in selector:value=value[k]
 evidence.append(dict(id=label,path=path,source_sha256=sha(path),selector=selector,value=value));return value
def field(label,path,conditions,keys):
 rr=load(path);i=next(i for i,r in enumerate(rr) if all(r[k]==v for k,v in conditions.items()));return select(label,path,[i]+keys)
views=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];names=['Arabic','English','Hebrew','Latin'];tables={};lines=['| Stage | True-key hits | Wrong-key hits | Wrong-key gain | Gained hits | Lost hits |','|---|---:|---:|---:|---:|---:|']
for stage in ['estimation','evaluation1','evaluation2']:
 values=[field('counter_'+stage+'_'+k,'results/E073/v1/decompositions.json',dict(view='HE_FINAL',source='E072',stage=stage),[k]) for k in ['true_hits','selected_hits','hit_delta','gains','losses']];lines.append('| '+stage+' | '+' | '.join(map(str,values))+' |')
tables['counterexample']='\n'.join(lines);lines=['| View | Earlier correct key symbols | Type-weighted correct key symbols | Earlier correct words | Type-weighted correct words |','|---|---:|---:|---:|---:|']
for v,name in zip(views,names):
 vals=[]
 for metric in ['symbols','words']:
  for arm in ['O','U']:
   keys=['key_accuracy','correct_symbols'] if metric=='symbols' else ['counts','correct'];value=field('recovery_'+v+'_'+arm+'_'+metric,'results/E076/v1/evaluation.json',dict(view=v,arm=arm,selected=True,stage='evaluation'),keys)
   if metric=='symbols':size=field('alphabet_'+v+'_'+arm,'results/E076/v1/evaluation.json',dict(view=v,arm=arm,selected=True,stage='evaluation'),['key_accuracy','alphabet_size']);value=f'{value}/{size}'
   vals.append(str(value))
 lines.append('| '+name+' | '+' | '.join(vals)+' |')
tables['recovery']='\n'.join(lines);lines=['| View | Tied keys | Primary correct / emitted | Singleton correct / emitted | Wrong singleton words |','|---|---:|---:|---:|---:|'];unc=[]
for v,name in zip(views,names):
 nk=field('pool_'+v,'results/E077/v1/symbols.json',dict(view=v,arm='U'),['pool_keys']);r=dict(view=v);vals=[]
 for policy in ['primary','singleton']:
  for metric in ['correct','emitted','wrong']:
   r[policy+'_'+metric]=field('unc_'+v+'_'+policy+'_'+metric,'results/E077/v1/summary.json',dict(view=v,arm='U',stage='evaluation',policy=policy),[metric])
  vals.append(f"{r[policy+'_correct']}/{r[policy+'_emitted']}")
 lines.append('| '+name+' | '+str(nk)+' | '+' | '.join(vals)+' | '+str(r['singleton_wrong'])+' |');unc.append(r)
tables['uncertainty']='\n'.join(lines);lines=['| View | Target coverage old / expanded | Primary correct old / expanded | Primary wrong old / expanded |','|---|---:|---:|---:|']
for v,name in zip(views,names):
 vals=[]
 for metric in ['target_coverage','correct','wrong']:
  pair=[field('vocab_'+v+'_'+d+'_'+metric,'results/E078/v1/summary.json',dict(view=v,dictionary=d,policy='primary'),[metric]) for d in ['old','expanded']];vals.append('/'.join(map(str,pair)))
 lines.append('| '+name+' | '+' | '.join(vals)+' |')
tables['vocabulary']='\n'.join(lines);lines=['| View | Frequency correct | Context correct | Gains / regressions | Shuffled gain min / median / max |','|---|---:|---:|---:|---:|'];context=[]
for v,name in zip(views,names):
 r=dict(view=v)
 for metric in ['unigram_correct','bigram_correct','gains','regressions','net_gain']:
  r[metric]=field('context_'+v+'_'+metric,'results/E079/v1/summary.json',dict(view=v,arm='primary',repetition=0),[metric])
 r['references']=[field('context_'+v+'_reference_'+str(i),'results/E079/v1/summary.json',dict(view=v,arm='primary',repetition=i),['net_gain']) for i in range(1,10)];ref=r['references'];lines.append(f"| {name} | {r['unigram_correct']} | {r['bigram_correct']} | {r['gains']}/{r['regressions']} | {min(ref)}/{statistics.median(ref):g}/{max(ref)} | ");context.append(r)
tables['context']='\n'.join(lines);dump(out/'numeric_evidence.json',evidence);dump(out/'tables.json',tables);dump(out/'figure_data.json',dict(uncertainty=unc,context=context));files=[]
for ext in ['png','svg']:
 src=ROOT/f'results/E076/v1/control_recovery_comparison.{ext}';dest=paper/'figures'/f'key_recovery.{ext}';shutil.copyfile(src,dest);files.append(dest)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.unicode_minus':False})
fig,ax=plt.subplots(figsize=(8.5,3.6));colors=['#1e6580','#b74c37'];xx=list(range(4))
for i,r in enumerate(context):
 ax.scatter([i+(j-4)*.035 for j in range(9)],r['references'],color='#9ca9ae',s=22,zorder=2,label='Shuffled within verse/block' if i==0 else None);ax.scatter([i],[r['net_gain']],color=colors[0],s=90,marker='D',zorder=4,label='Actual word order' if i==0 else None);ax.text(i,r['net_gain']+3,f"+{r['net_gain']}",ha='center',color=colors[0],weight='bold')
ax.axhline(0,color='#444444',lw=.8);ax.set_xticks(xx,names);ax.set_ylim(-35,64);ax.set_ylabel('Additional correct words / 2,000');ax.set_title('Context gains depend on word order',loc='left',weight='bold');ax.legend(frameon=False,loc='upper left',fontsize=8);ax.grid(axis='y',alpha=.12);fig.tight_layout()
for ext in ['png','svg']:
 p=paper/'figures'/f'context_order.{ext}';fig.savefig(p,dpi=170);files.append(p)
plt.close(fig);dump(out/'export.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),numeric_selectors=len(evidence),table_count=len(tables),prior_unique_hash_checks=len(prior),exporter_sha256=sha('tools/export_decoder_methods_note.py'),hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files},new_corpus_computation=False));print('exported',len(evidence),'selectors')
