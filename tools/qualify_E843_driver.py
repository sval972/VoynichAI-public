"""Direct exhaustive opaque-word truth; no actual registered source grid."""
from pathlib import Path
import sys,json,os,copy,ast
from itertools import product,groupby
from fractions import Fraction as F
from decimal import Decimal as D
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E843_io as io,E843_contract as p,E843_reference as q,E843_assessment as assessment,E843_verify as checker,run_E843 as run,audit_E843 as audit
from tools.E843_preflight import validate
OUT=io.BASE+'/qualification';cases=[];truth=[];unique_words=0
for m,max_n in [(2,12),(3,9),(4,7)]:
 for n in range(max_n+1):
  event={r:0 for r in range(2,9)};window={r:0 for r in range(2,9)};total=m**n
  for word in product(range(m),repeat=n):
   unique_words+=1;runs=[sum(1 for _ in group) for _,group in groupby(word)]
   for r in range(2,9):
    event[r]+=any(length>=r for length in runs);window[r]+=sum(max(length-r+1,0) for length in runs)
  for r in range(2,9):
   actual=F(event[r],total);expected=F(window[r],total);assert p.event_fraction(m,r,n)==q.integer_event(m,r,n)==actual and expected==F(max(n-r+1,0),m**(r-1))
   bound=q.event_bounds(m,r,n);point=p.cell(m,r,n);lo,hi=F(D(bound['lower'])),F(D(bound['upper']));assert lo<=actual<=hi and lo<=F(D(point['event_probability']))<=hi
   ap=q.approximation_bounds(m,r,n);exact_a=1-(1-F(1,m**(r-1)))**max(n-r+1,0);assert F(D(ap['lower']))<=exact_a<=F(D(ap['upper'])) and F(D(ap['lower']))<=F(D(point['approximation_probability']))<=F(D(ap['upper']))
   assert abs(F(D(point['event_probability']))+F(D(point['safe_probability']))-1)<=F(1,10**90)
   truth.append(dict(m=m,r=r,n=n,total_words=total,event_words=event[r],matching_windows_total=window[r],event_numerator=actual.numerator,event_denominator=actual.denominator,expected_numerator=expected.numerator,expected_denominator=expected.denominator))
assert len(truth)==217 and unique_words==59560
io.write(OUT+'/direct_enumeration_truth.json',dict(questions=217,unique_opaque_words=unique_words,rows=truth,repeated_queries_not_independent_replications=True,no_language_or_corpus=True));cases.append('217-direct-enumeration-event-and-window-truth')
for n in [7,8]:
 m=101;r=7;closed=F(1,m**(r-1)) if n==r else 2*F(1,m**(r-1))-F(1,m**r);assert p.event_fraction(m,r,n)==q.integer_event(m,r,n)==closed;b=q.cell_bounds(m,r,n);c=p.cell(m,r,n)
 for name in assessment.METRICS:assert F(D(b[name]['lower']))<=F(D(c[name]))<=F(D(b[name]['upper']))
 cases.append('rare-closed-form-'+str(n))
m,r,n=5,8,200;assert p.event_fraction(m,r,n)==q.integer_event(m,r,n);b=q.cell_bounds(m,r,n);c=p.cell(m,r,n);assert F(D(b['event_probability']['lower']))<=p.event_fraction(m,r,n)<=F(D(b['event_probability']['upper']));cases.append('longer-synthetic-integer-bound')
for args in [(True,8,10),(3,True,10),(3,8,True),(1,8,10),(3,1,10),(3,8,-1),(1001,8,10),(3,8,50001)]:
 for fn in [p.event_point,q.event_bounds]:
  try:fn(*args)
  except ValueError:pass
  else:raise AssertionError(args)
 cases.append('domain-reject-'+str(args))
for fn,args in [(p.event_fraction,(3,8,201)),(q.integer_event,(3,8,201)),(q.approximation_bounds,(2,2,1000)),(q.poisson_bounds,(F(1),))]:
 try:fn(*args)
 except ValueError:cases.append('unqualified-domain-'+str(len(cases)))
 else:raise AssertionError('domain guard')
for text,lo,hi in [('1.23e-5','0.00001225','0.00001235'),('2','1.5','2.5'),('0.030','0.0295','0.0305'),('1e3','500','1500')]:assert p.rounding_interval(text)==q.rounding_interval(text)==(D(lo),D(hi));cases.append('rounding-'+text)
def fake_reg():return dict(alphabet_sizes=[101],run_length=7,stream_lengths=[7,8],expected_cells=2,max_absolute_interval_width='1e-70',relative_error_tolerance='0.10',specification_ratio_prediction_lower='10',published_table13=[])
reg=fake_reg();points=[p.cell(101,7,n) for n in [7,8]];bounds=[q.cell_bounds(101,7,n) for n in [7,8]];a=assessment.assess(points,bounds,reg);assert a['P1']=='QUALIFIED_UNIFORM_RUN_MODEL_ONLY' and a['P2']=='APPROXIMATION_WITHIN_PREREGISTERED_TOLERANCE_ONLY' and checker.verify(points,bounds,reg,a);cases.append('synthetic-assessment-certificate')
for key in ['P1','P2','P3','original_scientific_gates_unchanged']:
 bad=copy.deepcopy(a);bad[key]=False
 try:checker.verify(points,bounds,reg,bad)
 except AssertionError:cases.append('certificate-reject-'+key)
 else:raise AssertionError(key)
badpoints=copy.deepcopy(points);badpoints[0]['event_probability']='0.5';negative=assessment.assess(badpoints,bounds,reg);assert negative['P1']=='CALCULATION_NOT_QUALIFIED' and checker.verify(badpoints,bounds,reg,negative);cases.append('mismatch-not-model-result')
wide_reg={**reg,'alphabet_sizes':[5],'run_length':8,'stream_lengths':[200],'expected_cells':1};wide=assessment.assess([c],[b],wide_reg);assert wide['P1']=='CALCULATION_NOT_QUALIFIED' and checker.verify([c],[b],wide_reg,wide);cases.append('wide-valid-bounds-not-precision-qualified')

saved=(io.R,io.verify,io.owned,audit.R);stages=[]
for mode in ['good','disagreement','producer_failed','reference_failed','deadline','missing_complete','analysis_corrupt']:
 root=R/OUT/('stage_'+mode)
 for folder in [io.BASE,'tools','data/metadata','logs/storage_resume_2026_10_03','tmp','cache']:(root/folder).mkdir(parents=True,exist_ok=True)
 for name in ['E843_io.py','E843_worker.py','E843_contract.py','E843_reference.py']:(root/'tools'/name).write_bytes((R/'tools'/name).read_bytes())
 io.R=root;io.verify=lambda:None;audit.R=root
 try:
  reg={**fake_reg(),'bindings':{},'SYNTHETIC':True};io.write('data/metadata/E843_preregistration.json',reg);io.write('data/metadata/E843_code_freeze.json',dict(utc='2000-01-01T00:00:00+00:00',bindings={},runtime_files=[],SYNTHETIC=True));io.write(io.BASE+'/qualification.json',dict(status='PASS',exhaustive_questions=217,negative_final_branches_qualified=True,SYNTHETIC=True))
  def guard(tag,start=None):
   io.write('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(started_utc=start or io.now(),finished_utc=io.now(),worker_pid=os.getpid(),worker_returncode=0,stop_reason=None,storage_events=[],SYNTHETIC=True));io.local('logs/storage_resume_2026_10_03/'+tag+'.log').write_text('SOURCE_FREE\n')
  for tag in ['E843_registration_v1','E843_qualification_v1','E843_freeze_v1']:guard(tag)
  def inject(command,stem,timeout):
   parser=command[4];synthetic=(mode in ['deadline','producer_failed','disagreement'] and parser=='producer') or (mode in ['reference_failed','missing_complete'] and parser=='reference')
   if not synthetic:return saved[2](command,stem,timeout)
   io.write(stem+'_launch.json',dict(utc=io.now(),command=command,child_pid=os.getpid(),parent_pid=os.getpid(),timeout_seconds=timeout,SYNTHETIC=True));rc=7 if mode in ['producer_failed','reference_failed'] else 0
   io.local(stem).mkdir();io.write(stem+'/start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getpid(),mode=parser,registration_sha256=io.sha('data/metadata/E843_preregistration.json'),SYNTHETIC=True))
   if rc==0:
    rows=[];files=[]
    for n in [7,8]:
     params=dict(m=101,r=7,n=n);j=len(rows);io.write(stem+f'/intent_{j:03}.json',dict(utc=io.now(),ordinal=j,parameters=params));value=p.cell(**params) if parser=='producer' else q.cell_bounds(**params)
     if mode=='disagreement' and j==0:value['event_probability']='0.5'
     path=stem+f'/cell_{j:03}.json';io.write(path,dict(utc=io.now(),ordinal=j,parameters=params,value=value));rows.append(value);files.append(dict(path=path,sha256=io.sha(path)))
    if mode!='missing_complete':io.write(stem+'/complete.json',dict(utc=io.now(),registration_sha256=io.sha('data/metadata/E843_preregistration.json'),mode=parser,rows=rows,cell_files=files,all_registered_cells_complete=True,SYNTHETIC=True))
   out=dict(utc=io.now(),command=command,child_pid=os.getpid(),parent_pid=os.getpid(),returncode=rc,timeout=False,child_ended=True,SYNTHETIC=True)
   for label in ['stdout','stderr']:
    path=stem+'_'+label+'.bin';io.local(path).write_bytes(b'');out[label+'_raw']=dict(path=path,sha256=io.sha(path),bytes=0)
   return out
  io.owned=inject;started=io.now();error=None
  try:
   if mode=='deadline':
    with patch.object(run.time,'monotonic',side_effect=[0,0,301,302]):run.main()
   else:run.main()
  except FileNotFoundError as e:assert mode=='missing_complete';error=type(e).__name__
  guard('E843_pipeline_v1',started)
  if mode=='analysis_corrupt':
   path=run.OUT+'/analysis.json';original=io.read(path);io.write(io.BASE+'/original_analysis_source_free.json',original);original['value']['P3']='FALSE_NATIVE_INFERENCE';io.local(path).write_text(json.dumps(original))
  if mode in ['missing_complete','analysis_corrupt']:
   try:audit.final()
   except (FileNotFoundError,AssertionError):pass
   else:raise AssertionError('bad final accepted')
   assert not io.local(io.BASE+'/independent_audit.json').exists();status='FINAL_REJECTED_'+mode.upper()
  else:
   audit.final();out=io.read(io.BASE+'/independent_audit.json');status=out['P0'];assert (status=='PARTIAL_REQUIRED_STAGE_OR_DEADLINE')==(mode in ['producer_failed','reference_failed','deadline'])
   if mode=='good':assert out['assessment']['P1']=='QUALIFIED_UNIFORM_RUN_MODEL_ONLY'
   if mode=='disagreement':assert out['assessment']['P1']=='CALCULATION_NOT_QUALIFIED'
  stages.append(dict(case=mode,P0=status,actual_pipeline_and_final=True,synthetic_guards=True,negative_transport_injected=mode in ['producer_failed','reference_failed','deadline','missing_complete','disagreement'],actual_two_owned_workers=mode in ['good','analysis_corrupt'],source_free_parameters_only=True))
 finally:io.R,io.verify,io.owned,audit.R=saved
controls=[]
for name,command,timeout,rc,timed in [('success',[sys.executable,'-c','print(1)'],10,0,False),('failure',[sys.executable,'-c','raise SystemExit(7)'],10,7,False),('timeout',[sys.executable,'-c','import time;time.sleep(3)'],.1,None,True)]:
 x=io.owned(command,OUT+'/real_'+name,timeout);io.write(OUT+'/real_'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (rc is None or x['returncode']==rc);controls.append(name)
rr=dict(utc='2026-01-01T00:00:01+00:00');rg=dict(script='tools/register_E843.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-01-01T00:00:00+00:00',finished_utc='2026-01-01T00:00:02+00:00');qg={**rg,'script':'tools/qualify_E843.py','started_utc':'2026-01-01T00:00:03+00:00','finished_utc':'2026-01-01T00:00:04+00:00'}
assert validate(rr,rg,qg);cases.append('prospective-clean-guards')
for key,value in [('script','wrong'),('worker_returncode',1),('storage_events',[154]),('stop_reason','STOP'),('started_utc','2025-12-31T23:59:59+00:00')]:
 try:validate(rr,rg,{**qg,key:value})
 except AssertionError:cases.append('prospective-reject-'+key)
 else:raise AssertionError(key)
for path in (R/'tools').glob('*E843*.py'):ast.parse(path.read_text(encoding='utf8'))
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',cases=cases,case_count=len(cases),exhaustive_questions=217,unique_enumerated_opaque_words=unique_words,actual_stage_driver_cases=stages,real_owned_process_controls=controls,negative_final_branches_qualified=True,source_free=True,actual26_47_grid_not_run=True,shared_Decimal_runtime_limits_disclosed=True))
print(json.dumps(dict(status='PASS',finite_cases=len(cases),exhaustive_questions=217,opaque_words=unique_words,stage_cases=len(stages),real_controls=len(controls))))
