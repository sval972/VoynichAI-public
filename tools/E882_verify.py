from pathlib import Path
import hashlib,json
from tools import E882_io as io
from tools.run_E882 import command
from tools.LR154_verify import process
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['target_packages_model_manuscript']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  launch,s=process(stem,command(mode,source,out),start['parent_pid'],30,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');prefix=io.local(out)/(mode+'_source_cache') if io.synthetic(out) else io.R/'cache/E882'/(mode+'_source_cache');assert launch['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['pid']==s['child_pid'] and r['parent_pid']==start['parent_pid'] and r['SYNTHETIC_SOURCE_FREE_STAGE']==io.synthetic(out) and r['fresh_prefix_before_research_imports'] and r['isolated_no_site_no_bytecode'] and Path(r['source_cache_prefix'])==prefix and prefix.is_dir() and r['no_target_packages_model_images_manuscript'];records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=90;assert complete==end['complete'];projection=None;agree=False;gates=None
 if complete:
  p,q=[r['value'] for r in records];gates=dict(both_valid=p['ready'] and q['ready'] and p['diagnostic']is None and q['diagnostic']is None,exact_one_query_each=p['query_calls']==q['query_calls']==1,normalized_observations_agree=p['observation']==q['observation'],zero_denied_audit=not any(r['denied_audit_attempts'] for r in records),source_cache_empty=all(r['source_cache_pyc_count']==0 for r in records));agree=all(gates.values())
  if agree:projection=dict(observation=p['observation'],observation_SHA256=hashlib.sha256(json.dumps(p['observation'],sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest(),result_object_types=[p['result_object_type'],q['result_object_type']],query_calls_each=1)
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='BOUNDED_BUILTIN_VERSION_OBSERVATIONS_AGREE' if agree else 'NOT_READY',P2='CURRENT_API_DATA_ONLY_NOT_CANONICAL_VERSION_OR_RUNTIME_READY',P3='NO_PROCESS_TARGET_PACKAGES_MODEL_IMAGES_MANUSCRIPT',prediction_bounded_data_and_interpreter_agreement=agree,gates=gates,projection=projection,original_records=records,all_owned_children_ended=True)
