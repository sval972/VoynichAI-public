"""Separate assessment verifier; checks all producer fields against reference truth."""
from fractions import Fraction as F
from decimal import Decimal as D
from tools import E844_io as io
from tools.E844_reference import analyze

def verify(a,b,reg,uniform,assessment):
 assert len(a)==len(b)==len(reg['views'])
 good=True;rows=[]
 for view,x,y in zip(reg['views'],a,b):
  assert x['sample']['view']==y['sample']['view']==view
  true=analyze(y['sample'],reg['run_length']);assert true==y['summary']
  p=x['summary'];same=all(p[k]==v for k,v in true.items() if k not in ['iid_expected_bounds','permutation_expected_bounds'])
  same_sample=x['sample']==y['sample'];intervals=True
  for name in ['iid','permutation']:
   bound=true[name+'_expected_bounds'];l,u=F(D(bound['lower'])),F(D(bound['upper']));intervals &= l<=F(D(p[name+'_expected_point']))<=u and 0<=u-l<=F(reg['max_expectation_interval_width'])
  ready=x['sample']['quota_met'] and y['sample']['quota_met'] and p['N']==reg['quota'];good &= same and same_sample and intervals and ready
  f=p['iid_expected_exact'];count=F(int(f['numerator']),int(f['denominator']))
  rows.append(dict(view=view,selected_records_equal=same_sample,summary_equal=same,expectation_enclosures_ok=bool(intervals),quota_ready=ready,run_prediction=p['maximal_qualifying_runs']>=1,iid_over_uniform_factor_gt10=count>10*uniform,observed_matching_windows=p['matching_windows'],maximal_qualifying_runs=p['maximal_qualifying_runs'],maximum_run=p['maximum_run']))
 expected=dict(P1='QUALIFIED_FIXED_DEVELOPMENT_CONTROL' if good else 'NOT_QUALIFIED_OR_NOT_READY',P2=dict(primary_run_at_least8=rows[0]['run_prediction'],iid_expectation_over_uniform_factor_gt10_both=all(x['iid_over_uniform_factor_gt10'] for x in rows)),P3='NO_NATIVE_LANGUAGE_OR_MECHANISM_INFERENCE',rows=rows,exact_arithmetic_not_population_p_value=True)
 assert assessment==expected
 return True

def check_run(regpath,out,uniform):
 reg=io.read(regpath);start=io.read(out+'/start.json');end=io.read(out+'/summary.json');last=start['utc'];rows=[];seen=0
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():break
  l=io.read(stem+'_launch.json');s=io.read(stem+'_supervisor.json');seen+=1
  assert l['command']==s['command']==[io.WORKER,'-X','utf8','tools/E844_worker.py',mode,regpath,stem]
  assert l['child_pid']==s['child_pid'] and l['parent_pid']==s['parent_pid']==start['parent_pid'] and 0<l['timeout_seconds']<=120
  assert last<=l['utc']<=s['utc']<=end['utc'] and s['child_ended'];last=s['utc']
  for k in ['stdout','stderr']:assert io.sha(s[k+'_raw']['path'])==s[k+'_raw']['sha256']
  if s['returncode']!=0 or s['timeout']:break
  if not io.local(stem+'/complete.json').exists():break
  ws=io.read(stem+'/start.json');wc=io.read(stem+'/complete.json')
  assert ws['pid']==s['child_pid'] and ws['parent_pid']==start['parent_pid'] and ws['mode']==wc['mode']==mode
  assert l['utc']<=ws['utc']<=wc['utc']<=s['utc'] and ws['registration_sha256']==wc['registration_sha256']==io.sha(regpath) and wc['all_views_complete']
  rows.append(wc['rows'])
 assert seen==end['owned_children_started'] and end['all_owned_children_ended'] and start['parent_pid']==end['parent_pid'] and start['registration_sha256']==io.sha(regpath)
 complete=len(rows)==2 and not end['deadline_exceeded'] and end['seconds']<=300
 if complete:
  assert end['analysis_present'] and end['stop_reason']=='CONTROL_COMPLETED'
  a=io.read(out+'/analysis.json');assert last<=a['utc']<=end['utc'] and a['producer_complete_sha256']==io.sha(out+'/producer/complete.json') and a['reference_complete_sha256']==io.sha(out+'/reference/complete.json')
  assert verify(*rows,reg,uniform,a['value']);return dict(P0='PASS_SCOPED_PROVENANCE',assessment=a['value'],rows=rows)
 assert not end['analysis_present'] and end['stop_reason'] in ['TOTAL_DEADLINE','PRODUCER_FAILED_OR_TIMEOUT','REFERENCE_FAILED_OR_TIMEOUT','MISSING_COMPLETE']
 return dict(P0='PARTIAL_REQUIRED_STAGE_OR_DEADLINE',assessment=None,rows=rows)
