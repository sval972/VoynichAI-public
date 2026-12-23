from pathlib import Path
from fractions import Fraction as F
from itertools import accumulate
from bisect import bisect_right
from random import Random
from math import lcm,prod
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz,prior_checks
from tools.E269_control_spec import encode
from tools.E324_four_letter_control_spec import OBS
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E325/v1');reg=load('data/metadata/E325_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E325_blind_worlds_v1');check_guard('E325_blind_recovery_v1')
binding=load(R/'generator_binding.json');assert binding['registration_sha256']==sha('data/metadata/E325_preregistration.json')
for n,h in binding['hashes'].items():assert sha(R/(n+'.json'))==h
assert load(R/'fixtures.json')==dict(tests=12,failures=0,errors=0,pass_=True)
rows=tuple(tuple(F(*p) for p in r['conditional']) for r in readgz('results/E324/v1/candidate_profiles.jsonl.gz'))
assert len(set(rows))==48 and all(sum(row,F())==1 and min(row)>0 for row in rows)
train=load(R/'blind_training.json');held=load(R/'heldout.json');answers=load(R/'answers.json');assert len(train)==len(held)==len(answers)==96
correct={n:0 for n in (1,8,64,192)};improved=correct.copy();ties=correct.copy();forecasts=0
for wi,(b,h,a) in enumerate(zip(train,held,answers)):
    hi=wi//2;seed=100000*hi+(6011+wi%2);world=f'W{wi:03d}';assert a==dict(world=world,observable_class=hi,seed=seed) and b['world']==h['world']==world
    row=rows[hi];den=lcm(*(p.denominator for p in row));bounds=list(accumulate(p.numerator*(den//p.denominator) for p in row));rng=Random(seed)
    sample=[OBS[bisect_right(bounds,rng.randrange(den))] for _ in range(256)]
    assert b['training']==sample[:192] and h['heldout']==sample[192:]
    future=[prod((r[OBS.index(y)] for y in h['heldout']),start=F(1)) for r in rows];uniform=sum(future,F())/48
    saved=readgz(R/f'decisions_{wi:03d}.jsonl.gz');assert len(saved)==4;grades=[]
    for n,d in zip((1,8,64,192),saved):
        LL=[prod((r[OBS.index(y)] for y in b['training'][:n]),start=F(1)) for r in rows];z=24*sum(LL,F());post=[24*p/z for p in LL];single=[p/z for p in LL];best=max(LL);winners=[i for i,p in enumerate(LL) if p==best]
        expected=dict(supported=True,likelihoods=LL,class_posterior=post,single_description_posterior=single,marginal_probability=z/1152,ties=winners)
        assert d==encode(dict(world=world,n=n,inference=expected)) and sum(post,F())==1 and max(single)<=F(1,24)
        trained=sum((p*q for p,q in zip(post,future)),F());ratio=trained/uniform;assert 0<ratio<=48
        success=winners==[hi];gain=trained>uniform;correct[n]+=success;improved[n]+=gain;ties[n]+=len(winners)>1;forecasts+=1
        grades.append(dict(world=world,n=n,true_class=hi,winners=winners,unique_observable_class_correct=success,unique_labelled_key=False,heldout_joint=trained,uniform_joint=uniform,oracle_joint=future[hi],gain_ratio=ratio,improved=gain))
    savegz(R/f'graded_{wi:03d}.jsonl.gz',encode(grades));dump(R/'audit_progress.json',dict(worlds_checked=wi+1,decisions=forecasts,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
s=load(R/'producer_summary.json');assert s['answers_not_read'] and s['heldout_not_read'] and s['blind_sha256']==binding['hashes']['blind_training']
pred=dict(all384_decisions_forecasts_12_fixtures_exact=True,all_alias_caps_ties_normalizers_and_48fold_joint_bound_valid=True,at_least72of96_n192_classes_recovered=correct[192]>=72,at_least72of96_n192_heldout_joint_improved=improved[192]>=72,operational_300seconds_peak512MiB=s['operational'] and binding['operational'])
summary=dict(predictions=pred,joint_recovery_pass=all(pred.values()),worlds=96,decisions=384,heldout_forecasts=384,reserved_outputs=6144,draws=24576,correct_observable_classes=correct,improved_uniform_worlds=improved,multiple_class_ties=ties,unique_labelled_keys=0,single_description_cap=[1,24],joint_reweighting_cap=48,producer_seconds=s['seconds'],producer_memory=s['memory'],no_native_source_or_semantic_claim=True)
dump(R/'summary.json',summary);numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',**summary,independent_sequential_products_cumulative_sampling_no_inference_or_producer_import=True,qualified_E324_profile_hashes_reused_not_requalified=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(encode(summary))
