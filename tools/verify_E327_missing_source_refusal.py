from pathlib import Path
from fractions import Fraction as F
from math import lcm,prod
from itertools import accumulate
from bisect import bisect_right
from random import Random
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz,prior_checks
from tools.E269_control_spec import encode
from tools.E327_control_spec import A,GLYPHS,ALPHA,BOUND,SOURCES,KEYS,PHIS,OBS,WORDS,SOURCE_OUTSIDE,OUTSIDE,IN_SEEDS,N,SIZES,THRESHOLD,CONFIDENCE_DIAGNOSTIC
from tools.E295_forward_reference import source_tables,source_probability
from tools.E319_raw_mapped_forward_reference import matched_mapped_paths
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E327/v1');reg=load('data/metadata/E327_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E327_missing_source_worlds_v1');check_guard('E327_missing_source_refusal_v1')
binding=load(R/'generator_binding.json');assert binding['registration_sha256']==sha('data/metadata/E327_preregistration.json')
assert sha(R/'blind_outputs.json')==binding['blind_sha256'] and sha(R/'answers.json')==binding['answers_sha256'] and sha(R/'outside_profiles.jsonl.gz')==binding['profiles_sha256']
assert load(R/'fixtures.json')==dict(tests=24,failures=0,errors=0,pass_=True)
inside=tuple(tuple(F(*p) for p in r['conditional']) for r in readgz('results/E324/v1/candidate_profiles.jsonl.gz'));outside=readgz(R/'outside_profiles.jsonl.gz');assert len(inside)==len(outside)==48
terms=0;outside_rows=[]
for oi,spec in enumerate(OUTSIDE):
    alphabet,tables=source_tables(spec['word_counts'],ALPHA);assert alphabet==A;priors={w:source_probability(w,tables) for w in WORDS}
    for ki,key in enumerate(KEYS):
        hi=24*oi+ki;r=outside[hi];assert readgz(R/f'outside_profile_{hi:02d}.jsonl.gz')==[r];bins=[]
        for obs in OBS:
            z=F()
            for word,p in priors.items():
                if len(word)>BOUND*len(obs):continue
                z+=p*matched_mapped_paths(word,obs,GLYPHS,BOUND,(),spec['epsilon'],(),key)['mass'];terms+=1
            bins.append(z)
        normalizer=sum(bins,F());row=tuple(p/normalizer for p in bins);assert min(row)>0 and sum(row,F())==1
        P={g:c for c,g in key.items()};P.update(zip(sorted(set(A)-set(GLYPHS)),sorted(set(GLYPHS)-set(A))))
        view=dict(source_alphabet=list(A),literal_map=key,raw_to_canonical=P,canonical_to_raw={v:k for k,v in P.items()},source_words_and_rule_input_spellings_unchanged=True,view_explicit_not_raw_corpus_replacement=True)
        expected=dict(index=hi,kind=spec['kind'],key_index=ki,word_counts=spec['word_counts'],literal_map=key,epsilon=spec['epsilon'],view=view,bins=bins,normalizer=normalizer,conditional=row,candidate_vector_matches=[i for i,p in enumerate(inside) if p==row]);assert r==encode(expected);outside_rows.append(row)
        dump(R/'audit_progress.json',dict(outside_profiles_checked=hi+1,original_terms=terms,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
for wc in SOURCES:
    for phi in PHIS:assert SOURCE_OUTSIDE!={''.join(phi[c] for c in w):v for w,v in wc.items()}
groups={}
for hi,row in enumerate(outside_rows):groups.setdefault(row,[]).append(hi)
assert readgz(R/'outside_equality_groups.jsonl.gz')==encode([dict(indices=indices,conditional=row) for row,indices in groups.items()]) and terms==265968
in_den=tuple(lcm(*(p.denominator for p in row)) for row in inside);in_weights=tuple(tuple(p.numerator*(d//p.denominator) for p in row) for row,d in zip(inside,in_den))
blind=load(R/'blind_outputs.json');answers=load(R/'answers.json');assert len(blind)==len(answers)==192
aggregate={kind:{str(n):dict(worlds=0,current_refused=0,any_refused=0,class_confident=0,confident_not_refused=0,unique_correct_class=0) for n in SIZES} for kind in ('in_family','source_outside','channel_outside')};decisions=0
for wi,(b,a) in enumerate(zip(blind,answers)):
    world=f'W{wi:03d}'
    if wi<96:kind='in_family';hi=wi//2;row=inside[hi];seed=100000*hi+IN_SEEDS[wi%2];truth=hi
    else:
        oi=(wi-96)//48;hi=(wi-96)%48//2;kind=OUTSIDE[oi]['kind'];row=outside_rows[24*oi+hi];seed=100000*hi+OUTSIDE[oi]['seeds'][wi%2];truth=None
    assert a==dict(world=world,kind=kind,profile_index=hi,seed=seed,true_candidate_class=truth) and b['world']==world
    den=lcm(*(p.denominator for p in row));bounds=list(accumulate(p.numerator*(den//p.denominator) for p in row));rng=Random(seed);samples=[OBS[bisect_right(bounds,rng.randrange(den))] for _ in range(N)];assert b['outputs']==samples
    saved=readgz(R/f'decisions_{wi:03d}.jsonl.gz');assert len(saved)==5;integer_products=[1]*48;counts=[0]*21;q=F(1);ever=False;at=0;grades=[]
    for j,y in enumerate(samples,1):
        yi=OBS.index(y)
        for ci in range(48):integer_products[ci]*=in_weights[ci][yi]
        q*=F(counts[yi])+F(1,2);q/=F(j-1)+F(21,2);counts[yi]+=1
        if j not in SIZES:continue
        LL=tuple(F(p,d**j) for p,d in zip(integer_products,in_den));z=sum(LL,F());post=tuple(p/z for p in LL);singlemax=max(post)/24;best=max(LL);winners=tuple(i for i,p in enumerate(LL) if p==best);e=q/best;current=e>=THRESHOLD;ever=ever or current;confident=max(post)>=CONFIDENCE_DIAGNOSTIC
        refusal=dict(supported=True,alternative_probability=q,best_family_likelihood=best,e_value=e,refuse=current,reason='threshold_crossed' if current else 'not_rejected',threshold=THRESHOLD,tied_best_profiles=winners)
        expected=dict(world=world,n=j,class_posterior=post,single_description_max=singlemax,tied_best_profiles=winners,refusal=refusal,any_checkpoint_refused=ever,class_confident_diagnostic=confident);assert saved[at]==encode(expected);at+=1;decisions+=1;assert singlemax<=F(1,24) and sum(post,F())==1
        success=truth is not None and winners==(truth,);cell=aggregate[kind][str(j)];cell['worlds']+=1;cell['current_refused']+=current;cell['any_refused']+=ever;cell['class_confident']+=confident;cell['confident_not_refused']+=confident and not ever;cell['unique_correct_class']+=success
        grades.append(dict(world=world,n=j,kind=kind,true_candidate_class=truth,winners=winners,unique_correct_class=success,current_refused=current,any_refused=ever,class_confident_diagnostic=confident,max_class_posterior=max(post),e_value=e))
    assert at==5;savegz(R/f'graded_{wi:03d}.jsonl.gz',encode(grades));dump(R/'audit_progress.json',dict(worlds_checked=wi+1,decisions=decisions,original_terms=terms,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
s=load(R/'producer_summary.json');assert s['answers_not_read'] and s['no_refitting'] and s['blind_sha256']==binding['blind_sha256'];in_refused=aggregate['in_family']['512']['any_refused'];out_refused=sum(aggregate[k]['512']['any_refused'] for k in ('source_outside','channel_outside'))
pred=dict(all48_outside_profiles_265968_terms_960_decisions_24_fixtures_exact=True,all_supported_bins_alias_caps_ties_and_refusal_history_valid=True,at_most9of96_in_family_refused=in_refused<=9,at_least72of96_outside_family_refused=out_refused>=72,operational_900seconds_peak1GiB=s['operational'] and binding['operational'])
summary=dict(predictions=pred,joint_refusal_control_pass=all(pred.values()),worlds=192,decisions=960,draws=98304,outside_profiles=48,original_terms=terms,distinct_outside_vectors=len(groups),outside_candidate_vector_matches=sum(bool(r['candidate_vector_matches']) for r in outside),aggregate=aggregate,in_family_refused_by512=in_refused,outside_family_refused_by512=out_refused,producer_seconds=s['seconds'],producer_memory=s['memory'],threshold=[20,1],per_stream_IID_bound_not_familywise=True,no_native_translation_or_source_calibration=True)
dump(R/'summary.json',summary);numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',**summary,independent_raw_profiles_sequential_integer_likelihoods_and_dirichlet_no_producer_import=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(dict(predictions=pred,in_refused=in_refused,out_refused=out_refused))
