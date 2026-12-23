from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
from math import exp
import sys,time,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E281_independent_reference import enumerate_paths,mixture,expectation
T=time.perf_counter();O=Path('results/E281/v1');reg=load('data/metadata/E281_preregistration.json');audit=load('data/metadata/E281_audit_registration.json')
for p,h in audit['code'].items():assert sha(p)==h
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists()
words=sorted(''.join(x) for n in range(5) for x in product('ab',repeat=n));prior=[(w,F(i+1,496)) for i,w in enumerate(words)]
units_cases=[('x','xy'),('a','aa'),('ü','xy')];weights_cases=[(F(1,4),F(1,8),F(1,5),F(1,10)),(F(2),F(3),F(1,2),F(1,3))]
rows=readgz(O/'observation_statistics.jsonl.gz');assert rows==readgz(O/'observation_statistics_progress.jsonl.gz')
groups=load(O/'groups.json');assert groups==load(O/'groups_progress.json') and len(groups)==6
def check_stats(s,reference):
    z,p,q,m,c=reference
    assert abs(s['evidence']-float(z))<1e-10
    if 'root_backward_evidence' in s:assert abs(s['root_backward_evidence']-float(z))<1e-10
    assert set(s['posterior'])==set(p) and all(abs(s['posterior'][w]-float(v))<1e-10 for w,v in p.items())
    assert set(s['conditional_probabilities'])==set(q) and all(abs(s['conditional_probabilities'][w]-float(v))<1e-10 for w,v in q.items())
    actual={ast.literal_eval(k):v for k,v in s['mask_counts'].items() if v!=0}
    assert set(actual)==set(m) and all(abs(actual[k]-float(v))<1e-10 for k,v in m.items())
    assert len(s['chosen'])==4 and all(abs(a-float(b))<1e-10 for a,b in zip(s['chosen'],c))
    assert abs(sum(s['posterior'].values())-1)<1e-10
checks=0;paths=0;word_checks=0;normalizations=[]
for ci,units in enumerate(units_cases):
    for wi,weights in enumerate(weights_cases):
        refs={}
        for word,p in prior:
            refs[word],n=enumerate_paths(word,units,weights);paths+=n
            assert sum((s[0] for s in refs[word].values()),F())==1
        queries=sorted({raw for word in words for raw in refs[word]});actual=[r for r in rows if r['case']==ci and r['weight_index']==wi]
        assert [r['raw'] for r in actual]==queries
        for r in actual:
            ref=mixture(prior,refs,r['raw']);check_stats(r['statistics'],ref);checks+=1;word_checks+=len(ref[2])
            assert r['statistics']['states']>0 and r['statistics']['edges']>=0
        total=sum((mixture(prior,refs,raw)[0] for raw in queries),F());assert total==1;normalizations.append(float(total))
        g=groups[ci*2+wi];assert g['case']==ci and g['weight_index']==wi and g['queries']==len(queries) and abs(g['sum_evidence']-1)<1e-10
        assert g['graph_states']==sum(r['statistics']['states'] for r in actual) and g['graph_edges']==sum(r['statistics']['edges'] for r in actual)
        dump(O/'audit_progress.json',dict(case=ci,weight_index=wi,observation_checks=checks,word_checks=word_checks,seconds=time.perf_counter()-T))
        print(dict(verified_case=ci,weight_index=wi,checks=checks),flush=True)
fitprior=[('a',F(1,4)),('b',F(1,4)),('aa',F(1,8)),('ab',F(1,8)),('ba',F(1,8)),('bb',F(1,8))];counts=defaultdict(F)
for word,p in fitprior:
    for raw,(q,m,c) in enumerate_paths(word,units_cases[0],weights_cases[0])[0].items():counts[raw]+=1000*p*q
data=load(O/'fit_data.json');assert [(w,F(*p)) for w,p in data['prior']]==fitprior and dict((r,F(*n)) for r,n in data['observations'])==counts
assert sum(counts.values(),F())==1000 and len(counts)==20
fit=load(O/'fit.json');trace=fit['trace'];assert [r['iteration'] for r in trace]==list(range(61));previous=None
for row in trace:
    ll,obj,mm,cc,records=expectation(fitprior,counts,units_cases[0],row['theta'])
    assert abs(ll-row['log_likelihood'])<1e-8 and abs(obj-row['penalized_objective'])<1e-8
    if previous:
        assert obj>=previous[0]-1e-8;gradient=[t-c for t,c in zip(row['theta'],previous[2])];weights=[exp(t) for t in row['theta']]
        for mask,n in previous[1].items():
            denominator=1+sum(weights[k] for k in mask)
            for k in mask:gradient[k]+=n*weights[k]/denominator
        assert max(abs(g) for g in gradient)<=1.0001e-5
    previous=(obj,mm,cc)
    if time.perf_counter()-T>1200:raise RuntimeError('registered 20-minute independent audit cap')
for (raw,n),s in zip(data['observations'],fit['final_statistics']['records']):check_stats(s,records[raw])
assert len(fit['final_statistics']['records'])==20 and abs(fit['final_statistics']['log_likelihood']-ll)<1e-8
f=load(O/'fixtures.json');assert f['tests']==25 and f['pass_'] and f['errors']==f['failures']==0
s=load(O/'summary.json');assert s['observations']==checks and s['groups']==groups and s['fixtures']==25 and s['EM_updates']==60
assert s['initial_log_likelihood']==trace[0]['log_likelihood'] and s['final_log_likelihood']==trace[-1]['log_likelihood']
pred=dict(independent_exhaustive_agreement=True,all_six_total_evidences_normalized=normalizations==[1.]*6,penalized_progress_and_improvement=trace[-1]['penalized_objective']>=trace[0]['penalized_objective']+.001)
assert s['producer_predictions']==dict(independent_exhaustive_agreement_pending=True,all_six_total_evidences_normalized=True,penalized_progress_and_improvement=pred['penalized_progress_and_improvement'])
old=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],observation_statistics_checks=checks,conditional_word_posterior_checks=word_checks,exhaustive_paths=paths,normalized_models=6,EM_likelihood_checks=61,EM_Mstep_gradient_checks=60,fit_posterior_checks=20,fixtures=25,predictions=pred,joint_qualification_pass=all(pred.values()),prior_unique_hash_checks=len(old),no_producer_kernel_in_expected_reference=True,seconds=time.perf_counter()-T));print(dict(status='verified',observations=checks,word_checks=word_checks,EMupdates=60))
