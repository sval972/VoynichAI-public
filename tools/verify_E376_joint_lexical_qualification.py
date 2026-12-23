from pathlib import Path
import sys,time,itertools,json,gzip
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
reg=load('data/metadata/E376_preregistration.json');verify_bindings(reg['bindings']);check_guard('E376_joint_lexical_qualification_producer_v1');start=time.perf_counter()
assert load('results/E376/v1/fixtures.json')==dict(tests=14,failures=0,errors=0)
universe=[a for a in 'xyz']+[a+b for a in 'xyz' for b in 'xyz'];assert universe==reg['dictionary_universe']
cipher=['a','b']+[a+b for a in 'ab' for b in 'ab'];families=[[q] for q in cipher]+[list(x) for x in itertools.combinations(cipher,2)]+[['a','b','ab'],['aa','ab','bb'],['ab','ba','a']];assert families==reg['query_families']
def reference(queries,dictionary):
    used=sorted(set(''.join(queries)));solutions=[]
    for assignment in itertools.permutations('xyz',len(used)):
        m=dict(zip(used,assignment));decoded=[''.join(m[c] for c in q) for q in queries]
        if all(w in dictionary for w in decoded):solutions.append([[c,m[c]] for c in used])
    return sorted(solutions)
def same_pattern(a,b):
    return len(a)==len(b) and all((a[i]==a[j])==(b[i]==b[j]) for i in range(len(a)) for j in range(len(a)))
count=0;entries=0;zeros=0;maxnodes=0;root_entries=0
with gzip.open('results/E376/v1/all_finite_cases.jsonl.gz','rt',encoding='utf-8') as f:
    for line in f:
        r=json.loads(line);subset,family=divmod(count,24);assert r['dictionary_subset']==subset and r['query_family']==family
        queries=families[family];dictionary={w for i,w in enumerate(universe) if (subset//(2**i))%2};res=r['result'];expected=reference(queries,dictionary);assert res['partial_keys']==expected and res['solution_count_found']==len(expected) and res['status']=='COMPLETE'
        root=[sum(same_pattern(q,w) for w in dictionary) for q in queries];assert root==res['root_candidate_counts'];root_entries+=len(root)
        assert res['dictionary_types']==len(dictionary) and res['query_words']==queries and res['used_cipher_characters']==sorted(set(''.join(queries))) and res['unused_characters_not_assigned'] and res['no_match_only_if_complete']==(len(expected)==0)
        assert 1<=res['nodes']<=reg['node_cap'];maxnodes=max(maxnodes,res['nodes']);entries+=len(expected);zeros+=not expected;count+=1
        if count%(24*256)==0:assert time.perf_counter()-start<reg['math_seconds_cap']
assert count==98304
caps=load('results/E376/v1/capped_cases.json')
for case in caps:
    inp=case['inputs'];res=case['result'];full=reference(inp['queries'],set(inp['dictionary']));assert res['status']=='CENSORED' and not res['no_match_only_if_complete'] and res['solution_count_found']==len(res['partial_keys'])
    assert all(k in full for k in res['partial_keys']) and res['solution_count_found']<=inp['solution_cap'] and res['nodes']<=inp['node_cap']
assert caps[1]['result']['solution_count_found']==0 and len(reference(caps[1]['inputs']['queries'],set(caps[1]['inputs']['dictionary'])))==6
summary=load('results/E376/v1/summary.json');assert summary['cases']==count and summary['total_partial_key_entries']==entries and summary['no_solution_cases']==zeros and summary['max_nodes']==maxnodes and summary['case_archive_sha256']==sha('results/E376/v1/all_finite_cases.jsonl.gz')
sec=time.perf_counter()-start;assert sec<reg['math_seconds_cap'];out=Path('results/E376/v1/independent_validation.json');assert not out.exists();dump(out,dict(status='pass',finite_cases=count,total_partial_key_entries=entries,no_solution_cases=zeros,root_candidate_support_entries=root_entries,capped_cases=len(caps),independent_injection_enumeration=True,independent_pair_equality_pattern_oracle=True,no_production_solver_import=True,unused_key_assignments_not_invented=True,censored_zero_not_no_match=True,final_predictions=dict(G1='PASS',G2='PASS',G3='PASS',G4='PASS'),seconds=sec));print(load(out))
