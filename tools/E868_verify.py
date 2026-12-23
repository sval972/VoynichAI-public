from tools import E868_io as io,E868_reference as q
from tools.E868_inputs import load_actual,digest
from tools.E868_tooling import load
from tools.run_E868 import command
from tools.LR154_verify import process

def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['new_requests_install_target_imports_weights_model_native']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,command(mode,source,stem+'.json'),start['parent_pid'],30,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['tooling_version']==('26.3' if mode=='producer' else '24.2') and r['no_target_imports_install_request_model_native'] and type(r['ready'])is bool and (r['value']is not None)==r['ready'];records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=120;assert complete==end['complete'];agree=False;value=None
 if complete:
  data=io.read(source)['inputs'] if io.synthetic(out) else load_actual('reference');assert records[1]['inputs_SHA256']==digest(data)
  if records[1]['ready']:assert records[1]['value']==q.inspect(data,load('reference'))
  else:
   try:q.inspect(data,load('reference'))
   except (ValueError,UnicodeError,RecursionError,OverflowError):pass
   else:raise AssertionError('reference refusal not reproduced')
  agree=records[0]['inputs_SHA256']==records[1]['inputs_SHA256'] and records[0]['ready']==records[1]['ready'] and records[0]['value']==records[1]['value']
  if agree:value=records[0]['value']
 good=complete and agree and value is not None and value['closure_complete']
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='DECLARED_TARGET_DEPENDENCY_CLOSURE' if good else 'NOT_READY',P2='METADATA_PLAN_ONLY_NOT_INSTALLED_OR_FULL_RUNTIME_COMPATIBILITY',P3='NO_REQUEST_INSTALL_TARGET_IMPORT_WEIGHTS_MODEL_NATIVE',producer_reference_agree=agree,projection=value,original_records=records,prediction_complete_declared_closure=good,all_owned_children_ended=True)
