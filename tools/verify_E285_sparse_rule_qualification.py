from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
from math import exp
import sys,time,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E285_independent_reference import enumerate_paths,mixture,expectation
T=time.perf_counter();O=Path('results/E285/v1');reg=load('data/metadata/E285_preregistration.json');audit=load('data/metadata/E285_audit_registration.json')
for p,h in audit['code'].items():assert sha(p)==h
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists()
cases=[dict(units=('x','xy'),rules=(('aa','x'),('a','xy')),background=F(1,1000),weights=(F(2),F(1,2))),dict(units=('a','aa'),rules=(('a','a'),('ba','aa')),background=F(1,1000),weights=(F(1,3),F(4))),dict(units=('x','xx'),rules=(('a','x'),('aa','x'),('ab','xx')),background=F(1,5),weights=(F(1,4),F(2),F(3))),dict(units=('x','xy'),rules=(),background=F(1,1000),weights=())]
words=sorted(''.join(x) for n in range(5) for x in product('ab',repeat=n));prior=[(w,F(i+1,496)) for i,w in enumerate(words)]
wordrows=readgz(O/'word_statistics.jsonl.gz');assert wordrows==readgz(O/'word_statistics_progress.jsonl.gz')
observationrows=readgz(O/'observation_statistics.jsonl.gz');assert observationrows==readgz(O/'observation_statistics_progress.jsonl.gz')
groups=load(O/'groups.json');assert groups==load(O/'groups_progress.json') and len(groups)==4
refs={};paths=0;wordchecks=0;observationchecks=0;postchecks=0
for ci,case in enumerate(cases):
    refs[ci]={}
    for word in words:
        references,n=enumerate_paths(word,case['units'],2,case['rules'],case['background'],case['weights']);refs[ci][word]=references;paths+=n
        assert sum((r[0] for r in references.values()),F())==1
    expected=[(word,raw) for word in words for raw in sorted(refs[ci][word])];actual=[r for r in wordrows if r['case']==ci]
    assert [(r['word'],r['raw']) for r in actual]==expected
    for row in actual:
        q,c,r,b=refs[ci][row['word']][row['raw']];s=row['statistics'];assert abs(s['probability']-float(q))<1e-10
        contexts={ast.literal_eval(k):n for k,n in s['context_counts'].items() if n!=0};assert set(contexts)==set(c) and all(abs(contexts[k]-float(n/q))<1e-10 for k,n in c.items())
        assert len(s['chosen_rules'])==len(case['rules']) and all(abs(n-float(r.get(k,F())/q))<1e-10 for k,n in enumerate(s['chosen_rules']))
        assert len(s['chosen_background'])==4 and all(abs(n-float(b.get(k,F())/q))<1e-10 for k,n in enumerate(s['chosen_background']));wordchecks+=1
    rawwords=sorted({raw for word in words for raw in refs[ci][word]});actual=[r for r in observationrows if r['case']==ci];assert [r['raw'] for r in actual]==rawwords
    exacttotal=F()
    for row in actual:
        z,p,q,c,r,b=mixture(prior,refs[ci],row['raw'],len(case['rules']),4);exacttotal+=z;s=row['statistics']
        assert abs(s['evidence']-float(z))<1e-10 and sorted(s['posterior'])==sorted(s['conditional_probabilities'])==sorted(p)
        assert all(abs(s['posterior'][w]-float(n))<1e-10 for w,n in p.items()) and all(abs(s['conditional_probabilities'][w]-float(n))<1e-10 for w,n in q.items())
        contexts={ast.literal_eval(k):n for k,n in s['context_counts'].items() if n!=0};assert set(contexts)==set(c) and all(abs(contexts[k]-float(n))<1e-10 for k,n in c.items())
        assert all(abs(a-float(v))<1e-10 for a,v in zip(s['chosen_rules'],r)) and all(abs(a-float(v))<1e-10 for a,v in zip(s['chosen_background'],b))
        assert abs(sum(s['posterior'].values())-1)<1e-10;postchecks+=len(p);observationchecks+=1
        # Equal signatures must agree with each independently enumerated word.
        signatures={}
        for word,probability in q.items():
            literal=tuple(sum(1<<j for j,letter in enumerate(row['raw']) if letter==char) for char in word)
            available=tuple(tuple(k for k,(spelling,unit) in enumerate(case['rules']) if word.startswith(spelling,i)) for i in range(len(word)))
            key=(literal,available)
            if key in signatures:assert signatures[key]==probability
            else:signatures[key]=probability
        assert s['groups']==len(signatures) and s['inverse_states']>0
    assert exacttotal==1 and abs(groups[ci]['total_evidence']-1)<1e-10 and groups[ci]['observations']==len(rawwords) and groups[ci]['word_models']==31
    assert groups[ci]['signature_groups']==sum(r['statistics']['groups'] for r in actual)
    dump(O/'audit_progress.json',dict(case=ci,word_checks=wordchecks,observation_checks=observationchecks,seconds=time.perf_counter()-T));print(dict(verified_case=ci,word_checks=wordchecks),flush=True)
fitprior=[('a',F(1,4)),('b',F(1,4)),('aa',F(1,8)),('ab',F(1,8)),('ba',F(1,8)),('bb',F(1,8))];counts=defaultdict(F);case=cases[0]
for word,p in fitprior:
    for raw,(q,c,r,b) in refs[0][word].items():counts[raw]+=1000*p*q
data=load(O/'fit_data.json');assert [(w,F(*p)) for w,p in data['prior']]==fitprior and dict((raw,F(*n)) for raw,n in data['observations'])==counts and sum(counts.values(),F())==1000
fit=load(O/'fit.json');trace=fit['trace'];assert [r['iteration'] for r in trace]==list(range(61));previous=None
for row in trace:
    ll,obj,contexts,chosen,records=expectation(fitprior,counts,case,row['theta']);assert abs(ll-row['log_likelihood'])<1e-8 and abs(obj-row['penalized_objective'])<1e-8
    if previous:
        assert obj>=previous[0]-1e-8;weights=[exp(t) for t in row['theta']];gradient=[t-c for t,c in zip(row['theta'],previous[2])]
        for (remaining,mask),n in previous[1].items():
            den=1+len(case['units'])*remaining*float(case['background'])+sum(weights[k] for k in mask)
            for k in mask:gradient[k]+=n*weights[k]/den
        assert max(abs(g) for g in gradient)<=1.0001e-5
    previous=(obj,contexts,chosen)
    if time.perf_counter()-T>600:raise RuntimeError('registered ten-minute qualification audit cap')
assert len(fit['final_statistics']['records'])==len(counts)
for (raw,n),s in zip(data['observations'],fit['final_statistics']['records']):
    z,p,q,c,r,b=records[raw];assert abs(s['evidence']-float(z))<1e-10 and set(s['posterior'])==set(p) and all(abs(s['posterior'][w]-float(n))<1e-10 for w,n in p.items())
    actual={ast.literal_eval(k):n for k,n in s['context_counts'].items() if n!=0};assert set(actual)==set(c) and all(abs(actual[k]-float(n))<1e-10 for k,n in c.items())
    assert all(abs(a-float(v))<1e-10 for a,v in zip(s['chosen_rules'],r)) and all(abs(a-float(v))<1e-10 for a,v in zip(s['chosen_background'],b))
f=load(O/'fixtures.json');assert f['tests']==31 and f['pass_'] and f['errors']==f['failures']==0
s=load(O/'summary.json');assert s['word_models']==124 and s['word_output_cases']==wordchecks and s['observation_cases']==observationchecks and s['independent_reference_paths']==paths and s['groups']==groups and s['fixtures']==31 and s['EM_updates']==60
assert s['initial_log_likelihood']==trace[0]['log_likelihood'] and s['final_log_likelihood']==trace[-1]['log_likelihood']
pred=dict(exhaustive_probability_moment_posterior_agreement=True,grouped_word_statistics_preserved=True,penalized_progress_and_improvement=trace[-1]['penalized_objective']>=trace[0]['penalized_objective']+.001)
assert s['producer_predictions']==dict(exhaustive_probability_moment_posterior_agreement_pending=True,grouped_word_statistics_preserved_pending=True,penalized_progress_and_improvement=pred['penalized_progress_and_improvement'])
old=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],fixtures=31,word_probability_fixedbase_rule_background_count_checks=wordchecks,exhaustive_paths=paths,complete_candidate_posterior_observations=observationchecks,conditional_word_posterior_checks=postchecks,normalized_word_models=124,normalized_mixture_models=4,EM_likelihood_checks=61,EM_fixed_base_Mstep_gradient_checks=60,fit_posterior_checks=len(counts),predictions=pred,joint_qualification_pass=all(pred.values()),prior_unique_hash_checks=len(old),no_producer_statistics_or_optimizer_kernel_in_reference=True,seconds=time.perf_counter()-T));print(dict(status='verified',word_checks=wordchecks,EMupdates=60))
