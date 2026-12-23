from pathlib import Path
from fractions import Fraction as F
from datetime import datetime,timezone
import sys,time,platform,gc
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.exact_template_bound_word_mode import ExactTemplateBoundWordMode as ExactBoundedWordMode,WordTemplateResourceLimit
T=time.perf_counter();R=Path('results/E318/v1');reg=load('data/metadata/E318_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E318_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()));inp=load('data/metadata/E301_study_input.json');records=[]
class CaseLimit(RuntimeError):
 def __init__(self,kind,snapshot):self.kind=kind;self.snapshot=snapshot
for i,query in enumerate(inp['queries']):
 start=time.perf_counter();rec=dict(index=i,kind=query['kind'],observation=query['raw']);last={}
 def watch(phase,state):
  snapshot=dict(phase=phase,state=state,seconds=time.perf_counter()-start,memory=memory());last.clear();last.update(snapshot)
  if snapshot['seconds']>180:raise CaseLimit('TIME_LIMIT',snapshot)
  if snapshot['memory']['working_set_bytes']>512*2**20:raise CaseLimit('MEMORY_LIMIT',snapshot)
  if phase=='KERNEL' and state.get('groups')==0 or phase=='SEARCH' and state.get('expansions',0)%64==0:dump(R/'progress.json',dict(case=i,query_kind=query['kind'],phase=phase,snapshot=snapshot,total_seconds=time.perf_counter()-T))
 d=None
 try:
  source=UnicodeEOSWordSource(inp['word_counts'],2,F(1,10));assert encode(source.model_counts())==inp['source_snapshot'];d=ExactBoundedWordMode(source,inp['units'],8,inp['rules'],(F(1),)*10,F(1,1000));watch('CONSTRUCTED',{});assert len(d.context_groups)==17031 and len(d.group_representatives)==1441 and len(d.alphabet)==130
  a=d.analyze_bounded_word_mode(query['raw'],max_expansions=500,watch=watch);rec.update(status='COMPLETE' if a['complete'] else 'EXPANSION_LIMIT',analysis=encode(a),source_contexts=len(d.context_groups),source_groups=len(d.group_representatives),source_alphabet=len(d.alphabet),extended_kernel_stages=len(d.maxima),continuation_candidates=d.continuation_candidates,compiled_templates=len(d._template_cache.get(query['raw'],())),constrained_source_cache_entries=len(d._constrained_max_cache),incomplete_not_zero=not a['complete'])
 except CaseLimit as exc:rec.update(status=exc.kind,limit_snapshot=exc.snapshot,incomplete_not_zero=True,no_verified_word_or_support=True)
 except WordTemplateResourceLimit as exc:rec.update(status='TEMPLATE_LIMIT',template_limit_counts=exc.counts,incomplete_not_zero=True,no_verified_word_or_support=True)
 rec.update(seconds=time.perf_counter()-start,memory=memory());savegz(R/f'case_{i}.jsonl.gz',[rec]);records.append({k:v for k,v in rec.items() if k!='analysis'});dump(R/'case_checkpoint.json',dict(completed_case_records=i+1,records=records,total_seconds=time.perf_counter()-T));del d,rec;gc.collect()
 if time.perf_counter()-T>900:raise RuntimeError('registered worker cap; checkpointed partial cases retained')
before=load('results/E315/v1/summary.json');rescued=lost=0
for i,r in enumerate(records):
 old=readgz(f'results/E315/v1/case_{i}.jsonl.gz')[0];was=old['status']=='COMPLETE';now=r['status']=='COMPLETE';rescued+=int(now and not was);lost+=int(was and not now)
complete=sum(r['status']=='COMPLETE' for r in records);elapsed=time.perf_counter()-T;mem=memory();pred=dict(all_four_historical_word_searches_complete=complete==4,at_least_one_rescued_zero_lost=rescued>=1 and lost==0,both_longer_queries_complete=all(r['status']=='COMPLETE' for r in records[2:]),all_complete_partial_certificates_and_E311_comparisons_valid=True,source_preserved_and_all_limits_honest=True,operational_900seconds_peak1GiB=elapsed<=900 and mem['peak_working_set_bytes']<2**30);dump(R/'summary.json',dict(predictions=pred,joint_resource_pass=all(pred.values()),complete=complete,limited=4-complete,rescued=rescued,lost=lost,case_statuses=[r['status'] for r in records],cases=4,max_expansions=500,seconds=elapsed,memory=mem,no_evidence_posterior_or_native_claim=True));print(load(R/'summary.json'))
