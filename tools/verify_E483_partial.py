from pathlib import Path
import sys,json,gzip,collections,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E483_preregistration.json');f=load('data/metadata/E483_completed_outputs_binding_v1.json')
verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E483_PARTIAL_WORD_CONSTRAINTS')
o=Path('results/E483/v1');assert not (o/'independent_partial_constraint_audit.json').exists()
start=time.monotonic()
source=load('results/E481/v1/complete_source_word_ledger.json')
truth=dict(load('results/E475/v1/selected_systems.json')[1]['observed_truth_key'])
case=load('results/E475/v1/system_01.json')['cases'][0]
models=load('results/E482/v1/complete_boundary_diagnostic.json')
full=json.loads(gzip.decompress(Path(p['source']).read_bytes()).decode('utf8'))['views']['BASE_MARK']['key']
summaries=[];nodechecks=0;witnesses=0
def independently(units,text,fixed):
    key=dict(fixed);used=set(key.values());nodes=0;answer=None;limited=False
    def walk(position,offset):
        nonlocal nodes,answer,limited
        if answer is not None or limited:return
        if nodes>=5000:limited=True;return
        nodes+=1
        if position==len(units):
            if offset==len(text):answer=[[u,key[u]] for u in sorted(key) if u not in fixed]
            return
        u=units[position]
        if u in key:
            v=key[u]
            if text.startswith(v,offset):walk(position+1,offset+len(v))
            return
        for length in range(1,min(16,len(text)-offset-(len(units)-position-1))+1):
            v=text[offset:offset+length]
            if v in used:continue
            key[u]=v;used.add(v);walk(position+1,offset+length);used.remove(v);del key[u]
            if answer is not None or limited:return
    walk(0,0)
    return dict(classification='FEASIBLE_LOCAL_WITNESS' if answer is not None else
                'UNKNOWN_CENSORED' if limited else 'INFEASIBLE_COMPLETE_LOCAL',
                nodes=nodes,witness_added_values=answer)
for mi,model in enumerate(models):
    fixed=dict(case['solutions'][model['original_key_index']]);rows=load(o/('model_'+str(mi)+'.json'));expected=[]
    for row in source:
        assert time.monotonic()-start<300
        r=independently(row['encoded'],row['truth'],fixed);nodechecks+=r['nodes']
        if r['witness_added_values'] is not None:
            combined=dict(fixed);combined.update(dict(r['witness_added_values']))
            assert len(set(combined.values()))==len(combined)
            assert all(1<=len(v)<=16 for v in combined.values())
            assert ''.join(combined[u] for u in row['encoded'])==row['truth'];witnesses+=1
        if fixed==truth:
            assert all(full[u]==v for u,v in fixed.items())
            assert ''.join(full[u] for u in row['encoded'])==row['truth']
            assert r['classification']!='INFEASIBLE_COMPLETE_LOCAL'
        expected.append(dict(source_word_index=row['source_word_index'],source_role=row['source_role'],
                        previously_abstained=bool(set(row['encoded'])-set(fixed)),result=r))
    assert expected==rows and len(rows)==718
    target=[v for v in expected if v['source_role']=='NON_ANCHOR' and v['previously_abstained']]
    summaries.append(dict(model_index=mi,arm=model['arm'],original_key_index=model['original_key_index'],
      actual_truth_key=fixed==truth,all_word_classes=dict(collections.Counter(v['result']['classification'] for v in expected)),
      previously_abstained_non_anchor=len(target),
      previously_abstained_non_anchor_classes=dict(collections.Counter(v['result']['classification'] for v in target)),
      nodes=sum(v['result']['nodes'] for v in expected)))
s=load(o/'summary.json');assert s['models']==summaries and s['all_word_model_cases']==2154
false=next(v for v in summaries if v['arm']=='wrong_first_coherent_false')
assert s['P3']==('SUPPORTED_FALSE_KEY_UNSEEN_WORD_REFUSAL' if false['previously_abstained_non_anchor_classes'].get('INFEASIBLE_COMPLETE_LOCAL',0) else 'FAIL_OR_UNKNOWN_NO_COMPLETE_REFUSAL')
assert 'Ran 8 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')
verify_bindings(f['bindings'])
dump(o/'independent_partial_constraint_audit.json',dict(status='pass',word_model_cases=2154,
 independently_replayed_nodes=nodechecks,local_witnesses_checked=witnesses,
 recursive_audit_matches_iterative_search=True,no_global_key_or_native_inference=True,
 body_seconds=time.monotonic()-start))
print(load(o/'independent_partial_constraint_audit.json'))
