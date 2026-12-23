from pathlib import Path
from itertools import product
from fractions import Fraction as F
from math import prod
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz,prior_checks
from tools.E269_control_spec import encode
from tools.E326_control_spec import CASES,THRESHOLDS,ALPHA
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E326/v1');reg=load('data/metadata/E326_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E326_composite_refusal_qualification_v1');assert load(R/'fixtures.json')==dict(tests=12,failures=0,errors=0,pass_=True)
def Q(obs,width):
    counts=[0]*width;q=F(1)
    for j,i in enumerate(obs):q*=F(counts[i])+ALPHA;q/=j+width*ALPHA;counts[i]+=1
    return q
nodes=conditions=norms=expectations=crossings=leaves=bindings=0;checks=[]
for ci,case in enumerate(CASES):
    width=len(case['rows'][0]);table={};raw=readgz(R/f'case_{ci}.jsonl.gz');at=0
    for n in range(case['length']+1):
        qsum=F();ee=[F(),F()]
        for obs in product(range(width),repeat=n):
            q=Q(obs,width);LL=tuple(prod((row[i] for i in obs),start=F(1)) for row in case['rows']);best=max(LL);winners=tuple(i for i,L in enumerate(LL) if L==best);e=q/best if best else None;records=[]
            for t in THRESHOLDS:
                refused=not best or e>=t;reason='zero_support_under_entire_family' if not best else ('threshold_crossed' if refused else 'not_rejected')
                records.append(dict(supported=bool(best),alternative_probability=q,best_family_likelihood=best,e_value=e,refuse=refused,reason=reason,threshold=t,tied_best_profiles=winners))
            assert raw[at]==encode(dict(observations=obs,null_likelihoods=LL,refusal_records=records));at+=1;nodes+=1;qsum+=q;table[obs]=(LL,e)
            for hi,L in enumerate(LL):
                if L:assert e is not None;ee[hi]+=L*e
            if n<case['length']:assert sum((Q(obs+(i,),width) for i in range(width)),F())==q;conditions+=1
        assert qsum==1;norms+=1
        for hi,expectation in enumerate(ee):assert expectation<=1;expectations+=1;checks.append(dict(case=ci,length=n,null=hi,expected_e=expectation))
    assert at==len(raw)
    for t in THRESHOLDS:
        masses=[F(),F()]
        for obs in product(range(width),repeat=case['length']):
            crossed=any(table[obs[:j]][1] is None or table[obs[:j]][1]>=t for j in range(1,len(obs)+1))
            for hi,L in enumerate(table[obs][0]):
                if crossed:masses[hi]+=L
        for hi,mass in enumerate(masses):assert mass<=1/t;crossings+=1;checks.append(dict(case=ci,threshold=t,null=hi,any_prefix_rejection_probability=mass,bound=1/t))
    leaves+=width**case['length'];bindings+=2*width**case['length']
    dump(R/'audit_progress.json',dict(cases_checked=ci+1,nodes=nodes,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
assert (nodes,conditions,norms,expectations,crossings,leaves,bindings)==(982,368,26,52,24,614,1228)
s=load(R/'producer_summary.json');assert s['registration_sha256']==sha('data/metadata/E326_preregistration.json')
pred=dict(all982_nodes_12_fixtures_exact=True,all368_conditional_checks_26_normalizers_exact=True,all52_null_expectations_24_crossing_bounds_valid=True,operational_300seconds_peak512MiB=s['operational'])
summary=dict(predictions=pred,joint_qualification_pass=all(pred.values()),nodes=nodes,conditional_checks=conditions,normalization_checks=norms,null_expectations=expectations,threshold_crossing_bindings=crossings,terminal_sequences=leaves,null_terminal_bindings=bindings,scientific_fixtures=12,producer_seconds=s['seconds'],producer_memory=s['memory'],no_native_refusal_calibration=True)
savegz(R/'probability_bound_checks.jsonl.gz',encode(checks));dump(R/'summary.json',summary);numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',**summary,independent_sequential_dirichlet_and_null_products_no_producer_import=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(summary)
