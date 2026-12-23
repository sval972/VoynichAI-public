from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
from itertools import product
import sys,gzip,json,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
start=time.perf_counter();out=Path('results/E726/v1');reg=load('data/metadata/E726_preregistration.json')
for n in ('preregistration','code_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E726_'+n+'.json')['bindings'])
with gzip.open('results/E725/v1/predictions.jsonl.gz','rt',encoding='utf8') as f:predictions=[json.loads(x) for x in f]
with gzip.open(out/'attributions.jsonl.gz','rt',encoding='utf8') as f:rows=[json.loads(x) for x in f]
features={r['pair_id']:r for r in load('results/E725/v1/feature_target_table.json')};fits={f['held_group']:load(f['fit_path']) for f in load('results/E725/v1/folds.json')}
assert len(rows)==len(predictions)==1068;candidate_products=0
for actual,pred in zip(rows,predictions):
    f=features[pred['pair_id']];fit=fits[pred['held_group']];source=f['input'];target=f['target'];model=pred['model'];short=len(source)<3
    assert f['group_id']==pred['held_group'] and f['group_id'] not in fit['training_groups']
    core=source[1:-1] if not short else None;dc=[]
    if not short:
        for a in range(4):
            for b in range(4):
                if a+len(core)+b==len(target) and target[a:a+len(core)]==core:dc.append(dict(prefix=target[:a],suffix=target[a+len(core):],core_start=a))
    dc.sort(key=lambda d:d['core_start']);sides={}
    for side,edge,context in [('PREFIX',source[0],f['prefix_context']),('SUFFIX',source[-1],f['suffix_context'])]:
        ge=next((r['emissions'] for r in fit['global_cells'] if r['key']==[side,edge]),[])
        ce=next((r['emissions'] for r in fit['context_cells'] if r['key']==[side,edge,context]),[]);n=sum(e['count'] for e in ce)
        gs=sorted(e['output'] for e in ge) if ge else [edge];cs=sorted(e['output'] for e in ce)
        if model=='END_CONTEXT' and n>=2:ss=cs;tier='CONTEXT'
        elif ge:ss=gs;tier='GLOBAL'
        else:ss=[edge];tier='IDENTITY_FALLBACK'
        sides[side]=dict(global_support=gs,raw_context_support=cs,selected_support=ss,context_occurrences=n,selected_tier=tier)
    outputs={}
    if model=='ID' or short:
        outputs['selected_support']={source};outputs['global_support']={source};outputs['raw_context_support']=set()
    else:
        for kind in ('selected_support','global_support','raw_context_support'):
            pp=list(product(sides['PREFIX'][kind],sides['SUFFIX'][kind]));candidate_products+=len(pp);outputs[kind]={a+core+b for a,b in pp}
    selected=target in outputs['selected_support'];global_hit=target in outputs['global_support'];raw=target in outputs['raw_context_support']
    assert pred['prediction']['output'] in outputs['selected_support'];correct=pred['prediction']['output']==target
    if correct:bucket='CORRECT_FROZEN_OUTPUT'
    elif model=='ID':bucket='ID_POLICY_MISS'
    elif short:bucket='SHORT_INPUT_POLICY_MISS'
    elif not dc:bucket='NO_CORE_DECOMPOSITION'
    elif not selected:bucket='MISSING_SELECTED_EMISSION_SUPPORT'
    else:bucket='AVAILABLE_BUT_NOT_CHOSEN'
    required=[]
    for d in dc:
        item=dict(**d)
        for side,key in [('PREFIX','prefix'),('SUFFIX','suffix')]:item[side]={k:d[key] in sides[side][k] for k in ('global_support','raw_context_support','selected_support')}
        required.append(item)
    expected=dict(pair_id=f['pair_id'],held_group=pred['held_group'],model=model,input=source,target=target,frozen_output=pred['prediction']['output'],correct=correct,changed_target=f['changed'],input_seen_in_training=pred['input_seen_in_training'],bucket=bucket,short_input=short,target_decomposition_count=len(dc),target_decomposition_ambiguous=len(dc)>1,required_emissions=required,edge_supports=sides,target_in_global_support=global_hit,target_in_selected_support=selected,target_in_raw_context_support=raw,sparse_context_target_available=bool(model=='END_CONTEXT' and raw and any(v['context_occurrences']<2 for v in sides.values())),target_support_lost_by_context=bool(model=='END_CONTEXT' and global_hit and not selected),oracle_support_is_not_a_forecast=True)
    assert actual==expected
def counts(rr):return dict(targets=len(rr),correct=sum(r['correct'] for r in rr),buckets=dict(Counter(r['bucket'] for r in rr)),short_inputs=sum(r['short_input'] for r in rr),ambiguous_target_decompositions=sum(r['target_decomposition_ambiguous'] for r in rr),oracle_selected_support=sum(r['target_in_selected_support'] for r in rr),oracle_global_support=sum(r['target_in_global_support'] for r in rr),raw_context_support=sum(r['target_in_raw_context_support'] for r in rr),sparse_context_target_available=sum(r['sparse_context_target_available'] for r in rr),support_lost_by_context=sum(r['target_support_lost_by_context'] for r in rr))
s=load(out/'summary.json');models=('ID','END_GLOBAL','END_CONTEXT')
for m in models:
    rr=[r for r in rows if r['model']==m];assert len(rr)==356 and sum(r['changed_target'] for r in rr)==32
    assert s['overall'][m]==counts(rr) and s['changed'][m]==counts([r for r in rr if r['changed_target']]) and s['unchanged'][m]==counts([r for r in rr if not r['changed_target']])
    for g in fits:assert s['by_held_group'][g][m]==counts([r for r in rr if r['held_group']==g])
    for changed in (False,True):
        for seen in (False,True):
            key=('CHANGED' if changed else 'UNCHANGED')+'_'+('SEEN' if seen else 'UNSEEN');assert s['strata'][m][key]==counts([r for r in rr if r['changed_target']==changed and r['input_seen_in_training']==seen])
    assert sum(s['overall'][m]['buckets'].values())==356
assert s['changed']['END_CONTEXT']['buckets']=={'AVAILABLE_BUT_NOT_CHOSEN':20,'MISSING_SELECTED_EMISSION_SUPPORT':5,'NO_CORE_DECOMPOSITION':6,'SHORT_INPUT_POLICY_MISS':1}
assert s['overall']['END_CONTEXT']['oracle_selected_support']==344 and s['overall']['END_GLOBAL']['oracle_selected_support']==346
assert not s['all_changed_context_errors_missing_selected_support'] and s['no_refit_or_changed_forecast'] and s['reference_aware_support_not_achieved_accuracy']
assert load(out/'run_receipt.json')['fixtures']==12
assert time.perf_counter()-start<reg['phase_seconds']
dump(out/'independent_audit.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=12,targets=356,records=1068,explicit_emission_products_checked=candidate_products,context_changed_error_buckets=s['changed']['END_CONTEXT']['buckets'],context_oracle_selected_support=344,global_oracle_selected_support=346,oracle_support_not_prediction=True,all_memberships_counts_strata_and_original_bindings_replayed=True,no_refit_or_changed_output=True,seconds=time.perf_counter()-start,limits='Reference-aware decomposition/support ceiling from frozen models and known targets. Not achievable decoding accuracy, a new forecast, independent validation or proof of annotation/linguistic truth.'))
print(load(out/'independent_audit.json'))
