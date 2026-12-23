"""Unexecuted numerical worker; frozen registration required."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import log,exp,isfinite
from datetime import datetime,timezone
import sys,time,unittest,platform,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from tools.E295_control_spec import SOURCES,ALPHA,CHANNELS,COMPARISONS,SCORE_OBSERVATIONS,SCORE_STEP,SCORE_TOLERANCE
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.log_domain_reverse_evidence import LogDomainReverseEvidence
LOG_TOL=1e-10;MOMENT_TOL=1e-10;SUM_TOL=1e-9

def compare(a,old):
 assert a['complete'] and a['supported']==old['supported'] and a['no_word_mode'] and a['no_state_or_path_pruning']
 assert (a['action_states'],a['growth_states'])==(old['action_states'],old['growth_states']);logerr=0.;momenterr=0.
 if old['supported']:
  p=F(*old['evidence']);expected=log(p.numerator)-log(p.denominator);logerr=abs(a['log_evidence']-expected);assert logerr<=LOG_TOL
 else:assert a['log_evidence'] is None and a['evidence_display']==0 and not a['evidence_display_underflow']
 for key in ('chosen_rules','chosen_background'):
  assert len(a[key])==len(old[key]);momenterr=max(momenterr,*[abs(x-float(F(*p))) for x,p in zip(a[key],old[key])],0.)
 momenterr=max(momenterr,abs(a['chosen_literals']-float(F(*old['chosen_literals']))))
 contexts={ast.literal_eval(k):F(*v) for k,v in old['context_counts'].items()};assert a['context_counts'].keys()==contexts.keys()
 for key,value in contexts.items():momenterr=max(momenterr,abs(a['context_counts'][key]-float(value)))
 lengths={int(k):F(*v) for k,v in old['length_posterior'].items()};assert a['length_posterior'].keys()==lengths.keys()
 for key,value in lengths.items():momenterr=max(momenterr,abs(a['length_posterior'][key]-float(value)))
 assert momenterr<=MOMENT_TOL
 if a['supported']:assert abs(sum(a['length_posterior'].values())-1)<=SUM_TOL
 actions=sum(a['chosen_rules'])+sum(a['chosen_background'])+a['chosen_literals'];assert abs(actions-sum(a['context_counts'].values()))<=SUM_TOL
 return logerr,momenterr

class ExtremeSource:
 order=2;alphabet=('a',)
 def __init__(self,p):self.p=p
 def next_probability(self,context,token):return 1-self.p if token is None else self.p

T=time.perf_counter();R=Path('results/E305/v1');reg=load('data/metadata/E305_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E305_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
f=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover('tests',pattern='test_log_domain_reverse_evidence.py'));dump(R/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==14
sources=[UnicodeEOSWordSource(wc,2,ALPHA) for wc in SOURCES];models={(si,ci):LogDomainReverseEvidence(s,c['units'],c['bound'],c['rules'],c['weights'],c['background'],100000,1000000) for si,s in enumerate(sources) for ci,c in enumerate(CHANNELS)}
old=readgz('results/E297/v1/observation_records.jsonl.gz');records=[];boundaries=[]
for si,s in enumerate(sources):
 d=models[si,0]
 for n in range(7):
  for chars in product(s.alphabet,repeat=n):
   w=''.join(chars);state=(0,());p=0.
   for c in reversed(w):state,factor=d._prepend_log(state,c);p+=factor
   p+=d._boundary_log(state[1]);ref=s.probability(w);error=abs(p-(log(ref.numerator)-log(ref.denominator)));assert error<=LOG_TOL;boundaries.append(dict(source_index=si,word=w,log_probability=p,absolute_error=error))
savegz(R/'source_boundary_records.jsonl.gz',boundaries)
for i,(si,ci,raw) in enumerate(COMPARISONS):
 d=models[si,ci];a=d.analyze(raw);b=d.analyze(raw,False);error,merror=compare(a,old[i]['analysis']);assert a['supported']==b['supported'] and (a['action_states'],a['growth_states'])==(b['action_states'],b['growth_states'])
 if a['supported']:assert abs(a['log_evidence']-b['log_evidence'])<=LOG_TOL
 c=CHANNELS[ci];consumed=a['chosen_literals']+sum(len(s)*n for (s,u),n in zip(c['rules'],a['chosen_rules']))+sum((j%c['bound']+1)*n for j,n in enumerate(a['chosen_background']));assert abs(consumed-sum(n*p for n,p in a['length_posterior'].items()))<=SUM_TOL
 records.append(dict(index=i,source_index=si,channel_index=ci,observation=raw,analysis=a,evidence_only=b,absolute_log_error=error,maximum_moment_error=merror))
 if (i+1)%25==0:savegz(R/'observation_progress.jsonl.gz',encode(records));dump(R/'progress.json',dict(completed=i+1,total=692,seconds=time.perf_counter()-T))
 if time.perf_counter()-T>300:raise RuntimeError('registered qualification time cap; no partial result is a pass')
savegz(R/'observation_records.jsonl.gz',encode(records));scores=[]
for si,s in enumerate(sources):
 for ci,c in enumerate(CHANNELS[:4]):
  for raw in SCORE_OBSERVATIONS:
   a=models[si,ci].analyze(raw)
   for ri,w in enumerate(c['weights']):
    if not a['supported']:scores.append(dict(source_index=si,channel_index=ci,observation=raw,rule_index=ri,supported=False));continue
    score=a['chosen_rules'][ri]
    for (remaining,mask),n in a['context_counts'].items():
     if ri in mask:score-=n*float(w/(1+len(c['units'])*remaining*c['background']+sum((c['weights'][k] for k in mask),F())))
    zs=[];perturbed=[]
    for sign in (-1,1):
     weights=list(c['weights']);weights[ri]=w*F(str(exp(sign*SCORE_STEP)));d=LogDomainReverseEvidence(s,c['units'],c['bound'],c['rules'],weights,c['background'],100000,1000000);zs.append(d.analyze(raw,False)['log_evidence']);perturbed.append(weights[ri])
    numeric=(zs[1]-zs[0])/(2*SCORE_STEP);err=abs(numeric-score);assert err<SCORE_TOLERANCE;scores.append(dict(source_index=si,channel_index=ci,observation=raw,rule_index=ri,supported=True,analytic_score=score,perturbed_weights=perturbed,perturbed_log_evidence=zs,numeric_score=numeric,error=err))
savegz(R/'score_records.jsonl.gz',encode(scores));extreme=[]
for p,n in ((F(1,10),400),(F(1,10**1000),2)):
 d=LogDomainReverseEvidence(ExtremeSource(p),(),1,max_states=1000,max_growth_states=1000);a=d.analyze('a'*n);ref=p**n*(1-p);target=log(ref.numerator)-log(ref.denominator);err=abs(a['log_evidence']-target);assert a['supported'] and a['evidence_display_underflow'] and isfinite(a['log_evidence']) and err<=LOG_TOL and a['chosen_literals']==n;extreme.append(dict(character_probability=p,length=n,analysis=a,absolute_log_error=err))
savegz(R/'extreme_support_records.jsonl.gz',encode(extreme));elapsed=time.perf_counter()-T;mem=memory();pred=dict(all692_approximate_probabilities_moments_and_counters_within_frozen_tolerances=True,all254_source_boundaries_and_conservation=True,all52_supported_scores_and_two_extreme_positive_support_controls=True,all14_fixtures_and_operational_300seconds_1GiB=elapsed<=300 and mem['peak_working_set_bytes']<2**30)
dump(R/'summary.json',dict(comparisons=692,source_boundary_words=len(boundaries),supported_comparisons=sum(r['analysis']['supported'] for r in records),supported_score_checks=sum(r['supported'] for r in scores),unsupported_scores=sum(not r['supported'] for r in scores),extreme_underflow_supported_cases=len(extreme),maximum_log_error=max(r['absolute_log_error'] for r in records),maximum_moment_error=max(r['maximum_moment_error'] for r in records),maximum_boundary_error=max(r['absolute_error'] for r in boundaries),maximum_score_error=max(r['error'] for r in scores if r['supported']),maximum_extreme_log_error=max(r['absolute_log_error'] for r in extreme),predictions=pred,joint_numerical_qualification_pass=all(pred.values()),seconds=elapsed,memory=mem,arithmetic='BINARY64_LOG_APPROXIMATE_NOT_EXACT',log_tolerance=LOG_TOL,moment_tolerance=MOMENT_TOL,sum_tolerance=SUM_TOL,score_tolerance=SCORE_TOLERANCE,no_corpus_or_word_mode=True,no_state_or_path_pruning=True));print(load(R/'summary.json'))
