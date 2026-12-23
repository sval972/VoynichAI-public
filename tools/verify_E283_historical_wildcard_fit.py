from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from math import exp,log,log2,inf
import sys,time,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E280_independent_support import recognizer
from tools.E282_independent_word_reference import prepare
from tools.E283_independent_reference import grouped,observation,fixtures
T=time.perf_counter();O=Path('results/E283/v2');reg=load('data/metadata/E283_preregistration.json');audit=load('data/metadata/E283_audit_registration.json');amend=load('data/metadata/E283_evaluation_resume_registration.json')
assert sha('tools/run_E283_evaluation_resume_v2.py')==amend['resume_code_sha256']
for p,h in amend['frozen_inputs'].items():assert sha(p)==h
original_source=Path('tools/run_E283_historical_wildcard_fit.py').read_text(encoding='utf-8')
resume_source=Path('tools/run_E283_evaluation_resume_v2.py').read_text(encoding='utf-8')
assert original_source[original_source.index('# Only fold/raw/index metadata'):]==resume_source[resume_source.index('# Only fold/raw/index metadata'):]
for p,h in audit['code'].items():assert sha(p)==h
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists() and not (O/'incomplete.json').exists()
fixture_checks=fixtures();lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');training=readgz('results/E280/v1/candidate_rows.jsonl.gz');fits=readgz('results/E283/v1/fitted_models.jsonl.gz');assert fits==readgz('results/E283/v1/fitted_models_progress.jsonl.gz') and len(fits)==5
priors={};training_groups={};likelihood_checks=0;gradient_checks=0;group_evaluations=0;rawbindings=0
for lex,fit in zip(lexicons,fits):
    fold=lex['fold'];units=lex['marker_units'];bound=8;K=len(units)*bound
    prior={r['word']:float(F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']};priors[fold]=prior
    rows=[r for r in training if r['fold']==fold];grows=[(r,grouped(r['surface'],prior,r['candidates'])) for r in rows];training_groups[fold]=grows
    rawbindings+=sum(len(r['candidates']) for r in rows)
    assert fit['fold']==fold and fit['selected_occurrences']==100 and fit['unique_observations']==len(rows)
    assert fit['markers']==[['WILDCARD',length,unit] for unit in units for length in range(1,9)]
    trace=fit['fit']['trace'];assert [r['iteration'] for r in trace]==list(range(61));assert trace[0]['theta']==[0.]*K
    def expectation(theta,moments=False):
        prepared=prepare(units,8,theta);ll=0.;MM=defaultdict(float);CC=[0.]*K;record=[]
        for row,groups in grows:
            z,m,c,refs=observation(row['surface'],groups,prepared,moments);assert z>0;ll+=row['count']*log(z)
            for r,n in m.items():MM[r]+=row['count']*n
            for k,n in enumerate(c):CC[k]+=row['count']*n
            record.append((z,m,c,refs))
        return ll,ll-sum(t*t for t in theta)/2,dict(MM),CC,record
    for row in trace:
        ll,obj,mm,cc,records=expectation(row['theta']);assert abs(ll-row['log_likelihood'])<1e-7 and abs(obj-row['penalized_objective'])<1e-7;likelihood_checks+=1;group_evaluations+=sum(len(g) for r,g in grows)
        if time.perf_counter()-T>1800:raise RuntimeError('registered thirty-minute independent audit cap')
    assert all(b['penalized_objective']>=a['penalized_objective']-1e-7 for a,b in zip(trace,trace[1:]))
    for it in [1,30,60]:
        ll,obj,mm,cc,records=expectation(trace[it-1]['theta'],True);theta=trace[it]['theta'];weights=[exp(t) for t in theta];gradient=[t-c for t,c in zip(theta,cc)]
        for r,n in mm.items():
            active=[k for k in range(K) if k%8+1<=r];den=1+sum(weights[k] for k in active)
            for k in active:gradient[k]+=n*weights[k]/den
        assert max(abs(g) for g in gradient)<=1.01e-5,(fold,it,max(abs(g) for g in gradient));gradient_checks+=1
    assert all(abs(a-exp(t))<1e-10 for a,t in zip(fit['evaluation_weights_binary64'],fit['fit']['theta']))
    ll,obj,mm,cc,records=expectation(fit['fit']['theta'],True);final=fit['fit']['final_statistics']
    assert abs(final['log_likelihood']-ll)<1e-7 and abs(final['penalized_objective']-obj)<1e-7
    actual={ast.literal_eval(k):n for k,n in final['mask_counts'].items() if n!=0};expected={tuple(k for k in range(K) if k%8+1<=r):n for r,n in mm.items() if n!=0}
    assert set(actual)==set(expected) and all(abs(actual[k]-n)<1e-7 for k,n in expected.items()) and all(abs(a-b)<1e-7 for a,b in zip(final['chosen'],cc))
    assert len(final['records'])==len(rows)
    for stats,(row,groups),(z,m,c,refs) in zip(final['records'],grows,records):
        assert abs(stats['evidence']-z)<1e-10 and abs(sum(stats['posterior'].values())-1)<1e-10
        assert sorted(stats['posterior'])==row['candidates']
        for group,q in refs:
            for w in group['members']:assert abs(stats['conditional_probabilities'][w]-q)<1e-10 and abs(stats['posterior'][w]-prior[w]*q/z)<1e-10
    dump(O/'audit_progress.json',dict(phase='FIT',fold=fold,likelihood_checks=likelihood_checks,gradient_checks=gradient_checks,seconds=time.perf_counter()-T));print(dict(verified_fit_fold=fold,seconds=time.perf_counter()-T),flush=True)
oldqueries=readgz('results/E272/v1/observation_vectors.jsonl.gz');queries=load(O/'evaluation_queries.json');assert queries==[dict(observation_index=q['observation_index'],fold=q['fold'],surface=q['surface']) for q in oldqueries]
assert sha(O/'evaluation_queries.json')==sha('results/E283/v1/evaluation_queries.json')
assert load(O/'fit_completed_before_target_queries.json')['folds']==5 and load(O/'fit_completed_before_target_queries.json')['no_target_observations_read_before_fit']
vectors=readgz(O/'observation_vectors.jsonl.gz');assert len(vectors)==427 and len({r['observation_index'] for r in vectors})==427
lookup={r['observation_index']:r for r in vectors};expected_analyses={};membership_checks=0;targetbindings=0;target_moment_checks=0
for q in queries:
    vector=lookup[q['observation_index']];fold=q['fold'];prior=priors[fold];lex=lexicons[fold];K=len(lex['marker_units'])*8
    for field in ['observation_index','fold','surface']:assert q[field]==vector[field]
    assert vector['status']=='COMPLETE'
    accept=recognizer(q['surface'],lex['marker_units'],8);words=sorted(w for w in prior if accept(w));membership_checks+=len(prior);targetbindings+=len(words)
    groups=grouped(q['surface'],prior,words)
    for label,theta in [('UNIFORM',[0.]*K),('LATENT',fits[fold]['fit']['theta'])]:
        z,m,c,refs=observation(q['surface'],groups,prepare(lex['marker_units'],8,theta),True);a=vector['analyses'][label];stats=a['statistics']
        post={w:prior[w]*mass/z for group,mass in refs for w in group['members']} if z else {}
        assert sorted(stats['posterior'])==sorted(stats['conditional_probabilities'])==words and abs(stats['evidence']-z)<1e-10 and abs(stats['root_backward_evidence']-z)<1e-10
        for group,mass in refs:
            for w in group['members']:assert abs(stats['conditional_probabilities'][w]-mass)<1e-10 and abs(stats['posterior'][w]-post[w])<1e-10;target_moment_checks+=1
        expected={tuple(k for k in range(K) if k%8+1<=r):n for r,n in m.items() if n!=0};actual={ast.literal_eval(k):n for k,n in stats['mask_counts'].items() if n!=0}
        assert set(actual)==set(expected) and all(abs(actual[k]-n)<1e-8 for k,n in expected.items()) and all(abs(x-y)<1e-8 for x,y in zip(stats['chosen'],c))
        maximum=max(post.values(),default=0.);ties=sorted(w for w,p in post.items() if maximum-p<=1e-12);mode=ties[0] if ties else None
        assert a['mode']==mode and a['tied_mode_words']==ties and a['supported']==bool(z)
        assert a['max_word_posterior'] is None if not z else abs(a['max_word_posterior']-maximum)<1e-10
        expected_analyses[q['observation_index'],label]=(z,post,mode,ties,maximum if z else None)
    if len(expected_analyses)%50==0:dump(O/'audit_progress.json',dict(phase='TARGETS',observations=len(expected_analyses)//2,word_checks=target_moment_checks,seconds=time.perf_counter()-T))
    if time.perf_counter()-T>1800:raise RuntimeError('registered thirty-minute independent audit cap')
oldcases=readgz('results/E272/v1/case_records.jsonl.gz');cases=readgz(O/'case_records.jsonl.gz');assert len(cases)==len(oldcases)==500
for old,new in zip(oldcases,cases):
    for field in ['target_index','source_index','fold','observation_index','original_reference','changed','status']:assert old[field]==new[field]
    raw=F(*old['analyses']['OPPORTUNITY_POSITION/LEX90_M2_10']['comparison']['RAW_probability']);assert new['RAW_probability']==[raw.numerator,raw.denominator] and new['RAW_probability_positive']==bool(raw) and new['RAW_probability_float']==float(raw)
    for label in ['UNIFORM','LATENT']:
        z,post,mode,ties,maximum=expected_analyses[new['observation_index'],label];a=new['analyses'][label];truth=new['original_reference']['dipl']
        assert a['truth']['exact_mode']==(truth==mode) and a['truth']['positive_candidate']==(truth in post) and abs(a['truth']['posterior']-post.get(truth,0.))<1e-10
        assert abs(a['evidence']-z)<1e-10 and a['mode']==mode and a['tied_mode_words']==ties and a['supported']==bool(z)
        assert a['max_word_posterior'] is None if not z else abs(a['max_word_posterior']-maximum)<1e-10
# Reconstruct summary independently, including unconditional infinite loss.
def bits(rows,label,which,finite=False):
    if finite:rows=[r for r in rows if r['analyses'][label]['evidence']>0 and r['RAW_probability_positive']]
    if not rows:return dict(records=0,pages=0,bits_per_word=None,equal_page_bits_per_word=None)
    page=defaultdict(list)
    for r in rows:
        p=r['analyses'][label]['evidence'] if which=='CANONICAL' else r['RAW_probability_float'];page[r['original_reference']['page_event_path']].append(-log2(p) if p>0 else inf)
    avg=sum(sum(v) for v in page.values())/len(rows);balanced=sum(sum(v)/len(v) for v in page.values())/len(page)
    return dict(records=len(rows),pages=len(page),bits_per_word='INFINITE' if avg==inf else avg,equal_page_bits_per_word='INFINITE' if balanced==inf else balanced)
s=load(O/'summary.json');groups={}
for label in ['UNIFORM','LATENT']:
    groups[label]={}
    for scope in ['ALL','CHANGED','UNCHANGED']:
        selected=[r for r in cases if scope=='ALL' or r['changed']==(scope=='CHANGED')];aa=[r['analyses'][label] for r in selected]
        groups[label][scope]=dict(records=len(selected),exact=sum(a['truth']['exact_mode'] for a in aa),supported=sum(a['supported'] for a in aa),truth_outside_positive_candidates=sum(not a['truth']['positive_candidate'] for a in aa),wrong_ge99pct=sum(not a['truth']['exact_mode'] and a['max_word_posterior'] is not None and a['max_word_posterior']>=.99 for a in aa),multiple_mode_ties=sum(len(a['tied_mode_words'])>1 for a in aa),full_CANONICAL=bits(selected,label,'CANONICAL'),full_RAW=bits(selected,label,'RAW'),common_support_CANONICAL=bits(selected,label,'CANONICAL',True),common_support_RAW=bits(selected,label,'RAW',True))
assert s['groups']==groups
lat=groups['LATENT'];uni=groups['UNIFORM'];conv=lambda n:inf if n=='INFINITE' else n
pred=dict(all_fits_queries_complete_and_penalized_progress=all(f['fit']['trace'][-1]['penalized_objective']>=f['fit']['trace'][0]['penalized_objective']+.001 for f in fits),latent_exact425_all100_changed=lat['ALL']['exact']>=425 and lat['CHANGED']['exact']>=100,latent_changed_exceeds_uniform=lat['CHANGED']['exact']>uni['CHANGED']['exact'],latent_full_support_density_beats_RAW=lat['ALL']['supported']==500 and all(conv(lat['ALL']['full_CANONICAL'][k])<conv(lat['ALL']['full_RAW'][k]) for k in ['bits_per_word','equal_page_bits_per_word']))
assert s['predictions']==pred and s['joint_descriptive_pass']==all(pred.values())
f=load(O/'fixtures.json');assert f['tests']==33 and f['pass_'] and f['errors']==f['failures']==0
old=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],signature_fixtures=fixture_checks,fixtures=33,training_candidate_bindings=rawbindings,independent_training_likelihood_checks=likelihood_checks,independent_Mstep_gradient_checks=gradient_checks,group_likelihood_evaluations=group_evaluations,full_target_dictionary_membership_checks=membership_checks,target_candidate_bindings=targetbindings,target_word_probability_posterior_moment_checks=target_moment_checks,complete_target_observations=427,target_truth_checks=1000,summary_scope_groups=6,predictions=pred,joint_descriptive_pass=all(pred.values()),prior_unique_hash_checks=len(old),no_producer_graph_kernel_in_reference=True,seconds=time.perf_counter()-T));print(dict(status='verified',targets=500,predictions=pred))
