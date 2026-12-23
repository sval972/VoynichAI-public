"""Prospective worker; registration must exist before any scientific execution."""
from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction as F
from itertools import product
from math import exp,log
import sys,time,unittest,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from tools.E295_control_spec import (
    SOURCES,ALPHA,CHANNELS,COMPARISONS,EXPECTED_COMPARISONS,
    EXPECTED_BOUNDARY_WORDS,SCORE_OBSERVATIONS,SCORE_STEP,SCORE_TOLERANCE,TIME_CAP)
from src.statistics.compact_source_reverse_evidence import CompactSourceReverseEvidence as ReverseOpenSpellingEvidence
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource

T = time.perf_counter(); O = Path('results/E303/v1')
reg = load('data/metadata/E303_preregistration.json')
for path,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():
    assert sha(path)==h
assert platform.python_version()==reg['python']; assert not O.exists(); O.mkdir(parents=True)
dump(O/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E303_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
suite = unittest.defaultTestLoader.discover('tests',pattern='test_compact_source_reverse_evidence.py')
f = unittest.TextTestRunner(verbosity=1).run(suite)
dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()))
assert f.wasSuccessful() and f.testsRun==26
sources = [UnicodeEOSWordSource(counts,2,ALPHA) for counts in SOURCES]
models = {(si,ci):ReverseOpenSpellingEvidence(source,c['units'],c['bound'],c['rules'],c['weights'],c['background'],100000,1000000)
          for si,source in enumerate(sources) for ci,c in enumerate(CHANNELS)}
records = []; boundaries = []; old_records=readgz('results/E297/v1/observation_records.jsonl.gz'); savings=[]
for si,source in enumerate(sources):
    d = models[si,0]; partial = F()
    for n in range(7):
        for chars in product(source.alphabet,repeat=n):
            word = ''.join(chars); state = (0,()); p = F(1)
            for char in reversed(word):
                state,factor = d._prepend(state,char); p *= factor
            p *= d._boundary(state[1]); forward = source.probability(word)
            assert p==forward; partial += p
            boundaries.append(dict(source_index=si,word=word,reverse_boundary_probability=p,forward_probability=forward))
    assert partial<=1 and F(1)-partial <= (F(1)-d.EOS_lower_bound)**7
assert len(boundaries)==EXPECTED_BOUNDARY_WORDS
savegz(O/'source_boundary_records.jsonl.gz',encode(boundaries))
savegz(O/'source_transition_records.jsonl.gz',encode([dict(source_index=si,context=ctx,token=c,probability=d.probabilities[ctx,c]) for si,s in enumerate(sources) for d in [models[si,0]] for ctx in d.probabilities.context_rows for c in (*s.alphabet,None)]))
for index,(si,ci,raw) in enumerate(COMPARISONS):
    d = models[si,ci]; a = d.analyze(raw); b = d.analyze(raw,False)
    assert all(a[k]==b[k] for k in ['evidence','supported','length_posterior','action_states','growth_states'])
    assert a['action_states']<=100000 and a['growth_states']<=1000000
    actions = sum(a['chosen_rules'])+sum(a['chosen_background'])+a['chosen_literals']
    assert actions==sum(a['context_counts'].values())
    consumed = a['chosen_literals']+sum(len(s)*n for (s,u),n in zip(d.rules,a['chosen_rules']))
    consumed += sum((i%d.bound+1)*n for i,n in enumerate(a['chosen_background']))
    assert consumed==sum(n*p for n,p in a['length_posterior'].items())
    records.append(dict(index=index,source_index=si,channel_index=ci,observation=raw,analysis=a,evidence_only=b['evidence']))
    old=old_records[index]['analysis'];encoded=encode(a)
    scientific_keys=('evidence','supported','length_posterior','action_states','growth_states','chosen_rules','chosen_background','chosen_literals','context_counts','complete','observation_derived_maximum_length','no_word_mode','supplied_source_and_literal_identities')
    assert all(encoded[key]==old[key] for key in scientific_keys)
    assert a['growth_states']==old['growth_states']
    savings.append(dict(index=index,old_growth_states=old['growth_states'],new_growth_states=a['growth_states']))
    if (index+1)%25==0:
        savegz(O/'observation_progress.jsonl.gz',encode(records))
        dump(O/'progress.json',dict(phase='EVIDENCE',completed=index+1,total=len(COMPARISONS),seconds=time.perf_counter()-T,memory=memory()))
        print(dict(completed=index+1,seconds=time.perf_counter()-T),flush=True)
    if time.perf_counter()-T>TIME_CAP:
        savegz(O/'incomplete_records.jsonl.gz',encode(records))
        raise RuntimeError('registered five-minute qualification cap; incomplete gates unscored')
assert len(records)==EXPECTED_COMPARISONS
savegz(O/'observation_records.jsonl.gz',encode(records))
dump(O/'records_frozen_before_derivative_checks.json',dict(paths={p:sha(p) for p in [str(O/'observation_records.jsonl.gz'),str(O/'source_boundary_records.jsonl.gz')]},observations=len(records),no_corpus_or_word_answers=True))
scores=[]
for si,source in enumerate(sources):
    for ci,c in enumerate(CHANNELS[:4]):
        d=models[si,ci]
        for raw in SCORE_OBSERVATIONS:
            a=d.analyze(raw)
            for ri,weight in enumerate(c['weights']):
                if not a['supported']:
                    scores.append(dict(source_index=si,channel_index=ci,observation=raw,rule_index=ri,supported=False));continue
                analytic=a['chosen_rules'][ri]
                for (remaining,mask),n in a['context_counts'].items():
                    if ri in mask:
                        denominator=F(1)+len(c['units'])*remaining*c['background']+sum((c['weights'][k] for k in mask),F())
                        analytic-=n*weight/denominator
                evidence=[];perturbed=[]
                for sign in [-1,1]:
                    weights=list(c['weights']);weights[ri]=weight*F(str(exp(sign*SCORE_STEP)));perturbed.append(weights[ri])
                    dd=ReverseOpenSpellingEvidence(source,c['units'],c['bound'],c['rules'],weights,c['background'],100000,1000000)
                    evidence.append(dd.analyze(raw,False)['evidence'])
                numeric=(log(float(evidence[1]))-log(float(evidence[0])))/(2*SCORE_STEP)
                error=abs(numeric-float(analytic));assert error<SCORE_TOLERANCE
                scores.append(dict(source_index=si,channel_index=ci,observation=raw,rule_index=ri,supported=True,analytic_score=analytic,perturbed_weights=perturbed,perturbed_evidence=evidence,numeric_score=numeric,error=error))
                if time.perf_counter()-T>TIME_CAP:
                    savegz(O/'incomplete_scores.jsonl.gz',encode(scores));raise RuntimeError('registered five-minute score cap; incomplete gates unscored')
savegz(O/'score_records.jsonl.gz',encode(scores))
savegz(O/'old_new_growth_records.jsonl.gz',savings)
mem=memory();elapsed=time.perf_counter()-T
pred=dict(all692_exact_evidence_and_moment_comparisons_complete=True,
          source_boundaries_tail_and_action_conservation=True,
          evidence_only_equality_and_supported_scores_within_1e_minus6=all(r['error']<SCORE_TOLERANCE for r in scores if r['supported']),
          operational_within_300seconds_1GiB_and_state_caps=elapsed<=300 and mem['peak_working_set_bytes']<2**30 and all(r['new_growth_states']==r['old_growth_states'] for r in savings))
dump(O/'summary.json',dict(comparisons=len(records),source_boundary_words=len(boundaries),supported_comparisons=sum(r['analysis']['supported'] for r in records),score_checks=sum(r['supported'] for r in scores),unsupported_scores=sum(not r['supported'] for r in scores),maximum_score_error=max([0.]+[r['error'] for r in scores if r['supported']]),maximum_action_states=max(r['analysis']['action_states'] for r in records),maximum_growth_states=max(r['analysis']['growth_states'] for r in records),predictions=pred,joint_qualification_pass=all(pred.values()),seconds=elapsed,memory=mem,source_models=encode([s.model_counts() for s in sources]),strict_growth_savings=sum(r['new_growth_states']<r['old_growth_states'] for r in savings),old_total_growth_states=sum(r['old_growth_states'] for r in savings),new_total_growth_states=sum(r['new_growth_states'] for r in savings),no_corpus_or_word_mode=True,python=platform.python_version()))
print(dict(status='producer complete',predictions=pred),flush=True)
