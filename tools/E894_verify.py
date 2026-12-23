from pathlib import Path
from tools import E894_io as io
from tools.run_E894 import command
from tools.LR154_verify import process
def evaluate(p,q,reg):
 expected=reg['sources'];g=dict(independent_projection_agreement=p['projection']==q['projection'],both_ready=p['ready']is True and q['ready']is True,diagnostics_absent=p['diagnostic']is None and q['diagnostic']is None,source_identities_exact=p['source_identities']==q['source_identities']==expected,zero_denials=not p['denied_audit_attempts'] and not q['denied_audit_attempts'],source_caches_empty=p['source_cache_pyc_count']==q['source_cache_pyc_count']==0,no_queries=bool(p['no_network_target_imports_native_API_or_model'] and q['no_network_target_imports_native_API_or_model']))
 projection=p['projection'];g['named_original_refusal_and_trace_restoration']=projection is not None and len(projection['roles'])==2 and all(r['validator_returned_valid']is False and r['state_valid']is True and r['accepted_F64_returned']is False and r['trace_restored']is True and 1<=len(r['markers'])<=reg['trace_event_cap'] for r in projection['roles'])
 g['original_validator_and_no_execution']=p['original_validator_unmodified']is q['original_validator_unmodified']is True and p['no_target_import_model_or_pixel_decode']is q['no_target_import_model_or_pixel_decode']is True
 return dict(positive=all(g.values()),gates=g,projection=projection)
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['new_requests_weights_model_images_native']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  launch,s=process(stem,command(mode,source,out),start['parent_pid'],60,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');prefix=io.local(out)/(mode+'_source_cache') if io.synthetic(out) else io.R/'cache/E894'/(mode+'_source_cache');assert launch['utc']<=r['execution_start_utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['pid']==s['child_pid'] and r['parent_pid']==start['parent_pid'] and r['SYNTHETIC_SOURCE_FREE_STAGE']==io.synthetic(out) and r['fresh_prefix_before_research_imports'] and r['isolated_no_site_no_bytecode'] and Path(r['source_cache_prefix'])==prefix and prefix.is_dir();records.append(r)
 assert seen==end['children'];complete=bool(complete and len(records)==2 and end['seconds']<=180);assert complete==end['complete'];reg=io.read(source) if source==io.REG else io.read(source)['reg'];evaluation=None if not complete else evaluate(records[0]['value'],records[1]['value'],reg);positive=bool(complete and evaluation and evaluation['positive'])
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='RETAINED_VALIDATOR_FAILURE_MARKERS_AGREE' if positive else 'NOT_READY',P2='NO_RECOGNITION_SCORE_OR_DECISION_DISCLOSURE',P3='NO_MODEL_NATIVE_OR_TRANSLATION_ADMISSION',prediction_independent_failure_markers_agree=positive,prediction_missing_BOS_is_first_failure=None if not evaluation or evaluation['projection']is None else evaluation['projection']['prediction_missing_BOS_is_first_failure'],evaluation=evaluation,producer_record=None if not records else records[0],reference_record=None if len(records)<2 else records[1],all_owned_children_ended=True)
