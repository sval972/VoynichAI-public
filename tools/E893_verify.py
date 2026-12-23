from pathlib import Path
from tools import E893_io as io
from tools.run_E893 import command
from tools.LR154_verify import process
from tools.E893_check import worker
from tools.E893_scores import maxabs
from tools.E888_software_reference import verify as software
from tools.E883_adapter_reference import verify as adapter
def evaluate(records,reg,inventory,out,synthetic=False):
 values=[r['value']for r in records];sf=[software(v,reg,inventory)for v in values];ad=[adapter(v['adapter'],reg,r['pid'],v['execution_start_utc'],r['utc'],v['stage_ledger'],synthetic)for v,r in zip(values,records)];checks=[worker(v,reg,out,mode,synthetic)for v,mode in zip(values,['producer','reference'])];g=dict(software=all(s['valid']for s in sf),adapter=all(a['valid']for a in ad),complete_control_receipts=all(c['valid']for c in checks),diagnostics_absent=all(v['diagnostic']is None for v in values));errors=None
 if g['complete_control_receipts']:
  p,q=checks;errors=dict(image_embeddings=maxabs(p['image_values'],q['image_values']),text_embeddings=maxabs(p['text_values'],q['text_values']),F64_scores=maxabs([r['scores']for r in p['F64']['rows']],[r['scores']for r in q['F64']['rows']]));g.update(crossworker_embeddings=errors['image_embeddings']<=reg['crossworker_embedding_tolerance']and errors['text_embeddings']<=reg['crossworker_embedding_tolerance'],crossworker_scores=errors['F64_scores']<=reg['cosine_tolerance'],independent_controls_and_tensors=p['controls_signature']==q['controls_signature']and p['tensor_signature']==q['tensor_signature'],independent_tokens=p['token_signature']==q['token_signature'])
 else:g.update(crossworker_embeddings=False,crossworker_scores=False,independent_controls_and_tensors=False,independent_tokens=False)
 technical=all(g.values());primary=None if not technical else all(c['primary_pass']for c in checks)
 for c in checks:c.pop('image_values',None);c.pop('text_values',None)
 return dict(technical_ready=technical,primary_pass=primary,gates=g,crossworker_maxabs=errors,worker_checks=checks,software=sf,adapter=ad,shared_model_software_backend_OS_source_limits=True)
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['native_or_holdout_use']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  launch,s=process(stem,command(mode,source,out),start['parent_pid'],600,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout']or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');prefix=io.local(out)/(mode+'_source_cache')if io.synthetic(out)else io.R/'cache/E893'/(mode+'_source_cache');assert launch['utc']<=r['value']['execution_start_utc']<=r['utc']<=s['utc']and r['mode']==mode and r['source_SHA256']==io.sha(source)and r['pid']==s['child_pid']and r['parent_pid']==start['parent_pid']and r['SYNTHETIC_SOURCE_FREE_STAGE']==io.synthetic(out)and r['fresh_prefix_before_research_imports']and r['isolated_no_site_no_bytecode']and Path(r['source_cache_prefix'])==prefix and prefix.is_dir();records.append(r)
 assert seen==end['children'];complete=bool(complete and len(records)==2 and end['seconds']<=1320);assert complete==end['complete'];inputs=io.read(source);reg=inputs if source==io.REG else inputs['reg'];inventory=io.inventory()if source==io.REG else inputs['model']['inventory'];evaluation=None if not complete else evaluate(records,reg,inventory,out,io.synthetic(out));technical=bool(complete and evaluation and evaluation['technical_ready']);prediction=None if not technical else evaluation['primary_pass'];return dict(P0='PASS_SCOPED_PROVENANCE'if complete else'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1=('PRIMARY_PASS'if prediction else'PRIMARY_FAIL')if technical else'NOT_READY',P2='DIAGNOSTICS_ONLY_NO_RESCUE',P3='NO_NATIVE_PLANT_LANGUAGE_OR_TRANSLATION_ADMISSION',prediction_RAW4_MASKED4_all_unique_correct=prediction,technical_ready=technical,evaluation=evaluation,producer_record=None if not records else records[0],reference_record=None if len(records)<2 else records[1],all_owned_children_ended=True)
