from pathlib import Path
from tools import E877_io as io
from tools.run_E877 import command
from tools.LR154_verify import process
from tools.E877_admission import evaluate
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['real_weights_model_images_native']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode,cap in [('producer',180),('reference',90)]:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  l,s=process(stem,command(mode,source,out),start['parent_pid'],cap,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');prefix=io.local(out)/(mode+'_source_cache') if io.synthetic(out) else io.R/'cache/E877'/(mode+'_source_cache');assert l['utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['pid']==s['child_pid'] and r['parent_pid']==start['parent_pid'] and r['SYNTHETIC_SOURCE_FREE_STAGE']==io.synthetic(out) and r['fresh_prefix_before_research_imports'] and r['isolated_no_site_no_bytecode'] and Path(r['source_cache_prefix'])==prefix and prefix.is_dir();records.append(r)
 assert seen==end['children'];complete=complete and len(records)==2 and end['seconds']<=420;assert complete==end['complete'];evaluation=None
 if complete:
  if io.synthetic(source):inputs=io.read(source)['inputs'];reg=inputs['reg'];inventory=inputs['inventory']
  else:reg=io.read(io.REG);inventory=io.inventory()
  assert records[0]['value']['source_cache_prefix']==records[0]['source_cache_prefix'];evaluation=evaluate(records[0]['value'],records[1]['value'],reg,inventory)
 positive=complete and evaluation is not None and evaluation['positive']
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='PINNED_IMPORTS_ASCII_TOKENIZER_AND_SYNTHETIC_SERIALIZATION_PASS' if positive else 'NOT_READY',P2='SELECTED_RUNTIME_PROBES_ONLY_NOT_FULL_MODEL_READY',P3='NO_REAL_WEIGHTS_MODEL_SOURCE_IMAGES_OR_NATIVE',prediction_all_gates_pass=positive,evaluation=evaluation,producer_record=None if not records else records[0],reference_record=None if len(records)<2 else records[1],all_owned_children_ended=True,original_record_paths=[out+'/'+m+'.json' for m in seen],no_third_global_payload_hash_replay=True)
