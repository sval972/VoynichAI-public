from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks,savegz
from tools.E317_template_certificate_audit import SourceReference,audit_template_search as audit_search
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E318/v1');reg=load('data/metadata/E318_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert check_guard('E318_historical_word_search_v1')['worker_returncode']==0 and load(R/'execution_binding.json')['registration_sha256']==sha('data/metadata/E318_preregistration.json');inp=load('data/metadata/E301_study_input.json');ref=SourceReference(inp['word_counts']);assert len(ref.A)==130 and len(ref.contexts)==17031 and len(ref.reps)==1441;c=dict(units=inp['units'],bound=8,rules=tuple(tuple(r) for r in inp['rules']),weights=(F(1),)*10,background=F(1,1000));old=readgz('results/E311/v1/historical_mode_records.jsonl.gz');checked=[];statuses=[]
for i,query in enumerate(inp['queries']):
 records=readgz(R/f'case_{i}.jsonl.gz');assert len(records)==1;r=records[0];assert (r['index'],r['kind'],r['observation'])==(i,query['kind'],query['raw']);statuses.append(r['status'])
 if r['status'] in ('COMPLETE','EXPANSION_LIMIT'):
  a=r['analysis'];v=audit_search(inp['word_counts'],c,r['observation'],a,ref,False);assert a['complete']==(r['status']=='COMPLETE') and (r['source_alphabet'],r['source_contexts'],r['source_groups'])==(130,17031,1441)
  if r['status']=='EXPANSION_LIMIT':assert a['expansions']==500 and r['incomplete_not_zero']
  if i<2:
   truth=old[i]['analysis'];mass=F(*truth['winning_joint_mass']);assert F(*a['exact_optimality_lower_bound'])<=mass<=F(*a['global_word_joint_mass_upper_bound'])
   if a['complete']:assert a['mode']==truth['mode'] and F(*a['winning_joint_mass'])==mass
  checked.append(dict(index=i,status=r['status'],certificate=v))
 elif r['status']=='TEMPLATE_LIMIT':
  assert 'analysis' not in r and r['incomplete_not_zero'] and r['no_verified_word_or_support'];limits=r['template_limit_counts'];assert limits['complete_templates']>10000 or limits['states']>100000;checked.append(dict(index=i,status=r['status'],unscored_template_limit_valid=True))
 else:
  assert r['status'] in ('TIME_LIMIT','MEMORY_LIMIT') and 'analysis' not in r and r['incomplete_not_zero'] and r['no_verified_word_or_support'];snap=r['limit_snapshot'];assert snap['seconds']>180 if r['status']=='TIME_LIMIT' else snap['memory']['working_set_bytes']>512*2**20;checked.append(dict(index=i,status=r['status'],unscored_limit_snapshot_valid=True))
 dump(R/'audit_progress.json',dict(checked=len(checked),total=4,numerical_seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
before=load('results/E315/v1/summary.json');rescued=lost=common=0
for i in range(4):
 old=readgz(f'results/E315/v1/case_{i}.jsonl.gz')[0];new=readgz(R/f'case_{i}.jsonl.gz')[0];was=old['status']=='COMPLETE';now=new['status']=='COMPLETE';rescued+=int(now and not was);lost+=int(was and not now)
 if was and now:
  for field in ('mode','supported','winning_joint_mass'):assert old['analysis'][field]==new['analysis'][field]
  common+=1
s=load(R/'summary.json');complete=sum(t=='COMPLETE' for t in statuses);pred=dict(all_four_historical_word_searches_complete=complete==4,at_least_one_rescued_zero_lost=rescued>=1 and lost==0,both_longer_queries_complete=all(t=='COMPLETE' for t in statuses[2:]),all_complete_partial_certificates_and_E311_comparisons_valid=True,source_preserved_and_all_limits_honest=True,operational_900seconds_peak1GiB=s['seconds']<=900 and s['memory']['peak_working_set_bytes']<2**30);assert s['predictions']==pred and s['joint_resource_pass']==all(pred.values()) and s['complete']==complete and s['limited']==4-complete and s['case_statuses']==statuses;savegz(R/'certificate_audit_records.jsonl.gz',checked);numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_resource_pass=all(pred.values()),cases=4,complete=complete,limited=4-complete,case_statuses=statuses,certificates=checked,rescued=rescued,lost=lost,common_complete=common,independent_no_search_max_or_source_producer_import=True,no_evidence_posterior_or_native_claim=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(load(R/'validation.json'))
