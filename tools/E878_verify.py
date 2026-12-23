from pathlib import Path
from tools import E878_io as io
from tools.run_E878 import command
from tools.LR154_verify import process
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['referenced_payload_body_reads_target_imports_model_native']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  launch,s=process(stem,command(mode,source,out),start['parent_pid'],60,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');prefix=io.local(out)/(mode+'_source_cache') if io.synthetic(out) else io.R/'cache/E878'/(mode+'_source_cache');assert launch['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['pid']==s['child_pid'] and r['parent_pid']==start['parent_pid'] and r['SYNTHETIC_SOURCE_FREE_STAGE']==io.synthetic(out) and r['fresh_prefix_before_research_imports'] and r['isolated_no_site_no_bytecode'] and Path(r['source_cache_prefix'])==prefix and prefix.is_dir() and not list(prefix.rglob('*.pyc')) and r['no_target_imports_or_referenced_payload_reads'];records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=180;assert complete==end['complete'];agree=bool(complete and records[0]['value']==records[1]['value'])
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='RETAINED_LEDGER_DIAGNOSIS_AGREES' if agree else 'NOT_READY',P2='RETAINED_METADATA_ONLY_NOT_RUNTIME_CAUSE_OR_FRESH_FILE_CHECK',P3='NO_TARGET_IMPORTS_PAYLOAD_MODEL_IMAGES_NATIVE',independent_analyses_agree=agree,projection=records[0]['value'] if agree else None,original_records=records,all_owned_children_ended=True)
