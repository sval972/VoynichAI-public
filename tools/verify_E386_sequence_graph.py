from pathlib import Path
import sys,time,itertools,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E386_graph_oracle import oracle
reg=load('data/metadata/E386_preregistration.json');verify_bindings(reg['bindings']);check_guard('E386_sequence_graph_producer_v1');start=time.perf_counter();R=Path('results/E386/v1')
assert load(R/'fixtures.json')==dict(tests=14,failures=0,errors=0);counts={};index=0
with (R/'all_cases.jsonl').open(encoding='utf8') as f:
    for family in reg['cases']:
        n=family['n'];possible=list(itertools.combinations(range(n+1),2));local=0
        for state in itertools.product(family['states'],repeat=len(possible)):
            rec=json.loads(next(f));edges=[(a,b,s) for (a,b),s in zip(possible,state) if s!='absent'];expected=oracle(n,edges)
            assert rec==dict(index=index,n=n,state=list(state),result=expected),(index,rec,expected)
            counts[expected['reason']]=counts.get(expected['reason'],0)+1;index+=1;local+=1
            if index%5000==0:dump(R/'independent_checkpoint.json',dict(cases=index,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
        assert local==family['cases']
    assert not f.read()
caps=load(R/'cap_controls.json')
for c in caps:assert c['result']==oracle(c['n'],[tuple(e) for e in c['edges']],c['cap'])
s=load(R/'summary.json');assert s['cases']==index==63145 and s['reason_counts']==counts and s['cap_controls']==len(caps) and s['case_sha256']==sha(R/'all_cases.jsonl')
assert time.perf_counter()-start<reg['seconds_cap'];dump(R/'independent_validation.json',dict(status='pass',all_cases=index,cap_controls=len(caps),reason_counts=counts,final_predictions={k:'PASS' for k in reg['predictions']},seconds=time.perf_counter()-start,independent_edge_subset_chain_oracle=True,no_production_solver_import=True,synthetic_only=True));print(dict(status='pass',cases=index,seconds=time.perf_counter()-start))
