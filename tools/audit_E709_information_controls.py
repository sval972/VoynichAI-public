from pathlib import Path
from collections import Counter
from itertools import product,permutations
from math import factorial
import sys,json,gzip,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E709_entropy_oracle import decompose_by_entropy,direct_word_signatures
for stage in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E709_'+stage+'.json')['bindings'])
check_guard('E709_SOURCEFREE_INFORMATION_AND_PERMUTATIONS');cfg=load('data/metadata/E709_preregistration.json');tol=cfg['absolute_tolerance'];out=Path('results/E709/v1');receipt=load(out/'run_receipt.json');assert receipt['count_questions']==4592 and receipt['word_cases']==32 and receipt['all_requested_cases_completed'] and receipt['raw_jsonl_bytes']<=cfg['output_byte_cap']
maxerror=maxchain=maxgap=0.0;gapcases=0;cases=0;exhaustive=set()
with gzip.open(out/'count_questions.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        r=json.loads(line);assert r['case']==cases;v=r['result'];oracle=decompose_by_entropy(r['counts'],r['C'],r['D']);error=max(abs(v[k]-oracle[k]) for k in v);assert error<=tol;maxerror=max(maxerror,error)
        terms=[v[k] for k in ['coarse','mixed_x_to_D_given_C','mixed_C_to_y_given_D','within_fixed_classes']];chain=abs(v['total']-sum(terms));assert chain<=tol and min(terms+[v['total'],v['residual']])>=-tol and v['coarse']<=v['total']+tol;maxchain=max(maxchain,chain)
        gap=v['residual']-v['within_fixed_classes'];assert gap>=-tol and abs(gap-v['mixed_x_to_D_given_C']-v['mixed_C_to_y_given_D'])<=tol;maxgap=max(maxgap,gap);gapcases+=gap>tol
        if r['kind']=='EXHAUSTIVE_2X2':exhaustive.add((tuple(n for row in r['counts'] for n in row),tuple(r['C']),tuple(r['D'])))
        cases+=1
expected={(cells,C,D) for cells in product(range(4),repeat=4) if any(cells) for C in product(range(2),repeat=2) for D in product(range(2),repeat=2)};assert exhaustive==expected and len(exhaustive)==4080 and cases==4592
wordcases=load(out/'word_cases.json');assert len(wordcases)==32;rng=random.Random(709)
for i,r in enumerate(wordcases):
    alphabet='ABCD'[:rng.randint(1,4)];words=[''.join(rng.choice(alphabet) for _ in range(rng.randint(1,5))) for _ in range(rng.randint(3,7))];assert r['words']==words and r['case']==i
    sig=direct_word_signatures(words);assert r['invariants']=={k:v for k,v in sig.items() if not k.startswith('boundary_')};N=factorial(len(words))
    for n in Counter(words).values():N//=factorial(n)
    assert N==r['distinct_permutations']
orders=[sorted(set(permutations(r['words']))) for r in wordcases];seen=[0]*32;minmi=[float('inf')]*32;maxmi=[float('-inf')]*32;maxworderror=0.0
with gzip.open(out/'word_permutations.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        r=json.loads(line);i=r['case'];j=r['permutation'];assert j==seen[i] and tuple(r['words'])==orders[i][j];seen[i]+=1;sig=direct_word_signatures(r['words']);assert all(sig[k]==v for k,v in wordcases[i]['invariants'].items()) and r['boundary_pairs']==sig['boundary_pairs'];error=abs(r['boundary_mi']-sig['boundary_mi']);assert error<=tol;maxworderror=max(maxworderror,error);minmi[i]=min(minmi[i],sig['boundary_mi']);maxmi[i]=max(maxmi[i],sig['boundary_mi'])
assert seen==[r['distinct_permutations'] for r in wordcases] and sum(seen)==receipt['word_permutations']
examples=load(out/'closed_form_examples.json');byname={r['name']:r for r in examples}
for r in examples:
    oracle=decompose_by_entropy(r['counts'],r['C'],r['D']);assert all(abs(r['result'][k]-oracle[k])<=tol for k in oracle)
for name in ['MIXED_C_TO_Y','MIXED_X_TO_D']:assert abs(byname[name]['result']['residual']-1)<=tol and abs(byname[name]['result']['within_fixed_classes'])<=tol
assert abs(byname['IID_POPULATION']['result']['total'])<=tol and abs(byname['POSSIBLE_FINITE_SAMPLE']['result']['total']-1)<=tol
fixed=load(out/'fixed_word_counterexample.json');assert len(fixed)==2
for r in fixed:
    v=direct_word_signatures(r['words']);assert r['result']['boundary_pairs']==v['boundary_pairs'] and abs(r['result']['boundary_mi']-v['boundary_mi'])<=tol
assert abs(fixed[0]['result']['boundary_mi']-1)<=tol and abs(fixed[1]['result']['boundary_mi'])<=tol
audit=dict(all_complete=True,fixtures=receipt['fixtures'],count_questions=cases,exhaustive_questions=4080,seeded_questions=512,residual_exceeds_within_questions=gapcases,maximum_mixed_term_gap=maxgap,maximum_independent_term_error=maxerror,maximum_chain_identity_error=maxchain,word_cases=32,all_word_permutations=sum(seen),word_cases_with_changed_boundary_mi=sum(b-a>tol for a,b in zip(minmi,maxmi)),maximum_independent_word_mi_error=maxworderror,all_exact_word_marginal_invariants_verified=True,closed_form_examples=5,no_native_or_external_code_input=True,no_external_paper_error_claim=True)
dump(out/'independent_audit.json',audit);print(audit)
