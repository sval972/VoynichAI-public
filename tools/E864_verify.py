from tools import E864_io as io,E864_reference as q
from tools.run_E864 import command
from tools.LR154_verify import process

def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_sha256']==io.sha(source) and end['all_owned_children_ended'] and end['request_package_bytes_install_model_native']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,command(mode,source,stem+'.json'),start['parent_pid'],30,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_sha256']==io.sha(source) and r['source_bytes']==io.local(source).stat().st_size and type(r['ready'])is bool and (r['value']is not None)==r['ready'] and r['no_request_package_bytes_install_model_or_native'] and r['tooling_packaging_import_allowed_producer_only']==(mode=='producer');records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=120;assert end['complete']==complete;value=None;agree=False
 if complete:
  if records[1]['ready']:assert records[1]['value']==q.inspect(io.local(source).read_bytes())
  else:
   try:q.inspect(io.local(source).read_bytes())
   except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):pass
   else:raise AssertionError('reference refusal not reproduced')
  agree=records[0]['ready']==records[1]['ready'] and records[0]['value']==records[1]['value']
  if agree and records[0]['ready']:value=records[0]['value']
 candidates=value is not None and value['qualified_count']>0;unique=candidates and value['unique_best']
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='STANDARD_TARGET_TAG_CANDIDATES' if candidates else 'NOT_READY',P2='UNIQUE_BEST_DESCRIPTOR_EXPLORATORY' if unique else 'NOT_READY',P3='NO_REQUEST_PACKAGE_BYTES_INSTALL_RUNTIME_MODEL_OR_NATIVE',producer_reference_agree=agree,projection=value,original_records=records,all_owned_children_ended=True)
