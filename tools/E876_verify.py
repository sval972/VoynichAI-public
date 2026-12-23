from pathlib import Path
from tools import E876_io as io,E876_null_reference as query_ref
from tools.run_E876 import command
from tools.LR154_verify import process
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['target_imports_network_weights_model_images_native']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,command(mode,source,out),start['parent_pid'],30,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');prefix=io.local(out)/(mode+'_source_cache') if io.synthetic(out) else io.R/'cache/E876'/(mode+'_source_cache');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['pid']==s['child_pid'] and r['parent_pid']==start['parent_pid'] and r['SYNTHETIC_SOURCE_FREE_STAGE']==io.synthetic(out) and r['no_target_imports'] and Path(r['fresh_source_cache_prefix'])==prefix and prefix.is_dir() and r['source_cache_pyc_count']==0;records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=90;assert complete==end['complete'];data=io.inputs(source);agree=False;version=None;null_ready=False
 for r in records:
  query=r['value']['query']
  if query is not None:
   expected=out+'/'+r['mode']+'_query_utf16.bin';assert query['raw_path']==expected;raw=io.local(expected).read_bytes();assert {k:v for k,v in query.items() if k!='raw_path'}==query_ref.classify(raw,query['return_chars'],query['last_error'],data['query_WCHAR_cap'])
 if complete:
  p,q=[r['value'] for r in records];agree=p['version']==q['version'] and p['version']is not None
  if agree:version=p['version']
  replyp,replyq=p['query'],q['query'];probe=q['probe'];null_ready=bool(replyp is not None and replyq is not None and replyp['mapping_exact'] and replyq['mapping_exact'] and replyp['targets']==replyq['targets']==[data['expected_NT_mapping']] and probe is not None and probe['open_attempted'] and probe['handle_valid'] and type(probe['filetype'])is int and probe['filetype']==2 and probe['write_attempted'] and probe['write_ok']is True and type(probe['bytes_written'])is int and probe['bytes_written']==19 and probe['close_attempted'] and probe['close_ok']is True and probe['ready'] and q['probe_error']is None)
 version_ready=complete and agree and version is not None and version['ready'];different=version_ready and version['sole_literal']!=data['metadata_release']
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='STATIC_VERSION_LITERAL_AGREES' if version_ready else 'NOT_READY',P2='SPECIFIC_NUL_MAPPING_CHARACTER_SINK_VERIFIED' if complete and null_ready else 'NOT_READY',P3='NO_TARGET_IMPORTS_MODEL_WEIGHTS_IMAGES_NATIVE',producer_reference_static_agree=agree,version_projection=version,metadata_release=data['metadata_release'],prediction_literal_different=different,prediction_NUL_character_sink=complete and null_ready,original_records=records,all_owned_children_ended=True,original_E875_runtime_value_still_UNKNOWN_not_proven=True)
