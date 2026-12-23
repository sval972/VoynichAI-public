from pathlib import Path
import sys,itertools,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E664_independent_trace import verify_extension
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E664_'+n+'.json')['bindings'])
check_guard('E664_DICTIONARY_EXTENSION_QUALIFICATION')
domain=['a','b','aa','ab','ba','bb'];partials=[[]]+[[[u,c]] for u in [0,1] for c in domain]+[[[0,a],[1,b]] for a,b in itertools.permutations(domain,2)]
constraints=[[0],[1],[0,1],[0,0]];rows=read('results/E664/v1/QUALIFICATION/all_cases.jsonl.gz');assert len(rows)==44032;seen=set();counts=collections.Counter();fullchecks=0;positiveparents=0
for i,c in enumerate(rows):
    pi=c['partial_index'];dm=c['dictionary_mask'];wm=c['word_mask'];identity=(pi,dm,wm);assert identity not in seen;seen.add(identity)
    assert c['case_id']==f'Q{i:05}' and c['seed']==partials[pi] and c['dictionary']==[w for j,w in enumerate(domain) if dm&(1<<j)] and c['words']==[w for j,w in enumerate(constraints) if wm&(1<<j)]
    r=c['result'];verify_extension(c['words'],c['dictionary'],[0,1],['a','b'],2,c['seed'],r)
    p=dict(c['seed']);feasible=[]
    for a,b in itertools.permutations(domain,2):
        key={0:a,1:b};fullchecks+=1
        if all(key[u]==v for u,v in p.items()) and all(''.join(key[u] for u in w) in c['dictionary'] for w in c['words']):feasible.append(key)
    final=dict(r['final_bindings'])
    assert all(all(key[u]==v for u,v in final.items()) for key in feasible)
    if r['status']=='MODEL_EXCLUDED':assert not feasible
    elif r['status']=='COMPLETE_WITNESS':assert feasible
    else:assert r['status']=='PROPAGATION_STALLED'
    counts[r['status']]+=1;positiveparents+=bool(feasible)
assert seen=={(pi,dm,wm) for pi in range(43) for dm in range(64) for wm in range(16)}
s=load('results/E664/v1/QUALIFICATION/summary.json');assert s['fixtures']==13 and s['all_complete']
dump(Path('results/E664/v1/QUALIFICATION/independent_qualification_audit.json'),dict(all_complete=True,status='pass_all_trace_certificates_and_full_key_soundness',fixtures=13,cases=44032,full_keys_checked=fullchecks,feasible_parents=positiveparents,counts=dict(counts),no_producer_import=True));print(dict(cases=44032,counts=dict(counts)))

