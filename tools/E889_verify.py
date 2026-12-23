from pathlib import Path
from tools import E889_io as io
from tools.run_E889 import command
from tools.LR154_verify import process
def evaluate(p,q,reg):
 expected={k:reg['font_source'][k] for k in ['bytes','SHA256']};gates=dict(producer_ready=p['ready']is True,reference_ready=q['ready']is True,diagnostics_absent=p['diagnostic']is None and q['diagnostic']is None,zero_denials=not p['denied_audit_attempts'] and not q['denied_audit_attempts'],source_caches_empty=p['source_cache_pyc_count']==q['source_cache_pyc_count']==0,no_font_or_model_use=p['no_font_parse_or_glyphs']is q['no_font_parse_or_glyphs']is True)
 try:
  gates['source_before_after_and_reference_exact']=p['source_before']==p['source_after'] and all({k:r[k] for k in expected}==expected for r in [p['source_before'],p['source_after'],q['source']]);c=p['copy'];gates['exclusive_copy_complete_exact']=p['copy_path']==reg['raw_copy'] and c['path']==reg['raw_copy'] and c['complete']is True and c['eof_seen']is True and c['termination']=='eof' and c['declared_length_matches']is True and c['exception']is None and c['automatic_retry']is False and c['retained_bytes']==expected['bytes'] and c['sha256']==expected['SHA256'] and {k:q['copy'][k] for k in expected}==expected;fresh=io.identity(io.local(reg['raw_copy']),reg['source_byte_cap']);gates['fresh_local_copy_identity']=fresh==expected
 except (KeyError,TypeError,OSError,ValueError,AssertionError):gates.update(source_before_after_and_reference_exact=False,exclusive_copy_complete_exact=False,fresh_local_copy_identity=False)
 return dict(positive=all(gates.values()),gates=gates,expected_identity=expected)
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['font_parse_glyphs_images_models_native_or_holdouts']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  launch,s=process(stem,command(mode,source,out),start['parent_pid'],60,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');prefix=io.local(out)/(mode+'_source_cache') if io.synthetic(out) else io.R/'cache/E889'/(mode+'_source_cache');assert launch['utc']<=r['execution_start_utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['pid']==s['child_pid'] and r['parent_pid']==start['parent_pid'] and r['SYNTHETIC_SOURCE_FREE_STAGE']==io.synthetic(out) and r['fresh_prefix_before_research_imports'] and r['isolated_no_site_no_bytecode'] and Path(r['source_cache_prefix'])==prefix and prefix.is_dir();records.append(r)
 assert seen==end['children'];complete=bool(complete and len(records)==2 and end['seconds']<=180);assert complete==end['complete'];reg=io.read(source) if source==io.REG else io.read(source)['reg'];evaluation=None if not complete else evaluate(records[0]['value'],records[1]['value'],reg);positive=bool(complete and evaluation and evaluation['positive']);return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='EXACT_CURRENT_FONT_BYTES_AND_LOCAL_COPY_AGREE' if positive else 'NOT_READY',P2='FONT_SEMANTICS_GLYPHS_AND_LAYOUT_UNTESTED',P3='NO_CONTROL_MODEL_NATIVE_OR_HOLDOUT_ADMISSION',prediction_current_font_and_copy_identities_agree=positive,evaluation=evaluation,producer_record=None if not records else records[0],reference_record=None if len(records)<2 else records[1],all_owned_children_ended=True)
