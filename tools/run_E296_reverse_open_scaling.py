from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction as F
import sys,time,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from tools.E296_control_spec import CASES,specification,ConstantSource,CASE_SECONDS,WORKER_SECONDS,ACTION_CAP,GROWTH_CAP
from src.statistics.reverse_open_spelling_evidence import ReverseOpenSpellingEvidence,ReverseEvidenceResourceLimit

class CaseTimeLimit(RuntimeError):pass
T=time.perf_counter();O=Path('results/E296/v1');reg=load('data/metadata/E296_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert platform.python_version()==reg['python'] and not O.exists();O.mkdir(parents=True)
dump(O/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E296_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
records=[]
for index,(size,bound,inventory,raw,moments) in enumerate(CASES):
 start=time.perf_counter();spec=specification(size,bound,inventory);calls=[0];constructor_seconds=None;scoring_seconds=None
 record=dict(index=index,alphabet_size=size,bound=bound,inventory=inventory,observation=raw,moments=moments,specification=spec)
 try:
  d=ReverseOpenSpellingEvidence(ConstantSource(spec['alphabet']),spec['units'],bound,spec['rules'],spec['weights'],spec['background'],ACTION_CAP,GROWTH_CAP)
  constructor_seconds=time.perf_counter()-start
  if constructor_seconds>CASE_SECONDS:raise CaseTimeLimit('constructor deadline')
  original=d.automaton.transition
  def watched(node,char):
   calls[0]+=1
   if calls[0]%128==0 and time.perf_counter()-start>CASE_SECONDS:raise CaseTimeLimit('scoring deadline')
   return original(node,char)
  d.automaton.transition=watched;score_start=time.perf_counter();a=d.analyze(raw,moments);scoring_seconds=time.perf_counter()-score_start
  if time.perf_counter()-start>CASE_SECONDS:raise CaseTimeLimit('completion deadline overshoot')
  assert a['complete'] and 0<a['evidence']<1 and sum(a['length_posterior'].values())==1
  assert all(1<=n<=bound*len(raw) for n in a['length_posterior'])
  if moments:
   assert sum(a['chosen_rules'])+sum(a['chosen_background'])+a['chosen_literals']==sum(a['context_counts'].values())
   length=a['chosen_literals']+sum(len(s)*n for (s,u),n in zip(d.rules,a['chosen_rules']))+sum((i%bound+1)*n for i,n in enumerate(a['chosen_background']))
   assert length==sum(n*p for n,p in a['length_posterior'].items())
  record.update(status='COMPLETE',analysis=a)
 except (ReverseEvidenceResourceLimit,CaseTimeLimit) as exc:
  record.update(status='TIME_LIMIT' if isinstance(exc,CaseTimeLimit) else 'RESOURCE_LIMIT',reason=str(exc),incomplete_not_zero=True)
 record.update(constructor_seconds=constructor_seconds,scoring_seconds=scoring_seconds,seconds=time.perf_counter()-start,transition_calls=calls[0],memory=memory())
 records.append(encode(record));savegz(O/'case_progress.jsonl.gz',records)
 dump(O/'progress.json',dict(completed=len(records),total=len(CASES),seconds=time.perf_counter()-T));print(dict(case=index,status=record['status'],seconds=record['seconds']),flush=True)
 if time.perf_counter()-T>WORKER_SECONDS:raise RuntimeError('registered worker cap; no summary/gates')
savegz(O/'case_records.jsonl.gz',records)
completed=lambda rows:all(r['status']=='COMPLETE' for r in rows)
small=[r for r in records if not r['moments'] and r['alphabet_size']<=8];large=[r for r in records if not r['moments'] and r['alphabet_size']>=24 and r['bound']==8];tiny=[r for r in records if r['moments']];evidence=[r for r in records if not r['moments']]
elapsed=time.perf_counter()-T;mem=memory()
pred=dict(all36_classified_and_four_tiny_moment_cases_complete=len(records)==36 and completed(tiny),small_alphabets_all_complete=completed(small),large_alphabet_bound8_all_complete=completed(large),all32_evidence_complete_within_worker_memory_time=completed(evidence) and mem['peak_working_set_bytes']<2**30 and elapsed<=WORKER_SECONDS)
dump(O/'summary.json',dict(cases=36,complete=sum(r['status']=='COMPLETE' for r in records),resource_limited=sum(r['status']=='RESOURCE_LIMIT' for r in records),time_limited=sum(r['status']=='TIME_LIMIT' for r in records),predictions=pred,joint_resource_pass=all(pred.values()),seconds=elapsed,memory=mem,no_corpus_or_word_mode=True,larger_case_arithmetic_not_independently_enumerated=True))
print(dict(status='complete',predictions=pred),flush=True)
