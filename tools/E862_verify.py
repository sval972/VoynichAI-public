from tools import E862_io as io,E862_reference as q
from tools.LR154_verify import process

def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_sha256']==io.sha(source) and end['all_owned_children_ended'] and end['package_execution_install_network_weights_model_native']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode,exe in [('producer',io.WORKER),('reference',io.BUNDLED)]:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,[exe,'-X','utf8','tools/E862_worker.py',mode,source,stem+'.json'],start['parent_pid'],30,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_sha256']==io.sha(source) and r['source_bytes']==io.local(source).stat().st_size and type(r['ready'])is bool and (r['value']is not None)==r['ready'] and r['no_request_alternative_selection_package_runtime_model_or_native'];records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=120;assert end['complete']==complete;value=None;agree=False
 if complete:
  prior=io.read(source+'.prior.json') if io.synthetic(source) else io.read('results/LR162/v1/independent_audit.json')['analyses'][4]['projection']
  if records[1]['ready']:assert records[1]['value']==q.inspect(io.local(source).read_bytes(),prior)
  else:
   try:q.inspect(io.local(source).read_bytes(),prior)
   except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):pass
   else:raise AssertionError('reference refusal not reproduced')
  agree=records[0]['ready']==records[1]['ready'] and records[0]['value']==records[1]['value']
  if agree and records[0]['ready']:value=records[0]['value']
 ready=value is not None and value['cause_identified']
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='FIXED_SELECTION_CAUSE_IDENTIFIED' if ready else 'NOT_READY',P2='ORIGINAL_LR162_NEGATIVE_UNCHANGED_NO_ALTERNATIVE_SELECTION',P3='NO_REQUEST_PACKAGE_RUNTIME_MODEL_OR_NATIVE_ADMISSION',producer_reference_agree=agree,projection=value,original_records=records,all_owned_children_ended=True)
