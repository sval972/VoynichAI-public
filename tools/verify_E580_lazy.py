from pathlib import Path
import sys,itertools,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E580_preregistration.json','data/metadata/E580_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E580_LAZY_EXACT_QUERY_MATRIX');out=Path('results/E580/v1');inputs=load('results/E570/v1/matrix_inputs.json');summary=load(out/'summary.json');old={r['case_id']:r for path in load('results/E572/v1/summary.json')['case_batches'] for r in load(path)};full=[dict(zip([0,1,2],v)) for v in itertools.permutations(['0','1','00','01','10','11'],3)];counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);checked=0;witnesses=0
def validate(spec,result,queries,old_status=None):
    global checked,witnesses
    words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));fitting=[k for k in full if all(raw in {''.join(k[u] for u in w) for w in words} for raw in raws) and all(''.join(k[u] for u in w)==raw for w,raw in queries)];expected='POSSIBLE' if fitting else 'IMPOSSIBLE';assert result['status']==expected
    if old_status is not None:assert old_status==expected
    checked+=1;counts[expected]+=1
    if fitting:
        witnesses+=1;w=result['witness'];bindings=dict(w['bindings']);assert len(bindings)==len(w['bindings']) and set(bindings)<=set([0,1,2]) and len(set(bindings.values()))==len(bindings);extensions=[k for k in full if all(k[u]==v for u,v in bindings.items())];assert len(extensions)==w['full_completion_count']==math.perm(6-len(bindings),3-len(bindings));assert extensions and all(k in fitting for k in extensions);assert w['unassigned_units']==[u for u in [0,1,2] if u not in bindings];certain=[[i for i,word in enumerate(words) if set(word)<=set(bindings) and ''.join(bindings[u] for u in word)==raw] for raw in raws];assert certain==w['certain_lexical_witness_indices'] and all(certain)
    else:assert result['witness'] is None and result['negative_certificate'] is not None
ids=[]
for path in summary['case_batches']:
    for row in load(path):
        i=row['case_id'];ids.append(i);spec=inputs[i];reference=old[i];words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));validate(spec,row['base_feasibility'],[],reference['base_feasibility']['status']);assert [(r['raw_type_index'],r['word_index']) for r in row['marginals']]==list(itertools.product(range(len(raws)),range(len(words))));assert [tuple(r['word_indices']) for r in row['joint_vectors']]==list(itertools.product(range(len(words)),repeat=len(spec['observed_occurrences'])))
        for r,o in zip(row['marginals'],reference['marginals']):assert [r['raw_type_index'],r['word_index']]==[o['raw_type_index'],o['word_index']];validate(spec,r['result'],[(words[r['word_index']],raws[r['raw_type_index']])],o['query']['status'])
        for r,o in zip(row['joint_vectors'],reference['joint_vectors']):assert r['word_indices']==o['word_indices'];validate(spec,r['result'],[(words[wi],raw) for wi,raw in zip(r['word_indices'],spec['observed_occurrences'])],o['query']['status'])
demo=load(out/'fixed_demonstrations.json')
for row in demo['queries']:validate(demo['spec'],row['result'],row['queries']);assert row['result']['status']=='POSSIBLE'
assert ids==list(range(1536)) and checked==44805==summary['query_count'] and counts==summary['query_status_counts'];assert summary['status']=='COMPLETE' and 'Ran 17 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_lazy_audit.json',dict(status='pass_lazy_exact_shared_rule_decisions',P1=True,P2=True,P3=True,P4=True,cases=1536,queries=checked,positive_completion_witnesses=witnesses,counts=counts,all_prior_complete_matrix_decisions_equal=True,independent_full_key_literal_oracle=True,no_lazy_family_equation_solver_import=True,no_native_claim=True));print(load(out/'independent_lazy_audit.json'))
