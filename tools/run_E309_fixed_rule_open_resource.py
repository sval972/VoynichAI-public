"""Prospective narrowly checkable historical log evidence resource worker."""
from pathlib import Path
from fractions import Fraction as F
from math import log,isfinite
from datetime import datetime,timezone
import sys,time,gc,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.E269_control_spec import encode
from tools.E295_control_spec import SOURCES,ALPHA
from tools.E295_forward_reference import evidence
from tools.E306_one_marker_forward_reference import one_marker_reference
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.log_domain_reverse_evidence import LogDomainReverseEvidence,LogEvidenceNumericalError
from src.statistics.reverse_open_spelling_evidence import ReverseEvidenceResourceLimit

class CaseLimit(RuntimeError):
 def __init__(self,kind,snapshot):self.kind=kind;self.snapshot=snapshot
def error_against(a,b):
 logerror=abs(a['log_evidence']-log(b['evidence']));error=abs(a.get('chosen_literals',b['chosen_literals'])-b['chosen_literals'])
 if 'chosen_rules' in a:
  for x,y in zip(a['chosen_rules'],b['chosen_rules']):error=max(error,abs(x-y))
 for k,v in b['length_posterior'].items():error=max(error,abs(a['length_posterior'][k]-v))
 if 'chosen_background' in a:
  for x,y in zip(a['chosen_background'],b['chosen_background']):error=max(error,abs(x-y))
  assert set(a['context_counts'])==set(b['context_counts'])
  for k,v in b['context_counts'].items():error=max(error,abs(a['context_counts'][k]-v))
 return logerror,error

T=time.perf_counter();R=Path('results/E309/v1');reg=load('data/metadata/E309_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E309_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
tiny=[]
for si,wc in enumerate(SOURCES):
 for raw in ('x','a'):
  ref=one_marker_reference(wc,('x','a'),8,F(1,1000),raw);exact=evidence(raw,wc,ALPHA,dict(units=('x','a'),bound=8,rules=(),weights=(),background=F(1,1000)));z=exact['evidence'];loge=abs(log(ref['evidence'])-(log(z.numerator)-log(z.denominator)));err=abs(ref['chosen_literals']-float(exact['chosen_literals']))
  for key in ('chosen_background','chosen_rules'):
   for x,y in zip(ref[key],exact[key]):err=max(err,abs(x-float(y)))
  assert ref['length_posterior'].keys()==exact['length_posterior'].keys() and ref['context_counts'].keys()==exact['context_counts'].keys()
  for k,v in exact['length_posterior'].items():err=max(err,abs(ref['length_posterior'][k]-float(v)))
  for k,v in exact['context_counts'].items():err=max(err,abs(ref['context_counts'][k]-float(v)))
  assert loge<=1e-10 and err<=1e-10;tiny.append(dict(source_index=si,observation=raw,reference=ref,exact_original_terms=exact['word_checks'],absolute_log_error=loge,maximum_moment_error=err))
assert sum(r['exact_original_terms'] for r in tiny)==2044;savegz(R/'tiny_reference_qualification.jsonl.gz',encode(tiny))
inp=load('data/metadata/E301_study_input.json');wc=inp['word_counts'];units=tuple(inp['units']);raw=inp['queries'][1]['raw'];assert len(raw)==1 and raw in units;A=len(inp['source_snapshot']['alphabet']);assert A==130
assert encode(UnicodeEOSWordSource(wc,2,F(1,10)).model_counts())==inp['source_snapshot']==readgz('results/E269/v1/canonical_source_models.jsonl.gz')[0]['source']
rules=tuple(tuple(r) for r in inp['rules']);refs={}
for row in readgz('results/E308/v1/historical_reference_records.jsonl.gz'):
 a=row['analysis'];refs[row['observation']]={**a,'length_posterior':{int(k):v for k,v in a['length_posterior'].items()},'context_counts':{__import__('ast').literal_eval(k):v for k,v in a['context_counts'].items()}}
savegz(R/'inherited_complete_reference_binding.jsonl.gz',[dict(observation=o,reference_sha256=sha('results/E308/v1/historical_reference_records.jsonl.gz')) for o in ('',raw)])
census=load('results/E308/v1/symbolic_census.json');predicted_action=census['action_states'];predicted_growth=census['growth_states'];records=[]
for i,(obs,moments) in enumerate((('',False),(raw,False),('',True),(raw,True))):
 start=time.perf_counter();calls=[0];d=None;a=None;constructor=None;rec=dict(index=i,observation=obs,moments=moments)
 def check():
  sec=time.perf_counter()-start;mem=memory()
  if sec>180:raise CaseLimit('TIME_LIMIT',dict(seconds=sec,memory=mem))
  if mem['working_set_bytes']>512*2**20:raise CaseLimit('MEMORY_LIMIT',dict(seconds=sec,memory=mem))
 try:
  s=UnicodeEOSWordSource(wc,2,F(1,10));d=LogDomainReverseEvidence(s,units,8,rules,(F(1),)*len(rules),F(1,1000),130000,200000);constructor=time.perf_counter()-start;check();original=d.automaton.transition
  def watched(node,c):
   calls[0]+=1
   if calls[0]%1024==0:check()
   return original(node,c)
  d.automaton.transition=watched;a=d.analyze(obs,moments);check();le,me=error_against(a,refs[obs]);assert a['complete'] and a['supported'] and isfinite(a['log_evidence']) and le<=1e-8 and me<=1e-8 and abs(sum(a['length_posterior'].values())-1)<=1e-9
  if obs:assert (a['action_states'],a['growth_states'])==(predicted_action,predicted_growth)
  if moments:
   assert abs(sum(a['chosen_rules'])+sum(a['chosen_background'])+a['chosen_literals']-sum(a['context_counts'].values()))<=1e-9
   assert abs(a['chosen_literals']+sum(len(s)*v for (s,u),v in zip(rules,a['chosen_rules']))+sum((j%8+1)*v for j,v in enumerate(a['chosen_background']))-sum(k*v for k,v in a['length_posterior'].items()))<=1e-9
  rec.update(status='COMPLETE',analysis=a,absolute_log_reference_error=le,maximum_moment_reference_error=me)
 except (CaseLimit,ReverseEvidenceResourceLimit,LogEvidenceNumericalError) as exc:
  kind=exc.kind if isinstance(exc,CaseLimit) else 'RESOURCE_LIMIT' if isinstance(exc,ReverseEvidenceResourceLimit) else 'NUMERICAL_FAILURE';rec.update(status=kind,reason=str(exc),incomplete_not_zero=True,limit_snapshot=exc.snapshot if isinstance(exc,CaseLimit) else None)
 rec.update(constructor_seconds=constructor,seconds=time.perf_counter()-start,transition_calls=calls[0],memory=memory());records.append(encode(rec));savegz(R/'case_progress.jsonl.gz',records);dump(R/'progress.json',dict(completed=len(records),total=4,last_status=rec['status'],seconds=time.perf_counter()-T));print(dict(case=i,status=rec['status'],seconds=rec['seconds']),flush=True)
 d=None;a=None;gc.collect()
 if time.perf_counter()-T>900:raise RuntimeError('registered worker cap; incomplete unscored')
savegz(R/'case_records.jsonl.gz',records);elapsed=time.perf_counter()-T;mem=memory();complete=all(r['status']=='COMPLETE' for r in records);nonempty=[r for r in records if r['observation']];pred=dict(all_four_tiny_forward_references_pass_2044_terms=True,all_four_historical_cases_complete_positive=complete,both_nonempty_state_predictions_and_full_reference_outputs_pass=all(r['status']=='COMPLETE' for r in nonempty),worker_900seconds_peak1GiB_and_incomplete_not_zero=elapsed<=900 and mem['peak_working_set_bytes']<2**30)
dump(R/'summary.json',dict(cases=4,complete=sum(r['status']=='COMPLETE' for r in records),limited=sum(r['status']!='COMPLETE' for r in records),source_alphabet=A,marker_units=len(units),predicted_nonempty_action_states=predicted_action,predicted_nonempty_growth_states=predicted_growth,tiny_reference_cases=4,tiny_original_terms=2044,fixed_rules=len(rules),complete_reference_lineage_E308=True,predictions=pred,joint_resource_pass=all(pred.values()),seconds=elapsed,memory=mem,arithmetic='BINARY64_LOG_APPROXIMATE_NOT_EXACT',known_source_fixed_TOP1_uniform_rules=True,no_fitting_native_or_word_mode=True));print(load(R/'summary.json'))
