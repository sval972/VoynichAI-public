from pathlib import Path
import sys,itertools,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E572_preregistration.json','data/metadata/E572_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E572_SHARED_READING_QUERY_MATRIX');out=Path('results/E572/v1');summary=load(out/'summary.json');assert summary['status']=='COMPLETE'
inputs=load('results/E570/v1/matrix_inputs.json');full=[dict(zip([0,1,2],v)) for v in itertools.permutations(['0','1','00','01','10','11'],3)];families={r['case_id']:r['result'] for p in load('results/E571/v1/summary.json')['case_batches'] for r in load(p)};counts=dict(POSSIBLE=0,IMPOSSIBLE=0,UNKNOWN_CENSORED=0);ids=[];checked=0;witnesses=0;marginal_count=0;vector_count=0;incompatible_marginal_vectors=0;max_raw_choice_product=0
def check(q, constraints, keys, cover):
    global checked,witnesses
    expected=any(all(''.join(k[u] for u in w)==raw for w,raw in constraints) for k in keys)
    assert q['status']==('POSSIBLE' if expected else 'IMPOSSIBLE');checked+=1;counts[q['status']]+=1
    if expected:
        witnesses+=1;w=q['witness'];extension=dict(w['bindings']);family=dict(cover['families'][w['family_index']]['bindings']);assert all(extension[u]==v for u,v in family.items());extensions=[k for k in full if all(k[u]==v for u,v in extension.items())];assert len(extensions)==w['full_completion_count']==math.perm(6-len(extension),3-len(extension));assert w['unassigned_units']==[u for u in [0,1,2] if u not in extension];assert all(k in keys and all(''.join(k[u] for u in word)==raw for word,raw in constraints) for k in extensions)
    else:assert q['witness'] is None and not q['incomplete_cover_or_local_search']
for path in summary['case_batches']:
    for row in load(path):
        spec=inputs[row['case_id']];f=families[row['case_id']];words=f['plaintext_wordtypes'];raws=f['observed_wordtypes'];keys=[k for k in full if all(raw in {''.join(k[u] for u in w) for w in words} for raw in raws)];ids.append(row['case_id']);check(row['base_feasibility'],[],keys,f);expected_marginal={};seen=[]
        for item in row['marginals']:
            ri,wi=item['raw_type_index'],item['word_index'];seen.append((ri,wi));check(item['query'],[(words[wi],raws[ri])],keys,f);expected_marginal[(ri,wi)]=item['query']['status']=='POSSIBLE';marginal_count+=1
        assert seen==list(itertools.product(range(len(raws)),range(len(words))))
        seen=[]
        for item in row['joint_vectors']:
            indices=item['word_indices'];seen.append(tuple(indices));constraints=[(words[i],raw) for i,raw in zip(indices,spec['observed_occurrences'])];check(item['query'],constraints,keys,f);vector_count+=1
            individually_possible=all(expected_marginal[(raws.index(raw),i)] for i,raw in zip(indices,spec['observed_occurrences']))
            incompatible_marginal_vectors+=int(individually_possible and item['query']['status']=='IMPOSSIBLE')
        assert seen==list(itertools.product(range(len(words)),repeat=len(spec['observed_occurrences'])))
        if spec['mask']==3 and spec['template']==3:
            assert all(expected_marginal.values());assert [item['query']['status'] for item in row['joint_vectors']]==['IMPOSSIBLE','POSSIBLE','POSSIBLE','IMPOSSIBLE']
demo=load(out/'fixed_extension_demo.json');f=demo['family_cover'];words=f['plaintext_wordtypes'];raws=f['observed_wordtypes'];keys=[k for k in full if all(raw in {''.join(k[u] for u in w) for w in words} for raw in raws)]
for item in demo['four_shared_vectors']:check(item['query'],list(zip(item['words'],f['observed_occurrences'])),keys,f);assert item['query']['status']=='POSSIBLE'
restricted=demo['restricted_subcover'];subkeys=[k for k in keys if k[0]=='0' and k[2]=='1'];check(demo['added_reading'],[([1],'01')],subkeys,restricted);assert demo['added_reading']['status']=='POSSIBLE'
assert ids==list(range(1536)) and counts==summary['query_status_counts'] and checked==summary['query_count'];assert 'Ran 36 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8')
dump(out/'independent_query_audit.json',dict(status='pass_exact_marginal_and_shared_reading_queries',P1=True,P2=True,P3=True,P4=True,cases=1536,queries_checked=checked,marginal_queries=marginal_count,joint_vector_queries=vector_count,positive_extension_witnesses=witnesses,individually_possible_but_jointly_impossible=incompatible_marginal_vectors,full_completion_witness_checks=True,no_production_solver_import=True,no_semantic_claim=True));print(load(out/'independent_query_audit.json'))
