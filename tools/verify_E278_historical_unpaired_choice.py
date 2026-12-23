"""Independent source, suffix-probability and latent-expectation reconstruction."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import exp,log,log2
import ast,sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E269_control_spec import encode
from tools.E278_independent_reference import exact_q,float_stats,preimages,source_model
T=time.perf_counter();O=Path('results/E278/v1');reg=load('data/metadata/E278_preregistration.json');audit=load('data/metadata/E278_audit_registration.json')
assert sha(__file__)==audit['verifier_sha256'] and sha('tools/E278_independent_reference.py')==audit['reference_sha256']
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
fixture=load('logs/E278_scientific_fixtures.json');assert fixture['returncode']==0 and 'Ran 27 tests' in fixture['stderr']
assert not (O/'incomplete.json').exists() and not (O/'validation.json').exists()
source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');oldmodels=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];selections=load(O/'fit_selection.json');fits=readgz(O/'fitted_models.jsonl.gz');inputs=readgz(O/'fit_observations.jsonl.gz');oldobs=readgz('results/E272/v1/observation_vectors.jsonl.gz');newobs=readgz(O/'observation_vectors.jsonl.gz');oldcases=readgz('results/E272/v1/case_records.jsonl.gz');cases=readgz(O/'case_records.jsonl.gz');summary=load(O/'summary.json')
assert len(selections)==len(fits)==5 and len(oldobs)==len(newobs)==427 and len(oldcases)==len(cases)==500
models={};fitrows={};prior_checks_count=0;LLchecks=0;gradient_checks=0;selected_occurrences=0
for old,sel,fit in zip(oldmodels,selections,fits):
    fold=old['fold'];assert sel['fold']==fit['fold']==fold and [list(x) for x in fit['markers']]==old['model']['markers']==sel['known_marker_topology']
    ranked=sorted(old['fitting_source_indices'],key=lambda i:(sha256(b'E278-unpaired-fit-v1\0'+source[i]['record_id'].encode()).digest(),i))[:100]
    assert sel['source_indices']==ranked and sel['record_ids']==[source[i]['record_id'] for i in ranked] and not set(ranked)&set(old['target_source_indices']);selected_occurrences+=len(ranked)
    counts=Counter(source[i]['facs'] for i in ranked);wc=Counter(source[i]['dipl'] for i in old['fitting_source_indices']);alphabet,P=source_model(wc);markers=fit['markers'];rows=[r for r in inputs if r['fold']==fold]
    assert Counter({r['surface']:r['count'] for r in rows})==counts and len(rows)==len(counts) and sum(r['count'] for r in rows)==100
    for row in rows:
        assert set(row)=={'fold','surface','count','prefix_states','candidates'}
        candidates=row['candidates'];words=preimages(row['surface'],markers,alphabet)
        assert [c['canonical'] for c in candidates]==words and len(words)==len(set(words))
        for c in candidates:assert F(*c['source_prior'])==P(c['canonical']);prior_checks_count+=1
    trace=fit['fit']['trace'];assert [r['iteration'] for r in trace]==list(range(61));assert fit['selected_occurrences']==100 and fit['unique_observations']==len(rows)
    finalweights=[F(*v) for v in fit['declared_evaluation_weights']];assert finalweights==[F.from_float(exp(t)) for t in fit['fit']['theta']]
    models[fold]=(markers,{'LATENT':finalweights,'UNIFORM':[F(1)]*len(markers)});fitrows[fold]=rows
    cached={}
    def expectation(theta,moments=False):
        key=(tuple(theta),moments)
        if key in cached:return cached[key]
        ll=0.;mm=defaultdict(float);chosen=defaultdict(float)
        for row in rows:
            refs=[(float(F(*c['source_prior'])),float_stats(row['surface'],c['canonical'],markers,theta,moments)) for c in row['candidates']]
            z=sum(p*s[0] for p,s in refs);assert z>0;ll+=row['count']*log(z)
            if moments:
                for p,(q,m,c) in refs:
                    post=p*q/z
                    for mask,n in m.items():mm[mask]+=row['count']*post*n
                    for k,n in c.items():chosen[k]+=row['count']*post*n
        cached[key]=(ll,ll-sum(t*t for t in theta)/2,dict(mm),dict(chosen));return cached[key]
    for row in trace:
        ll,obj,_,_=expectation(row['theta']);assert abs(ll-row['log_likelihood'])<1e-7 and abs(obj-row['penalized_objective'])<1e-7;LLchecks+=1
    assert all(b['penalized_objective']>=a['penalized_objective']-1e-7 for a,b in zip(trace,trace[1:]))
    for it in [1,30,60]:
        oldtheta=trace[it-1]['theta'];theta=trace[it]['theta'];ll,obj,mm,cc=expectation(oldtheta,True);weights=[exp(t) for t in theta];gradient=[t-cc.get(k,0.) for k,t in enumerate(theta)]
        for mask,n in mm.items():
            den=1+sum(weights[k] for k in mask)
            for k in mask:gradient[k]+=n*weights[k]/den
        assert max([0.]+[abs(g) for g in gradient])<=1.01e-5,(fold,it,max(abs(g) for g in gradient));gradient_checks+=1
    print(dict(verified_fit_fold=fold,training_groups=len(rows),seconds=time.perf_counter()-T),flush=True)

qchecks=0;postchecks=0;independent={};fullrecords={label:{} for label in ['UNIFORM','LATENT']}
for old,new in zip(oldobs,newobs):
    for field in ['observation_index','fold','surface']:assert old[field]==new[field]
    markers,weightsets=models[old['fold']];assert set(new['analyses'])==set(weightsets)
    expected_words=[r['canonical'] for r in old['candidates']]
    for label,weights in weightsets.items():
        masses={};expected_q={}
        for candidate in old['candidates']:
            word=candidate['canonical'];q=exact_q(old['surface'],word,markers,weights);assert q>0;prior=F(*candidate['source_priors']['LEX90_M2_10']);masses[word]=q*prior;expected_q[word]=(q,prior);qchecks+=1
        z=sum(masses.values(),F());mode=min(masses,key=lambda w:(-masses[w],w)) if masses else None;record=new['analyses'][label];assert F(*record['evidence'])==z and record['supported']==bool(z) and record['mode']==mode
        assert [r['canonical'] for r in record['candidates']]==expected_words
        for row in record['candidates']:
            w=row['canonical'];q,p=expected_q[w]
            assert F(*row['channel_probability'])==q and F(*row['source_prior'])==p and F(*row['joint_mass'])==masses[w] and F(*row['posterior'])==masses[w]/z;postchecks+=1
        if z:assert F(*record['max_word_posterior'])==masses[mode]/z
        else:assert record['max_word_posterior'] is None
        independent[old['observation_index'],label]=(z,mode,masses)
    if len(independent)%50==0:print(dict(verified_observation=len(independent)//2,exact_qchecks=qchecks,seconds=time.perf_counter()-T),flush=True)

truth_checks=0;density_checks=0
for old,new in zip(oldcases,cases):
    for field in ['target_index','source_index','fold','observation_index','original_reference','changed','status']:assert new[field]==old[field]
    reference=old['original_reference'];true=reference['dipl'];raw=F(*old['analyses']['OPPORTUNITY_POSITION/LEX90_M2_10']['comparison']['RAW_probability'])
    for label in ['UNIFORM','LATENT']:
        z,mode,masses=independent[new['observation_index'],label];a=new['analyses'][label];assert F(*a['evidence'])==z and a['mode']==mode and a['supported']==bool(z)
        assert (F(*a['max_word_posterior']) if a['max_word_posterior'] is not None else None)==(masses[mode]/z if z else None)
        assert a['truth']['positive_candidate']==(true in masses) and a['truth']['exact_mode']==(mode==true) and F(*a['truth']['posterior'])==(masses.get(true,F())/z if z else F());truth_checks+=1
        compare=a['comparison'];assert F(*compare['canonical_probability'])==z and F(*compare['RAW_probability'])==raw
        status='BOTH_ZERO' if not z and not raw else 'CANONICAL_ZERO' if not z else 'RAW_ZERO' if not raw else 'FINITE';assert compare['comparison_status']==status
        for key,p in [('canonical',z),('RAW',raw)]:
            loss=log2(p.denominator)-log2(p.numerator) if p else None
            assert compare[key+'_nll_bits'] is None if loss is None else abs(compare[key+'_nll_bits']-loss)<1e-10
        if z and raw:assert F(*compare['canonical_model_posterior_equal_labels'])==z/(z+raw) and abs(compare['canonical_gain_bits']-(compare['RAW_nll_bits']-compare['canonical_nll_bits']))<1e-10
        density_checks+=1;fullrecords[label][new['target_index']]=(new,a)

def recompute_group(label,scope):
    rows=[(r,a) for r,a in fullrecords[label].values() if scope=='ALL' or r['changed']==(scope=='CHANGED')];finite=[(r,a) for r,a in rows if a['comparison']['comparison_status']=='FINITE'];metrics={}
    for which in ['canonical','RAW']:
        bypage=defaultdict(list)
        for r,a in finite:bypage[r['original_reference']['page_event_path']].append(a['comparison'][which+'_nll_bits'])
        metrics[which]=dict(records=len(finite),pages=len(bypage),bits_per_surface=sum(sum(v) for v in bypage.values())/len(finite),equal_page_bits_per_surface=sum(sum(v)/len(v) for v in bypage.values())/len(bypage))
    scalar=dict(records=len(rows),exact=sum(a['truth']['exact_mode'] for r,a in rows),supported=sum(a['supported'] for r,a in rows),truth_not_positive=sum(not a['truth']['positive_candidate'] for r,a in rows),wrong_ge99pct=sum(not a['truth']['exact_mode'] and a['max_word_posterior'] is not None and F(*a['max_word_posterior'])>=F(99,100) for r,a in rows),full_canonical_loss_infinite=any(not a['supported'] for r,a in rows),full_RAW_loss_infinite=any(not F(*a['comparison']['RAW_probability']) for r,a in rows),finite_comparison_records=len(finite))
    actual=summary['groups'][label][scope]
    for k,v in scalar.items():assert actual[k]==v,(label,scope,k)
    for which in metrics:
        a=actual['finite_'+which+'_metrics']
        for k,v in metrics[which].items():assert abs(a[k]-v)<1e-9,(label,scope,which,k)
    return scalar,metrics

groups={}
for label in ['UNIFORM','LATENT']:
    for scope in ['ALL','CHANGED','UNCHANGED']:groups[label,scope]=recompute_group(label,scope)
la,lm=groups['LATENT','ALL'];ua,um=groups['UNIFORM','ALL'];lc,_=groups['LATENT','CHANGED']
pred=dict(all_registered_fits_queries_complete=selected_occurrences==500 and len(cases)==500,EM_penalized_progress_all_folds=all(f['fit']['trace'][-1]['penalized_objective']>=f['fit']['trace'][0]['penalized_objective']+.001 for f in fits),latent_exact_95pct_all_90pct_changed=la['exact']>=475 and lc['exact']>=163,latent_exact_exceeds_uniform=la['exact']>ua['exact'],latent_common_support_density_beats_uniform=la['finite_comparison_records']==ua['finite_comparison_records'] and all(lm['canonical'][k]<um['canonical'][k] for k in ['bits_per_surface','equal_page_bits_per_surface']))
assert pred==summary['predictions'] and summary['joint_descriptive_pass']==all(pred.values())
prior_hashes=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),reference_sha256=sha('tools/E278_independent_reference.py'),scientific_fixtures=27,selected_training_occurrences=500,training_groups=len(inputs),training_candidate_prior_checks=prior_checks_count,independent_likelihood_trace_checks=LLchecks,independent_selected_expected_count_gradient_checks=gradient_checks,exact_channel_probability_checks=qchecks,exact_candidate_posterior_checks=postchecks,exact_truth_assessments=truth_checks,complete_density_checks=density_checks,summary_scope_groups=6,prior_unique_hash_checks=len(prior_hashes),math_PASS_predictions_separate=True,known_topology_source_supervision_preserved=True,seconds=time.perf_counter()-T));print(dict(status='verified',qchecks=qchecks,posteriors=postchecks,EMtrace=LLchecks,gradients=gradient_checks,predictions=pred))
