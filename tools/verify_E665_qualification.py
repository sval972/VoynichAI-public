from pathlib import Path
import sys,itertools,json,gzip,collections,random,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E665_independent_omission_trace import verify_omission_trace
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','output_freeze']:verify_bindings(load('data/metadata/E665_'+n+'.json')['bindings'])
check_guard('E665_BOUNDED_OMISSION_QUALIFICATION')
out=Path('results/E665/v1/QUALIFICATION');s=load(out/'summary.json');assert s['status']=='COMPLETE' and s['fixtures']==14 and s['primary_questions']==132096 and s['branch_questions']==1024 and s['B0_parity_cases']==44032
base={c['case_id']:c for c in read('results/E664/v1/QUALIFICATION/all_cases.jsonl.gz')};counts=collections.Counter();N=0;parity=0;full_evaluations=0;budget_key_questions=0;lastbase=None;lastfeasible=set();seen=set();start=time.monotonic()
def full_models(c,L):
    global full_evaluations
    domain=[''.join(v) for n in range(1,L+1) for v in itertools.product('ab',repeat=n)];partial=dict(c['seed']);result=[]
    for a,b in itertools.permutations(domain,2):
        key={0:a,1:b};full_evaluations+=1
        if all(key[u]==v for u,v in partial.items()):
            misses=sum(''.join(key[u] for u in w) not in c['dictionary'] for w in set(tuple(x) for x in c['words']))
            result.append((tuple(sorted(key.items())),misses))
    return result,len(domain)*(len(domain)-1)
with gzip.open(out/'primary_budget_cases.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        c=json.loads(line);b=base[c['base_case_id']];B=c['B'];r=c['result'];identity=(b['case_id'],B);assert identity not in seen and c['case_id']==f'Q{N:06}';seen.add(identity)
        verify_omission_trace(b['words'],b['dictionary'],[0,1],['a','b'],2,b['seed'],B,r)
        if lastbase!=b['case_id']:models,keys=full_models(b,2);lastbase=b['case_id'];lastfeasible=set()
        feasible={k for k,misses in models if misses<=B};assert lastfeasible<=feasible;lastfeasible=feasible;budget_key_questions+=keys
        final=dict(r['final_bindings']);assert all(all(dict(k)[u]==v for u,v in final.items()) for k in feasible)
        if r['status']=='MODEL_EXCLUDED':assert not feasible
        elif r['status']=='COMPLETE_WITNESS':assert feasible
        else:assert r['status']=='PROPAGATION_STALLED'
        if B==0:assert r['status']==b['result']['status'] and r['final_bindings']==b['result']['final_bindings'];parity+=1
        counts[r['status']]+=1;N+=1
assert seen=={(b['case_id'],B) for b in base.values() for B in range(len({tuple(w) for w in b['words']})+1)} and N==132096 and parity==44032
branches=read('results/E664/v1/LENGTH_BRANCH_QUALIFICATION/all_cases.jsonl.gz');got=read(out/'length_branch_budget_cases.jsonl.gz');rngs={1:random.Random(665104),4:random.Random(665404)};branchcounts=collections.Counter()
for c,b in zip(got,branches,strict=True):
    B=rngs[b['L']].randrange(len({tuple(w) for w in b['words']})+1);assert c['B']==B and c['base_case_id']==b['case_id'];r=c['result']
    verify_omission_trace(b['words'],b['dictionary'],[0,1],['a','b'],b['L'],b['seed'],B,r);models,keys=full_models(b,b['L']);budget_key_questions+=keys;feasible=[k for k,misses in models if misses<=B];final=dict(r['final_bindings']);assert all(all(dict(k)[u]==v for u,v in final.items()) for k in feasible)
    if r['status']=='MODEL_EXCLUDED':assert not feasible
    elif r['status']=='COMPLETE_WITNESS':assert feasible
    else:assert r['status']=='PROPAGATION_STALLED'
    branchcounts[r['status']]+=1
assert full_evaluations==1767424 and budget_key_questions==4409344
dump(out/'independent_qualification_audit.json',dict(all_complete=True,status='pass_all_omission_bounds_OTHER_classes_and_full_key_soundness',fixtures=14,primary_questions=N,branch_questions=1024,B0_strict_parity=parity,counts=dict(counts),branch_counts=dict(branchcounts),actual_full_keys_evaluated=full_evaluations,budget_key_membership_questions=budget_key_questions,P1='PASS',P2='PASS',P3='PASS',P4='PASS',no_producer_import=True,seconds=time.monotonic()-start));print(dict(primary=N,branch=1024,counts=dict(counts)))

