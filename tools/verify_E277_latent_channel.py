"""Independent exhaustive-path reference; no producer statistics kernel."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from math import exp,log
import ast,sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
T=time.perf_counter();O=Path('results/E277/v1');reg=load('data/metadata/E277_preregistration.json');fr=load('data/metadata/E277_audit_registration.json')
assert sha(__file__)==fr['verifier_sha256'] and sha(reg['protocol'])==reg['sha256']
for p,h in reg['code'].items():assert sha(p)==h
markers=(('aa','x'),('ab','x'),('a','z'));prior=[('a',F(1,12)),('b',F(1,12)),('aa',F(1,6)),('ab',F(1,6)),('aab',F(1,6)),('aba',F(1,6)),('abab',F(1,6))]

def enumerate_paths(word,weights):
    pending=[(0,'',F(1),(),())];done=[]
    while pending:
        i,raw,mass,masks,selected=pending.pop()
        if i==len(word):done.append((raw,mass,masks,selected));continue
        mask=tuple(k for k,(consumed,emitted) in enumerate(markers) if word[i:i+len(consumed)]==consumed)
        den=1+sum(weights[k] for k in mask)
        pending.append((i+1,raw+word[i],mass/den,masks+(mask,),selected))
        for k in mask:
            consumed,emitted=markers[k];pending.append((i+len(consumed),raw+emitted,mass*weights[k]/den,masks+(mask,),selected+(k,)))
    return done

def reference(raw,word,weights):
    paths=[p for p in enumerate_paths(word,weights) if p[0]==raw];q=sum((p[1] for p in paths),F())
    masks=defaultdict(float);chosen=[0.]*3
    if q:
        for _,mass,visits,sel in paths:
            p=float(mass/q)
            for mask in visits:masks[mask]+=p
            for k in sel:chosen[k]+=p
    return float(q),dict(masks),chosen

def compare_stats(stored,q,masks,chosen,context):
    assert abs(stored['probability']-q)<1e-10,context
    actual={ast.literal_eval(k):v for k,v in stored['mask_counts'].items()}
    assert set(actual)==set(masks),context
    assert all(abs(actual[k]-v)<1e-10 for k,v in masks.items()),context
    assert len(stored['chosen'])==3 and all(abs(a-b)<1e-10 for a,b in zip(stored['chosen'],chosen)),context

vectors=[(F(2),F(1,2),F(3)),(F(1,3),F(4),F(1,2))];raws={};paths_total=0
for wi,wts in enumerate(vectors):
    for n in range(6):
        for seq in product('ab',repeat=n):
            w=''.join(seq);pp=enumerate_paths(w,wts);assert sum((p[1] for p in pp),F())==1;paths_total+=len(pp)
            raws[wi,w]=sorted(set(p[0] for p in pp))
records=readgz(O/'word_statistics.jsonl.gz');assert len(records)==sum(len(v) for v in raws.values());seen=set()
for r in records:
    key=(r['weight_index'],r['word'],r['raw']);assert key not in seen and r['raw'] in raws[key[:2]];seen.add(key)
    q,m,c=reference(r['raw'],r['word'],vectors[r['weight_index']]);compare_stats(r['statistics'],q,m,c,key)

expected=defaultdict(F)
for word,p in prior:
    for raw,q,m,c in enumerate_paths(word,vectors[0]):expected[raw]+=1000*p*q
data=load(O/'source_data.json');assert sum(expected.values(),F())==1000 and len(expected)==32
assert {r['raw']:F(*r['count']) for r in data['observations']}==expected
assert [(w,F(*p)) for w,p in data['source_prior']]==prior and data['action_paths_not_passed_to_fit']

def full_expectation(theta):
    weights=[exp(t) for t in theta];ll=0.;masks=defaultdict(float);chosen=[0.]*3;posts={}
    for raw,n in expected.items():
        refs=[(w,float(p),reference(raw,w,weights)) for w,p in prior];z=sum(p*r[0] for w,p,r in refs);assert z>0;ll+=float(n)*log(z);post={};localmask=defaultdict(float);localchoose=[0.]*3
        for w,p,(q,mm,cc) in refs:
            posterior=p*q/z
            if not posterior:continue
            post[w]=posterior
            for mask,v in mm.items():localmask[mask]+=posterior*v;masks[mask]+=float(n)*posterior*v
            for k,v in enumerate(cc):localchoose[k]+=posterior*v;chosen[k]+=float(n)*posterior*v
        posts[raw]=dict(evidence=z,posterior=post,mask_counts=dict(localmask),chosen=localchoose)
    return ll,ll-sum(t*t for t in theta)/2,dict(masks),chosen,posts

fit=load(O/'fit.json');trace=fit['trace'];assert [r['iteration'] for r in trace]==list(range(61));old=None;checked_updates=0
for r in trace:
    ll,objective,masks,chosen,posts=full_expectation(r['theta']);assert abs(ll-r['log_likelihood'])<1e-8 and abs(objective-r['penalized_objective'])<1e-8
    if old is not None:
        assert objective>=old[1]-1e-8
        weights=[exp(t) for t in r['theta']];gradient=[t-c for t,c in zip(r['theta'],old[3])]
        for mask,n in old[2].items():
            den=1+sum(weights[k] for k in mask)
            for k in mask:gradient[k]+=n*weights[k]/den
        assert max(abs(g) for g in gradient)<=1.0001e-5,(r['iteration'],gradient)
        assert abs(max(abs(a-b) for a,b in zip(r['theta'],old[0]))-r['max_theta_change'])<1e-12;checked_updates+=1
    old=(r['theta'],objective,masks,chosen)
stored_posts=readgz(O/'posteriors.jsonl.gz');assert len(stored_posts)==32;ambiguities=0
for row in stored_posts:
    ref=posts[row['raw']];assert abs(row['evidence']-ref['evidence'])<1e-10 and set(row['posterior'])==set(ref['posterior'])
    assert all(abs(row['posterior'][w]-v)<1e-10 for w,v in ref['posterior'].items());assert abs(sum(row['posterior'].values())-1)<1e-10
    actual={ast.literal_eval(k):v for k,v in row['mask_counts'].items()};assert set(actual)==set(ref['mask_counts']) and all(abs(actual[k]-v)<1e-10 for k,v in ref['mask_counts'].items())
    assert all(abs(a-b)<1e-10 for a,b in zip(row['chosen'],ref['chosen']));ambiguities+=len(row['posterior'])>=2
summary=load(O/'summary.json');assert summary['output_cases']==len(records)==1376 and summary['enumerated_action_paths']==paths_total==1376 and summary['word_model_cases']==126 and summary['EM_updates']==60
pred=dict(all_DP_probabilities_match_exhaustive=True,all_60_penalized_updates_nondecreasing=True,final_penalized_objective_improves=trace[-1]['penalized_objective']>trace[0]['penalized_objective']+1e-3,positive_canonical_ambiguity_retained=ambiguities>0);assert pred==summary['predictions'] and summary['joint_descriptive_pass']==all(pred.values())
fixtures=load(O/'fixtures.json');assert fixtures['tests']==20 and fixtures['errors']==fixtures['failures']==0 and fixtures['pass_']
prior_hashes=prior_checks();assert not (O/'validation.json').exists();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=20,exact_rational_model_cases=126,output_probability_and_expected_count_checks=1376,exhaustive_paths=1376,exact_expected_observation_counts=32,independent_EM_likelihood_and_M_step_checks=checked_updates,posterior_checks=32,ambiguous_observations=ambiguities,prior_unique_hash_checks=len(prior_hashes),all_registered_predictions_PASS=True,no_producer_kernel_used_for_reference=True,seconds=time.perf_counter()-T));print(dict(status='verified',output_checks=1376,EM_updates=60,ambiguities=ambiguities))
