from pathlib import Path
from fractions import Fraction as F
from datetime import datetime,timezone
import sys,time,platform,gc
from statistics import median
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from tools.E301_control_spec import study_input,REFERENCE_CHANNELS,REFERENCE_WORDS,REFERENCE_OUTPUTS,REFERENCE_CHECKS,CASE_SECONDS,WORKER_SECONDS,MEMORY_BYTES,ACTION_CAP,GROWTH_CAP
from tools.E301_fixed_word_reference import conditional_probability
from tools.E295_forward_reference import matched_paths
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.reverse_open_spelling_evidence import ReverseEvidenceResourceLimit
from src.statistics.compact_source_reverse_evidence import CompactSourceReverseEvidence as SharedGrowthReverseEvidence
class CaseTimeLimit(RuntimeError):pass
class CaseMemoryLimit(RuntimeError):pass
T=time.perf_counter();O=Path('results/E304/v1');reg=load('data/metadata/E304_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert platform.python_version()==reg['python'] and not O.exists();O.mkdir(parents=True)
dump(O/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E304_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
fixture=[]
for ci,c in enumerate(REFERENCE_CHANNELS):
 for word in REFERENCE_WORDS:
  for raw in REFERENCE_OUTPUTS:
   q=conditional_probability(word,raw,c['units'],2,c['rules'],c['weights'],c['background'])
   expected=matched_paths(word,raw,c['units'],2,c['rules'],c['background'],c['weights'])['mass'];assert q==expected
   fixture.append(dict(channel=ci,word=word,observed=raw,probability=q))
assert len(fixture)==REFERENCE_CHECKS;savegz(O/'reference_qualification_records.jsonl.gz',encode(fixture));dump(O/'reference_qualification.json',dict(status='pass',exact_checks=len(fixture)));del fixture
prepared=study_input();assert encode(prepared)==load('data/metadata/E301_study_input.json');dump(O/'study_binding.json',dict(study_input_sha256=sha('data/metadata/E301_study_input.json'),source_snapshot_exactly_matches_E269=True,no_targets_or_native=True))
records=[]
for case in prepared['cases']:
 start=time.perf_counter();query=prepared['queries'][case['query']];rules=prepared['rules'] if case['channel']=='FROZEN_TOP1_UNIFORM' else ();calls=[0];constructor_seconds=None;scoring_seconds=None
 record=dict(**case,kind=query['kind'],observation=query['raw'],rule_count=len(rules));a=None;limit_snapshot=[None]
 def check():
  seconds=time.perf_counter()-start
  if seconds>CASE_SECONDS:
   limit_snapshot[0]=dict(criterion='TIME',seconds=seconds);raise CaseTimeLimit('registered case deadline')
  measured=memory()
  if measured['working_set_bytes']>MEMORY_BYTES:
   limit_snapshot[0]=dict(criterion='MEMORY',seconds=seconds,memory=measured);raise CaseMemoryLimit('registered working-set limit; incomplete not zero')
 try:
  source=UnicodeEOSWordSource(prepared['word_counts'],2,F(1,10));d=SharedGrowthReverseEvidence(source,prepared['units'],8,rules,(F(1),)*len(rules),F(1,1000),ACTION_CAP,GROWTH_CAP)
  constructor_seconds=time.perf_counter()-start;check();original=d.automaton.transition
  def watched(node,char):
   calls[0]+=1
   if calls[0]%128==0:check()
   return original(node,char)
  d.automaton.transition=watched;scoring_start=time.perf_counter();a=d.analyze(query['raw'],case['moments']);scoring_seconds=time.perf_counter()-scoring_start;check()
  assert a['complete'] and 0<=a['evidence']<=1
  if a['supported']:assert sum(a['length_posterior'].values())==1
  else:assert not a['evidence'] and a['length_posterior']=={}
  if query['kind']=='EMPTY':assert a['evidence']==source.probability('')
  if case['moments']:
   assert sum(a['chosen_rules'])+sum(a['chosen_background'])+a['chosen_literals']==sum(a['context_counts'].values())
   consumed=a['chosen_literals']+sum(len(s)*n for (s,u),n in zip(rules,a['chosen_rules']))+sum((i%8+1)*n for i,n in enumerate(a['chosen_background']))
   assert consumed==sum(n*p for n,p in a['length_posterior'].items())
  record.update(status='COMPLETE',analysis=a)
 except (ReverseEvidenceResourceLimit,CaseTimeLimit,CaseMemoryLimit) as exc:
  status='TIME_LIMIT' if isinstance(exc,CaseTimeLimit) else 'MEMORY_LIMIT' if isinstance(exc,CaseMemoryLimit) else 'RESOURCE_LIMIT'
  record.update(status=status,reason=str(exc),incomplete_not_zero=True,limit_snapshot=limit_snapshot[0]);a=None
 record.update(constructor_seconds=constructor_seconds,scoring_seconds=scoring_seconds,seconds=time.perf_counter()-start,transition_calls=calls[0],memory=memory())
 records.append(encode(record));savegz(O/'case_progress.jsonl.gz',records);dump(O/'progress.json',dict(completed=len(records),total=12,last_status=record['status'],seconds=time.perf_counter()-T))
 print(dict(case=case['index'],kind=query['kind'],channel=case['channel'],moments=case['moments'],status=record['status'],seconds=record['seconds']),flush=True)
 if 'd' in globals():del d
 if 'source' in globals():del source
 a=None;gc.collect()
 if time.perf_counter()-T>WORKER_SECONDS:raise RuntimeError('registered worker cap; incomplete gates unscored')
savegz(O/'case_records.jsonl.gz',records);elapsed=time.perf_counter()-T;mem=memory()
empty=[r for r in records if r['kind']=='EMPTY'];evidence=[r for r in records if not r['moments']];moments=[r for r in records if r['moments']];complete=lambda rs:all(r['status']=='COMPLETE' for r in rs)
pred=dict(all12_classified_four_empty_complete_reference10540_pass=len(records)==12 and complete(empty),all8_evidence_complete_positive_within_limits=complete(evidence) and all(r['analysis']['supported'] for r in evidence),all4_full_moments_complete_conserve=complete(moments),completed_empty_source_partial_checks_and_resources=elapsed<=WORKER_SECONDS and mem['peak_working_set_bytes']<2**30)
old=readgz('results/E301/v1/case_records.jsonl.gz');common=[(n,o) for n,o in zip(records,old) if n['status']==o['status']=='COMPLETE']
assert all(n['analysis']==o['analysis'] for n,o in common)
rescued=sum(n['status']=='COMPLETE' and o['status']!='COMPLETE' for n,o in zip(records,old));lost=sum(n['status']!='COMPLETE' and o['status']=='COMPLETE' for n,o in zip(records,old))
old_empty=median(o['constructor_seconds'] for o in old if o['kind']=='EMPTY');new_empty=median(n['constructor_seconds'] for n in records if n['kind']=='EMPTY')
pred['all_four_old_complete_equal_zero_lost_and_empty_constructor_half']=len(common)==4 and lost==0 and new_empty<=old_empty/2
savegz(O/'old_new_constructor_records.jsonl.gz',[dict(case=n['index'],old_status=o['status'],new_status=n['status'],old_constructor_seconds=o['constructor_seconds'],new_constructor_seconds=n['constructor_seconds']) for n,o in zip(records,old)])
dump(O/'summary.json',dict(cases=12,complete=sum(r['status']=='COMPLETE' for r in records),resource_limited=sum(r['status']=='RESOURCE_LIMIT' for r in records),time_limited=sum(r['status']=='TIME_LIMIT' for r in records),memory_limited=sum(r['status']=='MEMORY_LIMIT' for r in records),predictions=pred,joint_resource_pass=all(pred.values()),reference_checks=REFERENCE_CHECKS,source_alphabet=len(prepared['source_snapshot']['alphabet']),marker_units=len(prepared['units']),frozen_rules=len(prepared['rules']),training_vocabulary=len(prepared['word_counts']),seconds=elapsed,memory=mem,no_fitting_targets_native_or_word_mode=True,known_language_source_and_literal_supervision=True,common_complete_cases=len(common),rescued_cases=rescued,lost_complete_cases=lost,old_median_empty_constructor_seconds=old_empty,new_median_empty_constructor_seconds=new_empty,no_training_density_or_recovery_claim=True))
print(dict(status='complete',predictions=pred),flush=True)
