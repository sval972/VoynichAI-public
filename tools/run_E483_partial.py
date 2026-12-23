from pathlib import Path
import sys,json,gzip,time,subprocess,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.partial_unit_expansion_feasibility import feasible_word
p=load('data/metadata/E483_preregistration.json');verify_bindings(p['bindings'])
o=Path('results/E483/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_partial_unit_expansion_feasibility'],capture_output=True,text=True)
(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 8 tests' in q.stderr
source=load('results/E481/v1/complete_source_word_ledger.json')
system=load('results/E475/v1/selected_systems.json')[1];truth=dict(system['observed_truth_key'])
case=load('results/E475/v1/system_01.json')['cases'][0]
models=load('results/E482/v1/complete_boundary_diagnostic.json')
full=json.loads(gzip.decompress(Path(p['source']).read_bytes()).decode('utf8'))['views']['BASE_MARK']['key']
assert all(1<=len(v)<=16 for v in full)
summaries=[]
for mi,model in enumerate(models):
    fixed=dict(case['solutions'][model['original_key_index']]);rows=[]
    actual=fixed==truth
    for row in source:
        assert time.monotonic()-start<300
        result=feasible_word(row['encoded'],row['truth'],fixed,16,5000)
        if actual:
            assert result['classification']!='INFEASIBLE_COMPLETE_LOCAL'
            assert ''.join(full[u] for u in row['encoded'])==row['truth']
        if result['witness_added_values'] is not None:
            witness=dict(fixed);witness.update(dict(result['witness_added_values']))
            assert len(witness.values())==len(set(witness.values()))
            assert ''.join(witness[u] for u in row['encoded'])==row['truth']
        rows.append(dict(source_word_index=row['source_word_index'],source_role=row['source_role'],
                         previously_abstained=bool(set(row['encoded'])-set(fixed)),result=result))
    dump(o/('model_'+str(mi)+'.json'),rows)
    target=[r for r in rows if r['source_role']=='NON_ANCHOR' and r['previously_abstained']]
    summaries.append(dict(model_index=mi,arm=model['arm'],original_key_index=model['original_key_index'],
      actual_truth_key=actual,all_word_classes=dict(collections.Counter(r['result']['classification'] for r in rows)),
      previously_abstained_non_anchor=len(target),
      previously_abstained_non_anchor_classes=dict(collections.Counter(r['result']['classification'] for r in target)),
      nodes=sum(r['result']['nodes'] for r in rows)))
    dump(o/('checkpoint_'+str(mi+1)+'.json'),dict(completed_models=mi+1,body_seconds=time.monotonic()-start))
false=next(v for v in summaries if v['arm']=='wrong_first_coherent_false')
dump(o/'summary.json',dict(status='pass_execution',source_words=718,models=summaries,
 all_word_model_cases=2154,P2='SUPPORTED_TRUE_PARTIAL_KEY_NEVER_REFUSED',
 P3='SUPPORTED_FALSE_KEY_UNSEEN_WORD_REFUSAL' if false['previously_abstained_non_anchor_classes'].get('INFEASIBLE_COMPLETE_LOCAL',0) else 'FAIL_OR_UNKNOWN_NO_COMPLETE_REFUSAL',
 body_seconds=time.monotonic()-start,no_global_key_or_native_inference=True))
print(load(o/'summary.json'))
