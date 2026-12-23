from tools import E870_inventory_io as io
from tools.run_E870_inventory import command
from tools.LR154_verify import process

def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['target_imports_environment_mutation']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,command(mode,source,out),start['parent_pid'],300,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['no_target_imports_or_environment_mutation'] and type(r['ready'])is bool and (r['value']is not None)==r['ready'];records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=720;assert complete==end['complete'];agree=False;value=None
 if complete:
  agree=records[0]['ready']==records[1]['ready'] and records[0]['value']==records[1]['value']
  if agree:value=records[0]['value']
 good=complete and agree and value is not None and value['fixed_overlay_match']
 return dict(stage='PREIMPORT_CURRENT_BYTE_INVENTORY',required_processes_complete=complete,producer_reference_agree=agree,inventory_ready=good,value=value,original_record_paths=[out+'/'+m+'.json' for m in seen],all_owned_children_ended=True,no_third_global_payload_hash_replay=True)
