from pathlib import Path
from tools import E888_io as io
from tools.run_E888 import command
from tools.LR154_verify import process
from tools.E888_state_reference import verify as verify_state
from tools.E888_software_reference import verify as verify_software
from tools.E883_adapter_reference import verify as verify_adapter
def evaluate(records,reg,inventory,qualification=False):
 checks=[];cache={}
 for receipt in records:
  value=receipt['value'];state=verify_state(value,reg,qualification);software=verify_software(value,reg,inventory,cache);adapter=verify_adapter(value['adapter'],reg,receipt['pid'],value['execution_start_utc'],receipt['utc'],value['stage_ledger'],synthetic=qualification);checks.append(dict(state=state,software=software,adapter=adapter))
 p,q=[r['value'] for r in records];keys=['root_type','model_type','module_class_histogram','module_class_histogram_SHA256','weight_before','weight_after'];same=all(p[k]==q[k] for k in keys) and p['state']==q['state'];gates=dict(independent_complete_state_and_model_agreement=same,both_state_receipts_valid=all(c['state']['valid'] for c in checks),both_software_checks_valid=all(c['software']['valid'] for c in checks),both_adapter_receipts_valid=all(c['adapter']['valid'] for c in checks),no_forward_or_adaptation=all(r['value']['no_forward']is True and r['value']['unsafe_allowlist_or_parameter_adaptation']is False for r in records))
 return dict(positive=all(gates.values()),gates=gates,worker_checks=checks,expected_counts_are_registered_hypotheses=True,shared_deserializer_model_OS_backend_limits=True)
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['forward_control_images_native_or_holdout_use']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  launch,s=process(stem,command(mode,source,out),start['parent_pid'],360,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');prefix=io.local(out)/(mode+'_source_cache') if io.synthetic(out) else io.R/'cache/E888'/(mode+'_source_cache');assert launch['utc']<=r['value']['execution_start_utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['pid']==s['child_pid'] and r['parent_pid']==start['parent_pid'] and r['SYNTHETIC_SOURCE_FREE_STAGE']==io.synthetic(out) and r['fresh_prefix_before_research_imports'] and r['isolated_no_site_no_bytecode'] and Path(r['source_cache_prefix'])==prefix and prefix.is_dir();records.append(r)
 assert seen==end['children'];complete=bool(complete and len(records)==2 and end['seconds']<=900);assert complete==end['complete'];evaluation=None
 if complete:
  if io.synthetic(source):inputs=io.read(source);reg=inputs['reg'];inventory=inputs['inventory']
  else:reg=io.read(io.REG);inventory=io.inventory()
  evaluation=evaluate(records,reg,inventory,io.synthetic(source));w=reg['weight_source']
  try:fresh=io.identity(io.local(w['path']),w['source_byte_cap'])
  except (OSError,ValueError,AssertionError):fresh=None
  evaluation['fresh_weight_identity']=fresh;evaluation['gates']['fresh_weight_source_identity']=fresh=={k:w[k] for k in ['bytes','SHA256']};evaluation['positive']=all(evaluation['gates'].values())
 positive=bool(complete and evaluation and evaluation['positive']);return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='RESTRICTED_CPU_LOAD_AND_STRICT_ARCHITECTURE_STATE_AGREE' if positive else 'NOT_READY',P2='NO_FORWARD_OR_MODEL_NUMERICAL_OR_RECOGNITION_VALIDATION',P3='NO_CONTROL_NATIVE_OR_HOLDOUT_ADMISSION',prediction_restricted_load_and_strict_state_agree=positive,evaluation=evaluation,producer_record=None if not records else records[0],reference_record=None if len(records)<2 else records[1],all_owned_children_ended=True)
