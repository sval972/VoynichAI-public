from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from math import exp,log,log2,inf
import sys,time,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E280_independent_support import recognizer
from tools.E286_independent_reference import grouped,prepare,observation,fixtures
T=time.perf_counter();O=Path('results/E286/v1');reg=load('data/metadata/E286_preregistration.json');audit=load('data/metadata/E286_audit_registration.json')
for p,h in audit['code'].items():assert sha(p)==h
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists() and not (O/'incomplete.json').exists()
fixture_checks=fixtures();lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');training=readgz('results/E280/v1/candidate_rows.jsonl.gz');proposals=readgz('results/E284/v1/proposals.jsonl.gz');fits=readgz(O/'fitted_models.jsonl.gz')
assert fits==readgz(O/'fitted_models_progress.jsonl.gz') and len(fits)==5
def rules(fold):return tuple((r['spelling'],r['unit']) for r in proposals if r['fold']==fold and r['status']=='PROPOSED')
priors={};fit_likelihood_checks=0;gradient_checks=0;training_words=0;group_evaluations=0
for lex,fit in zip(lexicons,fits):
    fold=lex['fold'];units=lex['marker_units'];rulelist=rules(fold);R=len(rulelist)
    prior={r['word']:float(F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']};priors[fold]=prior
    assert fit['fold']==fold and fit['rules']==[list(r) for r in rulelist] and fit['units']==units and fit['bound']==8 and fit['background']==[1,1000]
    rows=[r for r in training if r['fold']==fold];groups=[(row,grouped(row['surface'],prior,row['candidates'],rulelist)) for row in rows];training_words+=sum(len(r['candidates']) for r in rows)
    assert fit['selected_occurrences']==100 and fit['unique_observations']==len(rows)
    trace=fit['fit']['trace'];assert [r['iteration'] for r in trace]==list(range(61)) and trace[0]['theta']==[0.]*R
    def expectation(theta,moments=False):
        prepared=prepare(units,8,rulelist,F(1,1000),theta);ll=0.;contexts=defaultdict(float);chosen=[0.]*R;records=[]
        for row,g in groups:
            z,c,r,b,refs=observation(row['surface'],g,prepared,moments);assert z>0;ll+=row['count']*log(z)
            for ctx,n in c.items():contexts[ctx]+=row['count']*n
            for k,n in enumerate(r):chosen[k]+=row['count']*n
            records.append((z,c,r,b,refs))
        return ll,ll-sum(t*t for t in theta)/2,dict(contexts),chosen,records
    for row in trace:
        ll,obj,c,r,records=expectation(row['theta']);assert abs(ll-row['log_likelihood'])<1e-7 and abs(obj-row['penalized_objective'])<1e-7
        fit_likelihood_checks+=1;group_evaluations+=sum(len(g) for row,g in groups)
        if time.perf_counter()-T>1800:raise RuntimeError('registered thirty-minute historical audit cap')
    assert all(b['penalized_objective']>=a['penalized_objective']-1e-7 for a,b in zip(trace,trace[1:]))
    for it in [1,30,60]:
        ll,obj,c,r,records=expectation(trace[it-1]['theta'],True);theta=trace[it]['theta'];weights=[exp(t) for t in theta];gradient=[t-n for t,n in zip(theta,r)]
        for (remaining,mask),n in c.items():
            den=1+len(units)*remaining*.001+sum(weights[k] for k in mask)
            for k in mask:gradient[k]+=n*weights[k]/den
        assert max(abs(g) for g in gradient)<=1.01e-5,(fold,it,max(abs(g) for g in gradient));gradient_checks+=1
    assert all(abs(w-exp(t))<1e-10 for w,t in zip(fit['evaluation_weights_binary64'],fit['fit']['theta']))
    ll,obj,c,r,records=expectation(fit['fit']['theta'],True);final=fit['fit']['final_statistics'];assert abs(final['log_likelihood']-ll)<1e-7 and abs(final['penalized_objective']-obj)<1e-7
    actual={ast.literal_eval(k):n for k,n in final['context_counts'].items() if n!=0};assert set(actual)==set(c) and all(abs(actual[k]-n)<1e-7 for k,n in c.items()) and all(abs(a-b)<1e-7 for a,b in zip(final['chosen_rules'],r))
    assert len(final['records'])==len(rows)
    for stats,(row,g),(z,cc,rr,bb,refs) in zip(final['records'],groups,records):
        assert abs(stats['evidence']-z)<1e-10 and sorted(stats['posterior'])==sorted(stats['conditional_probabilities'])==row['candidates']
        for group,q in refs:
            for word in group['members']:assert abs(stats['conditional_probabilities'][word]-q)<1e-10 and abs(stats['posterior'][word]-prior[word]*q/z)<1e-10
        actual={ast.literal_eval(k):n for k,n in stats['context_counts'].items() if n!=0};assert set(actual)==set(cc) and all(abs(actual[k]-n)<1e-7 for k,n in cc.items())
        assert all(abs(a-b)<1e-7 for a,b in zip(stats['chosen_rules'],rr)) and all(abs(a-b)<1e-7 for a,b in zip(stats['chosen_background'],bb))
    dump(O/'audit_progress.json',dict(phase='FIT',fold=fold,likelihood_checks=fit_likelihood_checks,gradient_checks=gradient_checks,seconds=time.perf_counter()-T));print(dict(verified_fit_fold=fold,seconds=time.perf_counter()-T),flush=True)
oldqueries=readgz('results/E272/v1/observation_vectors.jsonl.gz');queries=load(O/'evaluation_queries.json');assert queries==[dict(observation_index=q['observation_index'],fold=q['fold'],surface=q['surface']) for q in oldqueries]
completed=load(O/'fit_completed_before_target_queries.json');assert completed['folds']==5 and completed['no_target_observations_read_before_fit'] and completed['no_annotation_assessment_read_for_rule_selection']
vectors=readgz(O/'observation_vectors.jsonl.gz');assert len(vectors)==427 and len({r['observation_index'] for r in vectors})==427;lookup={r['observation_index']:r for r in vectors}
labels=['BACKGROUND_ONLY','TOPRULE_UNIFORM','TOPRULE_LATENT'];expected={};dictionary_checks=0;target_word_checks=0;targetbindings=0
for query in queries:
    fold=query['fold'];lex=lexicons[fold];prior=priors[fold];units=lex['marker_units'];rulelist=rules(fold);vector=lookup[query['observation_index']]
    for field in ['observation_index','fold','surface']:assert query[field]==vector[field]
    assert vector['status']=='COMPLETE' and set(vector['analyses'])==set(labels)
    accept=recognizer(query['surface'],units,8);words=sorted(w for w in prior if accept(w));dictionary_checks+=len(prior);targetbindings+=len(words)
    for label,rr,theta in [('BACKGROUND_ONLY',(),[]),('TOPRULE_UNIFORM',rulelist,[0.]*len(rulelist)),('TOPRULE_LATENT',rulelist,fits[fold]['fit']['theta'])]:
        g=grouped(query['surface'],prior,words,rr);z,c,r,b,refs=observation(query['surface'],g,prepare(units,8,rr,F(1,1000),theta),True)
        post={word:prior[word]*q/z for group,q in refs for word in group['members']} if z else {};a=vector['analyses'][label];stats=a['statistics']
        assert sorted(stats['posterior'])==sorted(stats['conditional_probabilities'])==words and abs(stats['evidence']-z)<1e-10
        for group,q in refs:
            for word in group['members']:assert abs(stats['conditional_probabilities'][word]-q)<1e-10 and abs(stats['posterior'][word]-post[word])<1e-10;target_word_checks+=1
        contexts={ast.literal_eval(k):n for k,n in stats['context_counts'].items() if n!=0};assert set(contexts)==set(c) and all(abs(contexts[k]-n)<1e-7 for k,n in c.items())
        assert all(abs(x-y)<1e-7 for x,y in zip(stats['chosen_rules'],r)) and all(abs(x-y)<1e-7 for x,y in zip(stats['chosen_background'],b))
        assert stats['groups']==len(g)
        maximum=max(post.values(),default=0.);ties=sorted(w for w,p in post.items() if maximum-p<=1e-12);mode=ties[0] if ties else None
        assert a['supported']==bool(z) and a['mode']==mode and a['tied_mode_words']==ties
        assert a['max_word_posterior'] is None if not z else abs(a['max_word_posterior']-maximum)<1e-10
        expected[query['observation_index'],label]=(z,post,mode,ties,maximum if z else None)
    if len(expected)%75==0:dump(O/'audit_progress.json',dict(phase='TARGETS',observations=len(expected)//3,target_word_checks=target_word_checks,seconds=time.perf_counter()-T))
    if time.perf_counter()-T>1800:raise RuntimeError('registered thirty-minute historical audit cap')
oldcases=readgz('results/E272/v1/case_records.jsonl.gz');cases=readgz(O/'case_records.jsonl.gz');assert len(cases)==len(oldcases)==500
for old,new in zip(oldcases,cases):
    for field in ['target_index','source_index','fold','observation_index','original_reference','changed','status']:assert old[field]==new[field]
    raw=F(*old['analyses']['OPPORTUNITY_POSITION/LEX90_M2_10']['comparison']['RAW_probability']);assert new['RAW_probability']==[raw.numerator,raw.denominator] and new['RAW_probability_positive']==bool(raw) and new['RAW_probability_float']==float(raw)
    for label in labels:
        z,post,mode,ties,maximum=expected[new['observation_index'],label];a=new['analyses'][label];truth=new['original_reference']['dipl']
        assert a['truth']['exact_mode']==(truth==mode) and a['truth']['positive_candidate']==(truth in post) and abs(a['truth']['posterior']-post.get(truth,0.))<1e-10
        assert abs(a['evidence']-z)<1e-10 and a['mode']==mode and a['tied_mode_words']==ties and a['supported']==bool(z)
        assert a['max_word_posterior'] is None if not z else abs(a['max_word_posterior']-maximum)<1e-10
def bits(rows,label,which,finite=False):
    if finite:rows=[r for r in rows if r['analyses'][label]['evidence']>0 and r['RAW_probability_positive']]
    if not rows:return dict(records=0,pages=0,bits_per_word=None,equal_page_bits_per_word=None)
    pages=defaultdict(list)
    for row in rows:
        probability=row['analyses'][label]['evidence'] if which=='CANONICAL' else row['RAW_probability_float'];pages[row['original_reference']['page_event_path']].append(-log2(probability) if probability else inf)
    token=sum(sum(v) for v in pages.values())/len(rows);page=sum(sum(v)/len(v) for v in pages.values())/len(pages)
    return dict(records=len(rows),pages=len(pages),bits_per_word='INFINITE' if token==inf else token,equal_page_bits_per_word='INFINITE' if page==inf else page)
s=load(O/'summary.json');groups={}
for label in labels:
    groups[label]={}
    for scope in ['ALL','CHANGED','UNCHANGED']:
        selected=[r for r in cases if scope=='ALL' or r['changed']==(scope=='CHANGED')];aa=[r['analyses'][label] for r in selected]
        groups[label][scope]=dict(records=len(selected),exact=sum(a['truth']['exact_mode'] for a in aa),supported=sum(a['supported'] for a in aa),truth_outside_positive_candidates=sum(not a['truth']['positive_candidate'] for a in aa),wrong_ge99pct=sum(not a['truth']['exact_mode'] and a['max_word_posterior'] is not None and a['max_word_posterior']>=.99 for a in aa),multiple_mode_ties=sum(len(a['tied_mode_words'])>1 for a in aa),full_CANONICAL=bits(selected,label,'CANONICAL'),full_RAW=bits(selected,label,'RAW'),common_support_CANONICAL=bits(selected,label,'CANONICAL',True),common_support_RAW=bits(selected,label,'RAW',True))
assert s['groups']==groups
lat=groups['TOPRULE_LATENT'];bg=groups['BACKGROUND_ONLY'];uniform=groups['TOPRULE_UNIFORM']
pred=dict(all_fits_queries_complete_and_penalized_progress=all(f['fit']['trace'][-1]['penalized_objective']>=f['fit']['trace'][0]['penalized_objective']+.001 for f in fits),latent_exact378_all125_changed=lat['ALL']['exact']>=378 and lat['CHANGED']['exact']>=125,latent_changed_gain_ge10_over_background=lat['CHANGED']['exact']>=bg['CHANGED']['exact']+10,latent_common_support_density_beats_background_and_uniform=all(lat['ALL']['common_support_CANONICAL']['records']==g['ALL']['common_support_CANONICAL']['records'] and lat['ALL']['common_support_CANONICAL']['records']>0 and all(lat['ALL']['common_support_CANONICAL'][k]<g['ALL']['common_support_CANONICAL'][k] for k in ['bits_per_word','equal_page_bits_per_word']) for g in [bg,uniform]),latent_wrong_ge99pct_le5=lat['ALL']['wrong_ge99pct']<=5)
assert s['predictions']==pred and s['joint_descriptive_pass']==all(pred.values()) and s['proposal_rules']==sum(len(rules(fold)) for fold in range(5))==52
f=load(O/'fixtures.json');assert f['tests']==39 and f['pass_'] and f['errors']==f['failures']==0
old=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],independent_suffix_fixture_checks=fixture_checks,fixtures=39,training_candidate_bindings=training_words,training_likelihood_checks=fit_likelihood_checks,fixed_base_Mstep_gradient_checks=gradient_checks,group_likelihood_evaluations=group_evaluations,full_target_dictionary_membership_checks=dictionary_checks,target_candidate_bindings=targetbindings,target_word_probability_posterior_moment_checks=target_word_checks,complete_target_observations=427,target_truth_checks=1500,summary_scope_groups=9,predictions=pred,joint_descriptive_pass=all(pred.values()),prior_unique_hash_checks=len(old),no_producer_statistics_optimizer_kernel_in_reference=True,seconds=time.perf_counter()-T));print(dict(status='verified',predictions=pred))
