from pathlib import Path
from tools import E886_io as io
from tools.run_E886 import command
from tools.LR154_verify import process
def evaluate(p,q,reg):
 expected=reg['sources'];g=dict(independent_projection_agreement=p['projection']==q['projection'],both_ready=p['ready']is True and q['ready']is True,diagnostics_absent=p['diagnostic']is None and q['diagnostic']is None,source_identities_exact=p['source_identities']==q['source_identities']==expected,zero_denials=not p['denied_audit_attempts'] and not q['denied_audit_attempts'],source_caches_empty=p['source_cache_pyc_count']==q['source_cache_pyc_count']==0,no_queries=bool(p['no_network_requests_target_imports_or_API_queries'] and q['no_network_requests_target_imports_or_API_queries']))
 projection=p['projection'];g['explicit_named_failed_predicate']=projection is not None and projection['retained_reason']==projection['reconstructed_reason'] and projection['retained_reason']in reg['raw_reason_allowlist'] and projection['at_least_one_failed_predicate']is True and any(v is False for v in projection['criteria'].values())
 return dict(positive=all(g.values()),gates=g,projection=projection)
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['new_requests_weights_model_images_native']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  launch,s=process(stem,command(mode,source,out),start['parent_pid'],60,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');prefix=io.local(out)/(mode+'_source_cache') if io.synthetic(out) else io.R/'cache/E886'/(mode+'_source_cache');assert launch['utc']<=r['execution_start_utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['pid']==s['child_pid'] and r['parent_pid']==start['parent_pid'] and r['SYNTHETIC_SOURCE_FREE_STAGE']==io.synthetic(out) and r['fresh_prefix_before_research_imports'] and r['isolated_no_site_no_bytecode'] and Path(r['source_cache_prefix'])==prefix and prefix.is_dir();records.append(r)
 assert seen==end['children'];complete=bool(complete and len(records)==2 and end['seconds']<=180);assert complete==end['complete'];reg=io.read(source) if source==io.REG else io.read(source)['reg'];evaluation=None if not complete else evaluate(records[0]['value'],records[1]['value'],reg);positive=bool(complete and evaluation and evaluation['positive'])
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='RETAINED_REDIRECT_REFUSAL_DIAGNOSIS_AGREES' if positive else 'NOT_READY',P2='RETAINED_METADATA_ONLY_NO_HOST_OR_ACQUISITION_ADMISSION',P3='NO_WEIGHTS_DESERIALIZATION_MODEL_CONTROL_NATIVE_OR_HOLDOUT_USE',prediction_independent_named_refusal_agrees=positive,evaluation=evaluation,producer_record=None if not records else records[0],reference_record=None if len(records)<2 else records[1],all_owned_children_ended=True)
