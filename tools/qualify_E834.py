"""Synthetic record/schema tests before loading the actual bound observations."""
from pathlib import Path
import sys,copy,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E834_io as io,E834_model as p,E834_reference as q,E834_preflight as gate
O=io.BASE+'/qualification';io.local(O).mkdir(parents=True,exist_ok=False)
b={}
for anchors in p.EVIDENCE:
 for a in anchors:
  o=b.setdefault(a['path'],dict(SYNTHETIC=True))
  if a['kind']=='literal':
   o.update(PDF_page=a['PDF_page'],view_status='COMPLETE');ls=o.setdefault('visible_literals',[])
   while len(ls)<=a['index']:ls.append(dict(role='SYNTHETIC_UNUSED',text='fixture',confidence='HIGH'))
   ls[a['index']]=dict(role=a['role'],text=a['text'],confidence='HIGH')
  else:
   for key in a['keys'][:-1]:o=o.setdefault(key,{})
   o[a['keys'][-1]]=a['value']
v=p.produce(b);assert q.check(v,b)['requirements_checked']==10;checks=['valid-ten-preregistered-statuses']
for i in range(10):
 for key,changed in [('status','DOCUMENTED_SYMBOLIC' if v['rows'][i]['status']!='DOCUMENTED_SYMBOLIC' else 'UNKNOWN_PHYSICAL'),('id','R99'),('explanation','')]:
  x=copy.deepcopy(v);x['rows'][i][key]=changed
  try:q.check(x,b)
  except (AssertionError,ValueError,KeyError,TypeError):pass
  else:raise AssertionError('malformed row accepted')
  checks.append(f'row-{i}-{key}')
for name,mutate in [
 ('missing-row',lambda x:x['rows'].pop()),('duplicate-id',lambda x:x['rows'][1].update(id='R01')),
 ('physical-promotion',lambda x:x.update(physical_forward_readiness='READY')),
 ('inverse-promotion',lambda x:x.update(full_inverse_native_readiness='READY')),
 ('unique-required',lambda x:x.update(historical_unique_encoder_required=True)),
 ('native-claim',lambda x:x.update(language_key_translation_established=True)),
 ('external-review',lambda x:x.update(external_review=True)),
 ('changed-output-text',lambda x:x['rows'][0]['evidence'][0].update(text='CHANGED')),
 ('wrong-output-page',lambda x:x['rows'][0]['evidence'][0].update(PDF_page=24)),
 ('unregistered-evidence',lambda x:x['rows'][0]['evidence'][0].update(path='unregistered.json')),
 ('boolean-observer',lambda x:x.update(semantics_observers=True)),
 ('extra-field',lambda x:x.update(extra=True))]:
 x=copy.deepcopy(v);mutate(x)
 try:q.check(x,b)
 except (AssertionError,ValueError,KeyError,TypeError):pass
 else:raise AssertionError(name)
 checks.append(name)
bad=[];src='results/E822/v1/observations/25_observation.json'
for name in ['MEDIUM','TRUNCATED','wrong-page','wrong-role','changed-source-text','missing-source','changed-null']:
 x=copy.deepcopy(b)
 if name=='MEDIUM':x[src]['visible_literals'][4]['confidence']='MEDIUM'
 elif name=='TRUNCATED':x[src]['view_status']='TRUNCATED'
 elif name=='wrong-page':x[src]['PDF_page']=True
 elif name=='wrong-role':x[src]['visible_literals'][4]['role']='WRONG'
 elif name=='changed-source-text':x[src]['visible_literals'][4]['text']='CHANGED'
 elif name=='missing-source':del x[src]
 else:x['results/E824/v1/observations/instruction_decision.json']['instruction_fields']['WORKED_EXAMPLES']='INVENTED'
 for fun in [lambda:p.produce(x),lambda:q.check(v,x)]:
  try:fun()
  except (AssertionError,ValueError,KeyError,TypeError):pass
  else:raise AssertionError(name)
 bad.append(x);checks.append(name)
reg=dict(utc='2026-10-19T00:00:01+00:00')
rg=dict(script='tools/prepare_E834_registration_v2.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-10-19T00:00:00+00:00',finished_utc='2026-10-19T00:00:02+00:00')
qg=dict(script='tools/qualify_E834.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-10-19T00:00:03+00:00',finished_utc='2026-10-19T00:00:04+00:00')
assert gate.validate(reg,rg,qg);checks.append('clean-prospective-guards')
for name,idx,key,value in [('wrong-registration-script',0,'script','old.py'),('wrong-qualification-script',1,'script','old.py'),('failed',0,'worker_returncode',1),('boolean-return',1,'worker_returncode',False),('event',0,'storage_events',[154]),('stop',1,'stop_reason','STOP'),('reversed',1,'started_utc','2026-10-18T00:00:00+00:00'),('missing-tz',0,'started_utc','2026-10-19T00:00:00')]:
 gs=copy.deepcopy([rg,qg]);gs[idx][key]=value
 try:gate.validate(reg,*gs)
 except (AssertionError,ValueError,KeyError,TypeError):pass
 else:raise AssertionError(name)
 checks.append(name)
processes=[]
for name,code,timeout,rc,timed in [('success','print("ok")',10,0,False),('failure','raise SystemExit(7)',10,7,False),('timeout','import time;time.sleep(30)',.2,None,True)]:
 x=io.owned([io.BUNDLED,'-c',code],O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (rc is None or x['returncode']==rc);processes.append(name)
stages=[]
for name in ['valid','bad-source','tampered-output']:
 stem=O+'/'+name;io.local(stem).mkdir();source=stem+'/source.json';out=stem+'/output.json';report=stem+'/check.json';io.write(source,bad[0] if name=='bad-source' else b)
 x=io.owned([io.BUNDLED,'-X','utf8','tools/E834_producer_child.py',source,out],stem+'/producer',30);io.write(stem+'/producer_supervisor.json',x);assert x['child_ended'] and not x['timeout']
 if name=='bad-source':assert x['returncode']!=0 and not io.local(out).exists();stages.append(name);continue
 assert x['returncode']==0
 if name=='tampered-output':
  z=io.read(out);io.write(stem+'/original_output.json',z);z['physical_forward_readiness']='READY';io.local(out).write_bytes((json.dumps(z,indent=2)+'\n').encode())
 y=io.owned([io.BUNDLED,'-X','utf8','tools/E834_reference_child.py',source,out,report],stem+'/reference',30);io.write(stem+'/reference_supervisor.json',y);assert y['child_ended'] and not y['timeout'] and (y['returncode']==0)==(name=='valid');stages.append(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',check_count=len(checks),checks=checks,real_process_cases=processes,actual_subprocess_stages=stages,known_premises_copied_into_synthetic_fixture=True,no_actual_source_record_body_parsed=True,semantic_truth_not_independently_tested=True))
print(json.dumps(dict(status='PASS',checks=len(checks),real_process_cases=len(processes),actual_subprocess_stages=len(stages))))
