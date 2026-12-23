from pathlib import Path
from fractions import Fraction as F
from math import exp
import sys,time,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E285_control_spec import CASES,FIT_PRIOR
from tools.E285_independent_reference import enumerate_paths,expectation
T=time.perf_counter();O=Path('results/E293/v1');reg=load('data/metadata/E293_preregistration.json');audit=load('data/metadata/E293_audit_registration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();f=load(O/'fixtures.json');assert f['tests']==10 and f['pass_'] and not f['errors'] and not f['failures'];cases=load(O/'cases.json');assert cases==load(O/'progress.json') and len(cases)==4;llchecks=0;gradchecks=0;cutchecks=0;posteriorchecks=0
for ci,case in enumerate(CASES):
    counts={}
    for word,p in FIT_PRIOR:
        for raw,(q,c,r,b) in enumerate_paths(word,case['units'],2,case['rules'],case['background'],case['weights'])[0].items():counts[raw]=counts.get(raw,F())+1000*p*q
    assert sum(counts.values(),F())==1000;data=load(O/f'case_{ci}_data.json');assert [(w,F(*p)) for w,p in data['prior']]==list(FIT_PRIOR) and {raw:F(*n) for raw,n in data['observations']}==counts and data['exact_expected_counts'];fits=readgz(O/f'case_{ci}_fits.jsonl.gz');assert len(fits)==1;fits=fits[0];assert fits['original']==fits['uninterrupted']==fits['segmented'];fit=fits['original'];trace=fit['trace'];assert [r['iteration'] for r in trace]==list(range(61)) and trace[0]['theta']==[0.]*len(case['rules'])
    previous=None
    for row in trace:
        ll,obj,contexts,chosen,records=expectation(FIT_PRIOR,counts,case,row['theta']);assert abs(row['log_likelihood']-ll)<1e-7 and abs(row['penalized_objective']-obj)<1e-7;llchecks+=1
        if previous is not None:
            oldcontexts,oldchosen=previous;weights=[exp(t) for t in row['theta']];gradient=[t-n for t,n in zip(row['theta'],oldchosen)]
            for (remaining,mask),n in oldcontexts.items():
                denominator=1+len(case['units'])*remaining*float(case['background'])+sum(weights[k] for k in mask)
                for k in mask:gradient[k]+=n*weights[k]/denominator
            assert max([0.]+[abs(g) for g in gradient])<=1.01e-5;gradchecks+=1
        previous=(contexts,chosen)
    assert all(b['penalized_objective']>=a['penalized_objective']-1e-7 for a,b in zip(trace,trace[1:])) and fit['theta']==trace[-1]['theta'] and fit['iterations']==60 and fit['ridge']==1 and fit['fixed_background']==float(case['background'])
    final=fit['final_statistics'];actual={ast.literal_eval(k):n for k,n in final['context_counts'].items() if n!=0};assert set(actual)==set(contexts) and all(abs(actual[k]-n)<1e-7 for k,n in contexts.items()) and all(abs(a-b)<1e-7 for a,b in zip(final['chosen_rules'],chosen)) and abs(final['log_likelihood']-ll)<1e-7 and abs(final['penalized_objective']-obj)<1e-7
    for (raw,count),stats in zip(sorted(counts.items()),final['records']):
        z,post,q,c,r,b=records[raw];assert abs(stats['evidence']-float(z))<1e-10 and set(stats['posterior'])==set(post) and set(stats['conditional_probabilities'])==set(q)
        for word in post:assert abs(stats['posterior'][word]-float(post[word]))<1e-10 and abs(stats['conditional_probabilities'][word]-float(q[word]))<1e-10;posteriorchecks+=1
        actual={ast.literal_eval(k):n for k,n in stats['context_counts'].items() if n!=0};assert set(actual)==set(c) and all(abs(actual[k]-float(n))<1e-7 for k,n in c.items()) and all(abs(a-float(b))<1e-7 for a,b in zip(stats['chosen_rules'],r)) and all(abs(a-float(b))<1e-7 for a,b in zip(stats['chosen_background'],b))
    assert cases[ci]['case']==ci and cases[ci]['observations']==len(counts) and cases[ci]['total_expected_count']==1000 and cases[ci]['all_execution_fields_equal_exactly']
    for cut,budget in zip(cases[ci]['cuts'],[7,23,60]):assert cut['iterations']==budget and sha(cut['path'])==cut['sha256'] and load(cut['path'])==trace[:budget+1];cutchecks+=1
    dump(O/'audit_progress.json',dict(case=ci,likelihood_checks=llchecks,gradient_checks=gradchecks,seconds=time.perf_counter()-T))
    if time.perf_counter()-T>600:raise RuntimeError('registered ten-minute source-free audit cap')
assert llchecks==244 and gradchecks==240 and cutchecks==12;s=load(O/'summary.json');assert s['cases']==4 and s['EM_updates_each']==60 and s['checkpoint_cuts']==[7,23,60] and s['all_execution_fields_equal_exactly'] and s['source_free_only'];prior=prior_checks();pred=dict(exact_original_uninterrupted_segmented_agreement=True,independent_likelihood_and_Mstep_gradients=True,checkpoints_roundtrip_rejection_and_interruption_fixtures=True)
dump(O/'validation.json',dict(status='pass',code=audit['code'],scientific_fixtures=10,cases=4,training_likelihood_checks=llchecks,Mstep_gradient_checks=gradchecks,checkpoint_prefix_checks=cutchecks,final_word_probability_posterior_checks=posteriorchecks,predictions=pred,joint_qualification_pass=all(pred.values()),prior_unique_hash_checks=len(prior),no_producer_expectation_or_optimizer_kernel_in_reference=True,exact_replay_not_physical_torn_write_guarantee=True,source_free_only=True,seconds=time.perf_counter()-T));print(dict(status='PASS',predictions=pred))
