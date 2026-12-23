"""Prospective independent verifier, requires frozen registration and complete records."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
from math import exp,log
import sys,time,ast,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha,prior_checks
from tools.E295_control_spec import (
    SOURCES,ALPHA,CHANNELS,COMPARISONS,EXPECTED_COMPARISONS,
    EXPECTED_ORIGINAL_TERMS,EXPECTED_BOUNDARY_WORDS,SCORE_OBSERVATIONS,
    SCORE_STEP,SCORE_TOLERANCE,AUDIT_CAP)
from tools.E295_forward_reference import evidence,source_tables,source_probability

T=time.perf_counter();O=Path('results/E303/v1')
reg=load('data/metadata/E303_preregistration.json');audit=load('data/metadata/E303_audit_registration.json')
assert not (O/'validation.json').exists()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():
    assert sha(p)==h
assert platform.python_version()==reg['python']
assert load(O/'execution_binding.json')['registration_sha256']==sha('data/metadata/E303_preregistration.json')
f=load(O/'fixtures.json');assert f==dict(tests=26,errors=0,failures=0,pass_=True)
frozen=load(O/'records_frozen_before_derivative_checks.json')
for p,h in frozen['paths'].items():assert sha(p)==h
assert frozen['observations']==EXPECTED_COMPARISONS and frozen['no_corpus_or_word_answers']
boundaries=readgz(O/'source_boundary_records.jsonl.gz');assert len(boundaries)==EXPECTED_BOUNDARY_WORDS
expected_boundary=[(si,''.join(chars)) for si in range(2) for n in range(7) for chars in product('ab',repeat=n)]
assert [(r['source_index'],r['word']) for r in boundaries]==expected_boundary
tables=[source_tables(counts,ALPHA)[1] for counts in SOURCES]
partial=defaultdict(F)
for r in boundaries:
    p=source_probability(r['word'],tables[r['source_index']])
    assert F(*r['forward_probability'])==F(*r['reverse_boundary_probability'])==p
    partial[r['source_index']]+=p
for si,table in enumerate(tables):
    contexts={(None,None),(None,'a'),(None,'b'),*product('ab',repeat=2)}
    assert all(sum((table[ctx,c] for c in ('a','b',None)),F())==1 for ctx in contexts)
    delta=min(table[ctx,None] for ctx in contexts)
    assert delta>0 and 0<=1-partial[si]<=(1-delta)**7
transitions=readgz(O/'source_transition_records.jsonl.gz');assert len(transitions)==42
for row in transitions:assert F(*row['probability'])==tables[row['source_index']][tuple(row['context']),row['token']]
records=readgz(O/'observation_records.jsonl.gz');assert len(records)==EXPECTED_COMPARISONS
word_checks=0;path_checks=0;moment_entries=0;refs={}
for index,(r,(si,ci,raw)) in enumerate(zip(records,COMPARISONS)):
    assert (r['index'],r['source_index'],r['channel_index'],r['observation'])==(index,si,ci,raw)
    expected=evidence(raw,SOURCES[si],ALPHA,CHANNELS[ci]);a=r['analysis'];refs[si,ci,raw]=expected
    word_checks+=expected['word_checks'];path_checks+=expected['complete_paths']
    assert F(*a['evidence'])==F(*r['evidence_only'])==expected['evidence']
    assert a['complete'] and a['supported']==expected['supported'] and a['no_word_mode'] and 'mode' not in a
    assert a['supplied_source_and_literal_identities'] and a['observation_derived_maximum_length']==CHANNELS[ci]['bound']*len(raw)
    actual_contexts={ast.literal_eval(key):F(*p) for key,p in a['context_counts'].items()}
    assert actual_contexts==expected['context_counts']
    for key in ['chosen_rules','chosen_background']:
        assert tuple(F(*p) for p in a[key])==expected[key]
        moment_entries+=len(a[key])
    assert F(*a['chosen_literals'])==expected['chosen_literals']
    assert {int(n):F(*p) for n,p in a['length_posterior'].items()}==expected['length_posterior']
    moment_entries+=len(actual_contexts)+1+len(a['length_posterior'])
    assert expected['chosen_literals']+sum(expected['chosen_rules'])+sum(expected['chosen_background'])==sum(expected['context_counts'].values())
    case=CHANNELS[ci]
    consumed=expected['chosen_literals']+sum(len(spelling)*n for (spelling,unit),n in zip(case['rules'],expected['chosen_rules']))
    consumed+=sum((i%case['bound']+1)*n for i,n in enumerate(expected['chosen_background']))
    assert consumed==sum(n*p for n,p in expected['length_posterior'].items())
    assert a['action_states']<=100000 and a['growth_states']<=1000000
    if (index+1)%25==0:
        dump(O/'audit_progress.json',dict(phase='EVIDENCE',complete_comparisons=index+1,original_terms=word_checks,labelled_paths=path_checks,seconds=time.perf_counter()-T))
        print(dict(verified=index+1,seconds=time.perf_counter()-T),flush=True)
    if time.perf_counter()-T>AUDIT_CAP:raise RuntimeError('registered fifteen-minute audit cap')
assert word_checks==EXPECTED_ORIGINAL_TERMS
scores=readgz(O/'score_records.jsonl.gz')
expected_score_keys=[(si,ci,raw,ri) for si in range(2) for ci,c in enumerate(CHANNELS[:4]) for raw in SCORE_OBSERVATIONS for ri in range(len(c['rules']))]
assert [(r['source_index'],r['channel_index'],r['observation'],r['rule_index']) for r in scores]==expected_score_keys
score_checks=0;maxerror=0.
for r,(si,ci,raw,ri) in zip(scores,expected_score_keys):
    base=refs[si,ci,raw];assert r['supported']==base['supported']
    if not r['supported']:continue
    c=CHANNELS[ci];weight=c['weights'][ri];analytic=base['chosen_rules'][ri]
    for (available,mask),n in base['context_counts'].items():
        if ri in mask:
            denominator=1+len(c['units'])*available*c['background']+sum((c['weights'][k] for k in mask),F())
            analytic-=n*weight/denominator
    assert F(*r['analytic_score'])==analytic
    zs=[]
    for slot,sign in enumerate([-1,1]):
        weights=list(c['weights']);weights[ri]=weight*F(str(exp(sign*SCORE_STEP)))
        assert F(*r['perturbed_weights'][slot])==weights[ri]
        case=dict(c,weights=tuple(weights));z=evidence(raw,SOURCES[si],ALPHA,case)['evidence'];zs.append(z)
        assert F(*r['perturbed_evidence'][slot])==z
    numeric=(log(float(zs[1]))-log(float(zs[0])))/(2*SCORE_STEP)
    error=abs(numeric-float(analytic));assert numeric==r['numeric_score'] and error==r['error'] and error<SCORE_TOLERANCE
    maxerror=max(maxerror,error);score_checks+=1
    if time.perf_counter()-T>AUDIT_CAP:raise RuntimeError('registered fifteen-minute score audit cap')
old_records=readgz('results/E297/v1/observation_records.jsonl.gz');savings=readgz(O/'old_new_growth_records.jsonl.gz')
assert len(savings)==len(old_records)==len(records)==692
for i,(new,old,r) in enumerate(zip(records,old_records,savings)):
    keys=('evidence','supported','length_posterior','action_states','growth_states','chosen_rules','chosen_background','chosen_literals','context_counts','complete','observation_derived_maximum_length','no_word_mode','supplied_source_and_literal_identities')
    assert all(new['analysis'][k]==old['analysis'][k] for k in keys)
    assert r==dict(index=i,old_growth_states=old['analysis']['growth_states'],new_growth_states=new['analysis']['growth_states'])
    assert r['new_growth_states']==r['old_growth_states']
assert all(r['new_growth_states']==r['old_growth_states'] for r in savings)
s=load(O/'summary.json')
assert s['comparisons']==EXPECTED_COMPARISONS and s['source_boundary_words']==EXPECTED_BOUNDARY_WORDS
assert s['supported_comparisons']==sum(r['analysis']['supported'] for r in records)
assert s['score_checks']==score_checks and s['unsupported_scores']==len(scores)-score_checks and s['maximum_score_error']==maxerror
assert s['maximum_action_states']==max(r['analysis']['action_states'] for r in records)
assert s['maximum_growth_states']==max(r['analysis']['growth_states'] for r in records)
pred=dict(all692_exact_evidence_and_moment_comparisons_complete=True,source_boundaries_tail_and_action_conservation=True,
          evidence_only_equality_and_supported_scores_within_1e_minus6=True,
          operational_within_300seconds_1GiB_and_state_caps=s['seconds']<=300 and s['memory']['peak_working_set_bytes']<2**30 and all(r['new_growth_states']==r['old_growth_states'] for r in savings))
assert s['predictions']==pred and s['joint_qualification_pass']==all(pred.values())
assert s['strict_growth_savings']==sum(r['new_growth_states']<r['old_growth_states'] for r in savings)
assert s['old_total_growth_states']==sum(r['old_growth_states'] for r in savings) and s['new_total_growth_states']==sum(r['new_growth_states'] for r in savings)
prior=prior_checks()
dump(O/'validation.json',dict(status='pass',code=audit['code'],complete_observations=len(records),original_probability_path_terms=word_checks,labelled_writing_paths=path_checks,exact_moment_entries=moment_entries,source_boundary_words=len(boundaries),source_models=2,supported_score_checks=score_checks,unsupported_score_cases=len(scores)-score_checks,maximum_score_error=maxerror,predictions=pred,joint_qualification_pass=all(pred.values()),scientific_fixtures=26,old_new_scientific_records_equal=692,strict_growth_savings=s['strict_growth_savings'],old_total_growth_states=s['old_total_growth_states'],new_total_growth_states=s['new_total_growth_states'],no_reverse_producer_automaton_probability_source_potential_imports=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-T))
print(dict(status='PASS',predictions=pred),flush=True)
