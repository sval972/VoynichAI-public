from tools import E871_io as io
from tools.run_E871 import command
from tools.LR154_verify import process
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['target_payload_reads_imports_requests']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,command(mode,source,out),start['parent_pid'],60,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['no_target_payload_reads_imports_requests'] and type(r['ready'])is bool and (r['value']is not None)==r['ready'];records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=180;assert complete==end['complete'];agree=False;value=None
 if complete:
  agree=records[0]['ready']==records[1]['ready'] and records[0]['value']==records[1]['value']
  if agree:value=records[0]['value']
 good=complete and agree and value is not None;outside=None if not good else sum(r['classification']=='OUTSIDE_ROOT' for p in value['profiles'] for r in p['rows'])
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='PATH_DIAGNOSIS_AGREES' if good else 'NOT_READY',P2='OUTSIDE_LEXICAL_PATHS_PRESENT' if outside else 'NOT_READY_OR_NONE',P3='NO_PAYLOAD_READS_IMPORTS_WEIGHTS_MODEL_IMAGES_NATIVE',producer_reference_agree=agree,prediction_at_least_one_outside=good and outside>0,projection=value,original_records=records,all_owned_children_ended=True)
