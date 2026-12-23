from pathlib import Path
from datetime import datetime,timezone
import sys,re,shutil,os,time
sys.path.insert(0,str(Path.cwd()))
os.environ['MPLCONFIGDIR']=str(Path('cache/matplotlib').resolve())
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
cfg=load('data/metadata/E742_preregistration.json');verify_bindings(cfg['bindings']);verify_bindings(load('data/metadata/E742_build_code_freeze.json')['bindings'])
start=time.perf_counter();out=Path('results/E742/v1');paper=Path('papers/component_cipher_controls/v0.15');assert not out.exists() and not paper.exists();out.mkdir(parents=True);paper.mkdir(parents=True)
old=load('results/E706/v1/claims.json');assert len(old)==1204;new=[]
for spec in cfg['claims']:
    obj=readgz(spec['source']) if spec['source'].endswith('.gz') else load(spec['source'])
    if spec['operation']=='count_positive_filtered':
        selected=[r for r in obj if all(r.get(k)==v for k,v in spec['filters'].items())];assert len(selected)==526
        values=[]
        for row in selected:
            value=row
            for key in spec['path']:value=value[key]
            assert isinstance(value,str) and re.fullmatch(r'\d+',value);values.append(int(value))
        value=sum(v>0 for v in values)
    else:
        value=obj
        for key in spec['path']:value=value[key]
        if spec['operation']=='integer_string':assert isinstance(value,str) and re.fullmatch(r'\d+',value);value=int(value)
    assert type(value) is int and value==spec['expected'];new.append(dict(**spec,value=value,source_sha256=sha(spec['source'])))
bylabel={r['label']:r for r in new};assert len(new)==cfg['new_claims']
dump(out/'claims.json',old+new);dump(out/'new_claims.json',new)
shutil.copyfile('results/E706/v1/claims.json',paper/'inherited_claims_v014.json');shutil.copyfile('papers/component_cipher_controls/v0.14/derived_displays.json',paper/'derived_displays.json');shutil.copyfile('papers/component_cipher_controls/v0.14/manuscript.md',paper/'earlier_addendum_v014.md')
dump(out/'ledger_bound_before_prose.json',dict(utc=datetime.now(timezone.utc).isoformat(),claims_sha256=sha(out/'claims.json'),retrospective=True))
original=readgz('results/E732/v1/block_consistency.jsonl.gz');ready={(r['case'],r['block_ordinal']):r for r in original if r['disposition']=='READY'};queries=readgz('results/E734/v1/inverse_queries.jsonl.gz');joined=[]
qmap={(q['case'],q['block_ordinal'],q['scope'],q['target_kind']):q for q in queries if q.get('scope')}
assert len(ready)==526 and len(qmap)==2104
for key,r in sorted(ready.items()):
    receipt=dict(case=key[0],block_ordinal=key[1],fixed_actual=int(r['actual']['count'])>0,fixed_negative=int(r['negative']['count'])>0)
    for scope,prefix in [('LOCAL_TYPES_ORACLE','local'),('EXPOSED_TRAIN_TYPES_ORACLE','global')]:
        for kind,suffix in [('ACTUAL','actual'),('FROZEN_NEGATIVE','negative')]:
            q=qmap[(*key,scope,kind)];target=r['target'] if kind=='ACTUAL' else r['negative_definition']['target'];oldcount=r['actual']['count'] if kind=='ACTUAL' else r['negative']['count'];assert q['status']=='EXACT' and q['target']==target and q['old_provider_sequence_count']==oldcount
            receipt[prefix+'_'+suffix]=int(q['result']['count'])>0
    assert receipt['fixed_actual']<=receipt['local_actual']<=receipt['global_actual'] and receipt['fixed_negative']<=receipt['local_negative']<=receipt['global_negative'];joined.append(receipt)
dump(out/'common_population_join.json',dict(utc=datetime.now(timezone.utc).isoformat(),population=len(joined),records=joined,no_new_corpus_statistic=True))
stages=[('Original supplied\nword sequence','FIXED_ACTUAL','FIXED_NEGATIVE','fixed'),('Unordered local\nword types','LOCAL_ACTUAL','LOCAL_NEGATIVE','local'),('Unordered exposed\nTRAIN word types','GLOBAL_ACTUAL','GLOBAL_NEGATIVE','global')];plotrows=[]
for si,(label,actual,negative,prefix) in enumerate(stages):
    for kind,key in [('actual',actual),('negative',negative)]:
        n=sum(r[prefix+'_'+kind] for r in joined);assert n==bylabel[key]['value'];plotrows.append(dict(stage=si,stage_label=label,kind=kind,count=n,claim_id=bylabel[key]['id']))
dump(paper/'compatibility_plot_data.json',dict(population=526,population_claim_id=bylabel['READY']['id'],rows=plotrows,unit='ADMITTED_LITERAL_STREAMS_NOT_ACCURACY',source_annotations_uncertain=True,negative='FROZEN_FIRST_SOUND_MUTATION',keys_and_sound_units_known=True))
fig,ax=plt.subplots(figsize=(10,5.8),dpi=150);x=list(range(3));width=.34
for kind,shift,color,label in [('actual',-.17,'#33658a','Recorded written stream'),('negative',.17,'#d88432','Frozen first-sound mutation')]:
    vals=[r['count'] for r in plotrows if r['kind']==kind];bars=ax.bar([i+shift for i in x],vals,width,color=color,label=label,zorder=3)
    for bar,value in zip(bars,vals):ax.text(bar.get_x()+bar.get_width()/2,value+7,str(value),ha='center',va='bottom',fontsize=11)
ax.set_ylim(0,526);ax.set_yticks([0,100,200,300,400,500]);ax.set_ylabel('Streams admitted (same 526 ready blocks)',fontsize=11);ax.set_xticks(x,[s[0] for s in stages],fontsize=10);ax.grid(axis='y',alpha=.22,zorder=0);ax.spines[['top','right']].set_visible(False);ax.legend(loc='upper left',frameon=False,fontsize=10);ax.set_title('Allowed word sequences change compatibility',fontsize=14,pad=14)
fig.text(.12,.055,'Known sound units and fixed joining rules throughout; supplied annotations are uncertain.\nThese are compatibility counts, not translation accuracy.',fontsize=10,color='#333333');fig.subplots_adjust(left=.12,right=.97,bottom=.25,top=.88);fig.savefig(paper/'compatibility_counts.png');fig.savefig(paper/'compatibility_counts.svg');plt.close(fig)
t=Path('papers/templates/E742_v015_template.md').read_text(encoding='utf8');assert set(re.findall(r'\{\{([A-Z0-9_]+)\}\}',t))==set(bylabel)
t=re.sub(r'(?<=\w)(?=\{\{)',' ',t);t=re.sub(r'(?<=\}\})(?=\w)',' ',t)
for r in new:t=t.replace('{{'+r['label']+'}}',format(r['value'],',')+' ('+r['id']+')')
assert '{{' not in t;(paper/'manuscript.md').write_bytes(t.encode('utf8'))
prefix=Path('papers/component_cipher_controls/v0.14/claim_table.md').read_bytes();extra='\n\n### v0.15 additions\n\n| Claim | Value | Scope | Frozen source |\n|---|---:|---|---|\n'+''.join('| '+r['id']+' | '+str(r['value'])+' | '+r['description']+' | ['+r['source']+'](../../../'+r['source']+') |\n' for r in new);(paper/'claim_table.md').write_bytes(prefix+extra.encode('utf8'))
dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),status='BUILT_PENDING_AUDIT',inherited_claims=len(old),new_claims=len(new),total_claims=len(old+new),common_population=526,plot_points=len(plotrows),matplotlib_version=matplotlib.__version__,no_new_experiment=True,published=False,seconds=time.perf_counter()-start));assert time.perf_counter()-start<60
print(dict(inherited=len(old),new=len(new),total=len(old+new),plot_points=len(plotrows)))
