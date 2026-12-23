from pathlib import Path
import sys,itertools,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E664_independent_trace import verify_extension
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','length_branch_code_freeze','length_branch_output_freeze']:verify_bindings(load('data/metadata/E664_'+n+'.json')['bindings'])
check_guard('E664_LENGTH_BRANCH_QUALIFICATION')
out=Path('results/E664/v1/LENGTH_BRANCH_QUALIFICATION');rows=read(out/'all_cases.jsonl.gz');assert len(rows)==1024;seen=set();N=0;counts=collections.Counter()
for c in rows:
    L=c['L'];identity=c['case_id'];assert identity not in seen;seen.add(identity);p=dict(c['seed']);domain=[''.join(v) for n in range(1,L+1) for v in itertools.product('ab',repeat=n)];r=c['result']
    verify_extension(c['words'],c['dictionary'],[0,1],['a','b'],L,c['seed'],r);final=dict(r['final_bindings']);feasible=[]
    for a,b in itertools.permutations(domain,2):
        key={0:a,1:b};N+=1
        if all(key[u]==v for u,v in p.items()) and all(''.join(key[u] for u in w) in c['dictionary'] for w in c['words']):feasible.append(key)
    assert all(all(key[u]==v for u,v in final.items()) for key in feasible)
    if r['status']=='MODEL_EXCLUDED':assert not feasible
    elif r['status']=='COMPLETE_WITNESS':assert feasible
    else:assert r['status']=='PROPAGATION_STALLED'
    counts[r['status']]+=1
assert seen=={f'L{L}_{i:03}' for L in [1,4] for i in range(512)} and N==446464
verify_extension([[0,0]],['abbbabbb'],[0,1],['a','b'],4,[],load(out/'long_repeated_code_fixture.json'))
dump(out/'independent_branch_audit.json',dict(all_complete=True,status='pass_L1_L4_full_key_and_long_repeat_checks',cases=1024,full_keys_checked=N,long_repeat_fixture=True,counts=dict(counts),no_propagator_import=True));print(dict(cases=1024,full_key_checks=N))

