from pathlib import Path
import sys,copy,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR151_policy as p,LR151_reference as q,LR151_io as io
from tools.LR151_preflight import validate
import tools.audit_LR151 as audit
O='results/LR151/v1';(R/O).mkdir(parents=True,exist_ok=False);cases=[];drivers=[]
for args,ok in [(p.ARGS,True),({},False),({**p.ARGS,'response_length':'short'},False),({**p.ARGS,'open':p.ARGS['open']*2},False)]:
 for f in [p.plan,q.plan]:
  try:f(args)
  except ValueError:assert not ok
  else:assert ok
 cases.append('plan'+str(len(cases)))
saved=io.R,io.verify,audit.R
for mode in ['v1_only','new_version','partial','missing_history','wrong_identity','empty','unsupported','error','denial','tampered_result']:
 root=R/O/('source_free_'+mode)
 for folder in ['literature/notes','data/metadata','results/LR151/v1','logs/storage_resume_2026_10_03']:(root/folder).mkdir(parents=True)
 io.R=root;io.verify=lambda:None;audit.R=root
 try:
  io.write('data/metadata/LR151_preregistration.json',dict(open_arguments=p.ARGS,bindings={}))
  io.write('data/metadata/LR151_code_freeze.json',dict(utc='2020-01-01T00:00:00+00:00',bindings={}))
  io.prepare();s='arXiv:2608.17096\nAuthors: Rozanova and Temerev\nSubmission history\n[v1] 17 August 2026'
  if mode=='new_version':s+='\n[v2] 1 October 2026'
  elif mode=='missing_history':s=s.split('Submission history')[0]
  elif mode=='wrong_identity':s='A different work, wrong identity.'
  elif mode=='empty':s=''
  elif mode=='unsupported':s=None
  elif mode=='error':s='Internal Error: Failed to fetch'
  elif mode=='denial':s='Access Denied'
  value={} if s is None else s;io.write(io.B+'/00_return.json',dict(utc=io.now(),args=p.ARGS,kind='version-record',source_tool='web.run',tool_result=value))
  readable=mode in ['v1_only','new_version','partial','missing_history','wrong_identity','tampered_result'];identity=readable and mode!='wrong_identity';history=identity and mode!='missing_history'
  d=dict(utc=io.now(),readable=readable,shared_stop=p.stop(s),explicit_wrong_identity=mode=='wrong_identity',partial_coverage=mode=='partial',metadata_identity=identity,history_complete=history,original_body_or_code_read=False,anchors=[],versions=[],wrapper=p.tool_text(value)[1])
  if identity:
   for role,lit in [('ID','arXiv:2608.17096'),('AUTHORS','Authors: Rozanova and Temerev')]:d['anchors'].append(dict(role=role,**p.span(s,lit,s.index(lit))))
   if history:
    start=s.index('Submission history');d['anchors'].append(dict(role='HISTORY',**p.span(s,s[start:],start)))
    for n,date in [(1,'17 August 2026')]+([(2,'1 October 2026')] if mode=='new_version' else []):
     line=f'[v{n}] '+date;d['versions'].append(dict(number=n,date_literal=date,line_anchor=p.span(s,line,s.index(line))))
  elif s:d['anchors']=[dict(role='ERROR_OR_OTHER',**p.span(s,s,0))]
  g=p.observation(s,d);assert g==q.observation(s,d);d['gates']=g
  if mode in ['v1_only','new_version']:
   for name in ['bad-span','wrong-number','bool-number','duplicate','changed-date','wrong-author','body-read','bad-identity','gap']:
    z=copy.deepcopy(d)
    if name=='bad-span':z['anchors'][0]['start']+=1
    elif name=='wrong-number':z['versions'][0]['number']=3
    elif name=='bool-number':z['versions'][0]['number']=True
    elif name=='duplicate':z['versions'].append(copy.deepcopy(z['versions'][0]))
    elif name=='changed-date':z['versions'][0]['date_literal']='invented'
    elif name=='wrong-author':z['anchors'][1]['literal']='Other Author'
    elif name=='body-read':z['original_body_or_code_read']=True
    elif name=='bad-identity':z['anchors'][0]['literal']='arXiv:0000.00000'
    else:
     if mode!='new_version':continue
     z['versions']=z['versions'][1:]
    for f in [p.observation,q.observation]:
     try:f(s,z)
     except (AssertionError,ValueError,KeyError,TypeError):pass
     else:raise AssertionError('accepted '+name)
    cases.append(mode+'-'+name)
  if mode=='tampered_result':d['gates']['P3']='READY'
  io.write(io.B+'/observations.json',d)
  if mode=='tampered_result':
   try:io.freeze_evidence()
   except AssertionError:pass
   else:raise AssertionError('promoted result accepted')
   drivers.append(dict(mode=mode,prepare_executed=True,evidence_rejected=True,source_free=True));continue
  io.freeze_evidence()
  for tag in ['LR151_registration_v1','LR151_qualification_v1','LR151_freeze_v1','LR151_prepare_v1','OP_LR151_evidence_freeze_v1']:
   io.write('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(worker_returncode=0,stop_reason=None,storage_events=[]));(root/'logs/storage_resume_2026_10_03'/str(tag+'.log')).write_text('SYNTHETIC\n')
  audit.main();a=io.read(O+'/independent_audit.json');assert a['gates']==q.observation(s,d)
  expected='PRIMARY_WORK_METADATA_ONLY' if mode in ['v1_only','new_version'] else 'UNKNOWN' if mode in ['partial','missing_history'] else 'NOT_READY';assert a['gates']['P1']==expected
  if mode=='v1_only':assert a['gates']['P2']=='NO_NEWER_VERSION_IN_RECORDED_HISTORY'
  elif mode=='new_version':assert a['gates']['P2']=='NEW_VERSION_METADATA_LEAD_ONLY'
  drivers.append(dict(mode=mode,prepare_evidence_final_executed=True,source_free=True))
 finally:io.R,io.verify,audit.R=saved
reg=dict(utc='2026-10-19T00:00:01+00:00');g1=dict(script='tools/register_LR151.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-10-19T00:00:00+00:00',finished_utc='2026-10-19T00:00:02+00:00');g2=dict(script='tools/qualify_LR151.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-10-19T00:00:03+00:00',finished_utc='2026-10-19T00:00:04+00:00')
assert validate(reg,g1,g2);cases.append('prospective-clean')
for name,idx,key,value in [('oldscript',0,'script','old.py'),('qscript',1,'script','old.py'),('failed',0,'worker_returncode',1),('bool',1,'worker_returncode',False),('event',0,'storage_events',[154]),('stop',1,'stop_reason','STOP'),('chronology',1,'started_utc','2026-10-18T00:00:00+00:00'),('naive',0,'started_utc','2026-10-19T00:00:00')]:
 z=copy.deepcopy([g1,g2]);z[idx][key]=value
 try:validate(reg,*z)
 except (AssertionError,ValueError,TypeError,KeyError):pass
 else:raise AssertionError(name)
 cases.append('prospective-'+name)
for path in R.glob('tools/*LR151*.py'):ast.parse(path.read_text())
io.write(O+'/qualification.json',dict(utc=io.now(),status='PASS',case_count=len(cases),cases=cases,actual_driver_cases=drivers,source_free=True,no_network=True,synthetic_metadata_guards_disclosed=True,finite_checks_not_semantic_or_currency_truth=True))
print(json.dumps(dict(status='PASS',checks=len(cases),actual_drivers=len(drivers))))
