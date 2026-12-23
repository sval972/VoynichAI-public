from pathlib import Path
from fractions import Fraction as F
from math import log,isclose
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E307_control_spec import CASES
from tools.E295_forward_reference import evidence,matched_paths
from tools.E312_word_search_certificate_audit import SourceReference
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E316/v1');reg=load('data/metadata/E316_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert check_guard('E316_one_marker_ambiguity_v1')['worker_returncode']==0 and load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E316_preregistration.json');assert load(R/'fixtures.json')==dict(tests=4,failures=0,errors=0,pass_=True);tiny=readgz(R/'tiny_ambiguity_records.jsonl.gz');old=readgz('results/E310/v1/mode_records.jsonl.gz');assert len(tiny)==64
for case,r,m in zip(CASES,tiny,old):
 ref=evidence(case['observation'],case['word_counts'],F(1,10),case['channel']);win=F(*m['analysis']['winning_joint_mass']);z=ref['evidence'];assert r['index']==case['index'] and r['mode']==m['analysis']['mode'] and F(*r['winning_mass'])==win and F(*r['evidence'])==z and r['analysis']['supported']==bool(z)
 if z:assert 0<win/z<=1 and F(*r['analysis']['maximum_word_posterior'])==win/z and F(*r['analysis']['conditional_optimal_decision_error'])==1-win/z
 else:assert not win and r['analysis']['maximum_word_posterior'] is None and r['analysis']['conditional_optimal_decision_error'] is None
inp=load('data/metadata/E301_study_input.json');ref=SourceReference(inp['word_counts']);oldmode=readgz('results/E311/v1/historical_mode_records.jsonl.gz');records=readgz(R/'historical_ambiguity_records.jsonl.gz');assert len(records)==4;stats=[]
for r,(ch,i,obs) in zip(records,((ch,i,o) for ch in ('BACKGROUND_ONLY','FROZEN_TOP1_UNIFORM') for i,o in enumerate(('',inp['queries'][1]['raw'])))):
 assert (r['channel'],r['observation'])==(ch,obs);rules=() if ch=='BACKGROUND_ONLY' else tuple(tuple(v) for v in inp['rules']);weights=(F(1),)*len(rules)
 if ch=='BACKGROUND_ONLY':
  words={''} if not obs else {ref.kernel(ref.groups[None,None],n)[1] for n in range(1,9)}
  if obs in ref.A:words.add(obs)
 else:words={v['word'] for v in oldmode[i]['analysis']['candidates']}
 candidates=[]
 for w in sorted(words):
  pi=ref.prior(w);q=matched_paths(w,obs,inp['units'],8,rules,F(1,1000),weights)['mass']
  if q:candidates.append(dict(word=w,source_prior=pi,channel_probability=q,joint_mass=pi*q))
 actual=[dict(word=v['word'],source_prior=F(*v['source_prior']),channel_probability=F(*v['channel_probability']),joint_mass=F(*v['joint_mass'])) for v in r['candidates']];assert actual==candidates;win=min(candidates,key=lambda v:(-v['joint_mass'],v['word']));mass=win['joint_mass'];assert r['mode']==win['word'] and F(*r['winning_mass'])==mass
 if ch=='FROZEN_TOP1_UNIFORM':assert r['mode']==oldmode[i]['analysis']['mode'] and r['winning_mass']==oldmode[i]['analysis']['winning_joint_mass']
 eid='E306' if ch=='BACKGROUND_ONLY' else 'E309';e=readgz(f'results/{eid}/v1/case_records.jsonl.gz')[i];assert e['status']=='COMPLETE' and e['observation']==obs and r['evidence_log']==e['analysis']['log_evidence'];reference=readgz('results/E306/v1/historical_forward_references.jsonl.gz')[i]['reference'] if ch=='BACKGROUND_ONLY' else readgz('results/E308/v1/historical_reference_records.jsonl.gz')[i]['analysis'];z=reference['evidence'];assert r['independent_reference_evidence']==z;p=float(mass)/z;a=r['analysis'];assert a['supported'] and a['no_certified_posterior_error_or_semantic_confidence'] and a['arithmetic']=='EXACT_NUMERATOR_BINARY64_LOG_DENOMINATOR_APPROXIMATE'
 assert abs(a['maximum_word_posterior_display']-p)<=1e-8 and abs(a['log_maximum_word_posterior']-(log(mass.numerator)-log(mass.denominator)-r['evidence_log']))<=1e-8 and abs(a['conditional_optimal_decision_error_display']-(1-p))<=1e-8 and abs(a['minentropy_bits_display']+log(p)/log(2))<=1e-8 and isclose(a['reciprocal_maximum_probability_display'],1/p,rel_tol=1e-8,abs_tol=1e-8) and abs(r['independent_reference_maxposterior']-p)<=1e-8;stats.append(a['maximum_word_posterior_display']);assert time.perf_counter()-T<900
s=load(R/'summary.json');pred=dict(all64_exact_tiny_joins_and_four_fixtures_valid=True,all_four_historical_source_mode_and_reference_joins_valid=True,both_nonempty_model_maximum_word_posteriors_below_half=all(stats[i]<.5 for i in (1,3)),operational_300seconds_512MiB=s['seconds']<=300 and s['memory']['peak_working_set_bytes']<=512*2**20);assert s['predictions']==pred and s['joint_diagnostic_pass']==all(pred.values()) and s['nonempty_model_maxposterior_displays']==[stats[i] for i in (1,3)];numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_diagnostic_pass=all(pred.values()),tiny_cases=64,historical_cases=4,scientific_fixtures=4,independent_source_kernel_candidate_paths_and_probability_joins=True,no_producer_join_mode_or_source_import=True,approximate_model_conditional_not_semantic_confidence=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
