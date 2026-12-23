from pathlib import Path
import json,hashlib
from tools import E879_io as io
from tools.run_E879 import command
from tools.LR154_verify import process
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['target_imports_model_native']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  launch,s=process(stem,command(mode,source,out),start['parent_pid'],60,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');prefix=io.local(out)/(mode+'_source_cache') if io.synthetic(out) else io.R/'cache/E879'/(mode+'_source_cache');assert launch['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['pid']==s['child_pid'] and r['parent_pid']==start['parent_pid'] and r['SYNTHETIC_SOURCE_FREE_STAGE']==io.synthetic(out) and r['fresh_prefix_before_research_imports'] and r['isolated_no_site_no_bytecode'] and Path(r['source_cache_prefix'])==prefix and prefix.is_dir() and not list(prefix.rglob('*.pyc')) and r['no_target_imports_model_images_native'];records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=180;assert complete==end['complete'];agree=False;projection=None
 if complete:
  p,q=[r['value'] for r in records];data=io.read(source)['data'] if io.synthetic(source) else io.read(io.REG);rows=p['rows'];agree=bool(p['ready'] and q['ready'] and p['diagnostic']is None and q['diagnostic']is None and rows==q['rows'] and p['source_bytes']==q['source_bytes']==sum(r['bytes'] for r in rows) and len(rows)==data['exact_file_count'] and [r['path'] for r in rows]==data['exact_source_paths'])
  if agree:
   canonical=[{k:r[k] for k in ['path','bytes','SHA256']} for r in rows];digest=hashlib.sha256(json.dumps(canonical,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest();projection=dict(files=rows,file_count=len(rows),source_bytes=p['source_bytes'],canonical_current_index_SHA256=digest,new_current_identities_not_historical_E877_bytes=True)
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='EXACT_CURRENT_52_PATH_IDENTITIES_AND_COPIES_AGREE' if agree else 'NOT_READY',P2='CURRENT_SELECTED_BYTES_ONLY_NOT_PUBLISHER_OWNER_OR_RUNTIME_READY',P3='NO_TARGET_IMPORTS_MODEL_IMAGES_NATIVE',prediction_complete_52_current_identities_and_copies_agree=agree,projection=projection,original_records=records,all_owned_children_ended=True)
