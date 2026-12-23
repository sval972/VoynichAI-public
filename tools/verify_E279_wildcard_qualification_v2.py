"""Complete independently implemented wildcard path enumeration."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from math import exp,log
import ast,sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E269_control_spec import encode
T=time.perf_counter();O=Path('results/E279/v1');reg=load('data/metadata/E279_preregistration.json');fr=load('data/metadata/E279_audit_v2_registration.json')
assert sha(__file__)==fr['verifier_sha256']
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
units=('x','xy');weights=((F(1,4),F(1,8),F(1,5),F(1,10)),(F(2),F(3),F(1,2),F(1,3)));prior=[('a',F(1,4)),('b',F(1,4)),('aa',F(1,8)),('ab',F(1,8)),('ba',F(1,8)),('bb',F(1,8))]
words=[''.join(x) for n in range(6) for x in product('ab',repeat=n)]

def enumerate_outputs(word,wts):
    pending=[(0,'',F(1),(),())];outputs={};count=0
    while pending:
        i,raw,p,masks,chosen=pending.pop()
        if i==len(word):
            count+=1
            if raw not in outputs:outputs[raw]=[F(),defaultdict(F),defaultdict(F)]
            row=outputs[raw];row[0]+=p
            for mask in masks:row[1][mask]+=p
            for k in chosen:row[2][k]+=p
            continue
        active=tuple(k for k in range(4) if i+(k%2+1)<=len(word));den=1+sum(wts[k] for k in active)
        pending.append((i+1,raw+word[i],p/den,masks+(active,),chosen))
        for k in active:pending.append((i+k%2+1,raw+units[k//2],p*wts[k]/den,masks+(active,),chosen+(k,)))
    return outputs,count

references={};positive=defaultdict(set);paths=0
for wi,wts in enumerate(weights):
    for word in words:
        out,count=enumerate_outputs(word,wts);assert sum((r[0] for r in out.values()),F())==1;references[wi,word]=out;paths+=count
        for raw in out:positive[raw].add(word)
records=readgz(O/'word_statistics.jsonl.gz');assert len(records)==sum(len(r) for r in references.values())==27190 and paths==36854;seen=set()
for row in records:
    key=(row['weight_index'],row['word'],row['raw']);assert key not in seen;seen.add(key);q,mm,cc=references[key[:2]][key[2]];s=row['statistics'];assert abs(s['probability']-float(q))<1e-10
    actual={ast.literal_eval(k):v for k,v in s['mask_counts'].items() if v!=0};assert set(actual)==set(mm) and all(abs(actual[k]-float(n/q))<1e-10 for k,n in mm.items())
    assert len(s['chosen'])==4 and all(abs(s['chosen'][k]-float(cc.get(k,F())/q))<1e-10 for k in range(4))
queries=readgz(O/'inverse_records.jsonl.gz');assert len(queries)==len(positive)==1365
for row in queries:assert row['candidates']==sorted(positive[row['raw']]) and row['visited_states']>0
expected=defaultdict(F)
for word,p in prior:
    for raw,(q,mm,cc) in references[0,word].items():expected[raw]+=1000*p*q
data=load(O/'source_data.json');assert data['no_expansion_strings_supplied'] and data['no_generation_paths_supplied_to_fit'];assert [(w,F(*p)) for w,p in data['source_prior']]==prior
assert {r['raw']:F(*r['count']) for r in data['observations']}==expected and sum(expected.values(),F())==1000 and len(expected)==20

def expectation(theta):
    refs={w:enumerate_outputs(w,[exp(t) for t in theta])[0] for w,p in prior};ll=0.;mm=defaultdict(float);cc=[0.]*4;posts={}
    for raw,n in expected.items():
        z=sum(float(p)*float(refs[w].get(raw,[0])[0]) for w,p in prior);assert z>0;ll+=float(n)*log(z);posterior={};localm=defaultdict(float);localc=[0.]*4
        for word,p in prior:
            if raw not in refs[word]:continue
            q,m,c=refs[word][raw];mass=float(p)*float(q)/z;posterior[word]=mass
            for mask,total in m.items():localm[mask]+=mass*float(total/q);mm[mask]+=float(n)*mass*float(total/q)
            for k,total in c.items():localc[k]+=mass*float(total/q);cc[k]+=float(n)*mass*float(total/q)
        posts[raw]=dict(evidence=z,posterior=posterior,mask_counts=dict(localm),chosen=localc)
    return ll,ll-sum(t*t for t in theta)/2,dict(mm),cc,posts

fit=load(O/'fit.json');trace=fit['trace'];assert [r['iteration'] for r in trace]==list(range(61));previous=None
for row in trace:
    ll,obj,mm,cc,posts=expectation(row['theta']);assert abs(ll-row['log_likelihood'])<1e-8 and abs(obj-row['penalized_objective'])<1e-8
    if previous:
        assert obj>=previous[1]-1e-8;ww=[exp(t) for t in row['theta']];gradient=[t-c for t,c in zip(row['theta'],previous[3])]
        for mask,n in previous[2].items():
            den=1+sum(ww[k] for k in mask)
            for k in mask:gradient[k]+=n*ww[k]/den
        assert max(abs(g) for g in gradient)<=1.0001e-5
    previous=(row['theta'],obj,mm,cc)
stored=readgz(O/'posteriors.jsonl.gz');assert len(stored)==20
for row in stored:
    ref=posts[row['raw']];assert abs(row['evidence']-ref['evidence'])<1e-10 and set(row['posterior'])==set(ref['posterior'])
    assert all(abs(row['posterior'][w]-p)<1e-10 for w,p in ref['posterior'].items()) and abs(sum(row['posterior'].values())-1)<1e-10
    actual={ast.literal_eval(k):v for k,v in row['mask_counts'].items() if v!=0};assert set(actual)==set(ref['mask_counts']) and all(abs(actual[k]-v)<1e-10 for k,v in ref['mask_counts'].items())
    assert all(abs(a-b)<1e-10 for a,b in zip(row['chosen'],ref['chosen']))
limits=load(O/'symmetry_limits.json');assert len(limits)==3
for index,theta in enumerate([[log(float(w)) for w in vector] for vector in weights]+[fit['theta']]):
    refs=[enumerate_outputs(word,[exp(t) for t in theta])[0]['x'][0] for word in ['aa','ab','ba','bb']];assert len(set(refs))==1
    posterior=expectation(theta)[-1]['x']['posterior'];assert max(posterior.values())<=.5+1e-12
    assert limits[index]['equal_likelihoods']==[float(q) for q in refs] and all(abs(limits[index]['posterior'][w]-p)<1e-10 for w,p in posterior.items())
fixtures=load(O/'fixtures.json');assert fixtures['tests']==24 and fixtures['errors']==fixtures['failures']==0 and fixtures['pass_']
s=load(O/'summary.json');assert (s['word_model_cases'],s['probability_expected_count_cases'],s['enumerated_paths'],s['inverse_queries'],s['source_observations'],s['fixtures'],s['EM_updates'])==(126,27190,36854,1365,20,24,60)
pred=dict(all_probabilities_expected_counts_match_exhaustive=True,all_inverse_sets_match_bruteforce=True,penalized_EM_progress_and_improvement=trace[-1]['penalized_objective']>=trace[0]['penalized_objective']+.001,whole_marker_symmetry_and_half_confidence_bound=True);assert pred==s['predictions'] and s['joint_descriptive_pass']==all(pred.values())
prior_hashes=prior_checks();assert not (O/'validation_v2.json').exists();dump(O/'validation_v2.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=24,word_model_cases=126,probability_expected_count_checks=27190,exhaustive_paths=36854,complete_inverse_set_checks=1365,exact_expected_data_checks=20,independent_EM_likelihood_Mstep_checks=60,posterior_checks=20,whole_marker_symmetry_models=3,prior_unique_hash_checks=len(prior_hashes),all_registered_predictions_PASS=True,no_producer_kernel_in_expected_reference=True,seconds=time.perf_counter()-T));print(dict(status='verified',probabilities=27190,inverse_sets=1365,EMupdates=60))
