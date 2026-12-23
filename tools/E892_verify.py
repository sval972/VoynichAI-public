from pathlib import Path
from tools import E892_io as io
from tools.run_E892 import command
from tools.LR154_verify import process
from tools.E888_software_reference import verify as software
from tools.E883_adapter_reference import verify as adapter
def evaluate(records,reg,inventory,synthetic=False):
 values=[r['value'] for r in records];sf=[software(p,reg,inventory) for p in values];ad=[adapter(p['adapter'],reg,r['pid'],p['execution_start_utc'],r['utc'],p['stage_ledger'],synthetic) for p,r in zip(values,records)];g=dict(software=all(s['valid'] for s in sf),adapter=all(a['valid'] for a in ad),diagnostics_absent=all(p['diagnostic']is None for p in values),no_weights_model_or_actual_control=all(p['no_weights_model_or_actual_control']is True for p in values));expected={k:reg['font_source'][k] for k in ['bytes','SHA256']};g['font_unchanged_exact']=all(p['font_before']==p['font_after']==expected for p in values)
 try:
  p,q=[r['probe'] for r in values];g['ready']=p['ready']is q['ready']is True;fields=['recipe','cases','heading_layouts','synthetic_layout','synthetic_pixel_SHA256','synthetic_ink_bbox'];g['independent_probes_agree']=all(p[k]==q[k] for k in fields);g['four_heading_layouts']=all(len(v['heading_layouts'])==4 and all(l['exact_heading_reconstruction'] for l in v['heading_layouts']) for v in [p,q]);g['finite_tolerance']=all(type(c[k])in [float,int] and 0<=c[k]<=2e-6 for v in [p,q] for c in v['cases'] for k in ['primary_F64_maxabs','secondary_reference_maxabs']);g['no_control_or_weight_use']=all(v['actual_control_pixels_created']==v['model_weight_reads_or_forwards']==0 for v in [p,q]);g['normalization_parameters_exact']=all(v['recipe']['mean']==reg['primary_mean'] and v['recipe']['std']==reg['primary_std'] for v in [p,q])
 except (KeyError,TypeError,ValueError):g.update(ready=False,independent_probes_agree=False,four_heading_layouts=False,finite_tolerance=False,no_control_or_weight_use=False,normalization_parameters_exact=False)
 try:
  g['explicit_current_progress_and_recipe']=all(v['recipe_observation']==v['probe']['recipe'] and v['progress']==dict(completed_synthetic_cases=len(v['probe']['cases']),completed_heading_layouts=4,synthetic_raster_saved=True) for v in values)
  if not synthetic:
   from tools.E892_reader import safe_recipe
   from tools.E892_patterns import CASES
   g['exact_API_recipe_and_case_names']=all(isinstance(safe_recipe(v['probe']['recipe']),dict) and [c['name'] for c in v['probe']['cases']]==[c[0] for c in CASES] for v in values)
   g['exact_frozen_heading_reconstruction']=all([' '.join(line['text'] for line in l['lines']) for l in v['probe']['heading_layouts']]==io.headings() for v in values)
 except (KeyError,TypeError,ValueError):g['explicit_current_progress_and_recipe']=False
 return dict(positive=all(g.values()),gates=g,software=sf,adapter=ad)
def check(out,source):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');assert start['source']==source and start['source_SHA256']==io.sha(source) and end['all_owned_children_ended'] and end['forward_control_images_native_or_holdout_use']==0;last=start['utc'];seen=[];records=[];complete=True
 for mode in ['producer','reference']:
  stem=out+'/'+mode
  if not io.local(stem+'_launch.json').exists():complete=False;break
  launch,s=process(stem,command(mode,source,out),start['parent_pid'],180,last,end['utc']);last=s['utc'];seen.append(mode)
  if s['returncode']!=0 or s['timeout'] or not io.local(stem+'.json').is_file():complete=False;break
  r=io.read(stem+'.json');prefix=io.local(out)/(mode+'_source_cache') if io.synthetic(out) else io.R/'cache/E892'/(mode+'_source_cache');assert launch['utc']<=r['value']['execution_start_utc']<=r['utc']<=s['utc'] and r['mode']==mode and r['source_SHA256']==io.sha(source) and r['pid']==s['child_pid'] and r['parent_pid']==start['parent_pid'] and r['SYNTHETIC_SOURCE_FREE_STAGE']==io.synthetic(out) and r['fresh_prefix_before_research_imports'] and r['isolated_no_site_no_bytecode'] and Path(r['source_cache_prefix'])==prefix and prefix.is_dir();records.append(r)
 assert seen==end['children'];complete=bool(complete and len(records)==2 and end['seconds']<=420);assert complete==end['complete'];inputs=io.read(source);reg=inputs if source==io.REG else inputs['reg'];inv=io.inventory() if source==io.REG else inputs['software']['inventory'];evaluation=None if not complete else evaluate(records,reg,inv,io.synthetic(out));positive=bool(complete and evaluation and evaluation['positive']);return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='FIXED_ENUM_FONT_LAYOUT_AND_SYNTHETIC_PREPROCESS_AGREE' if positive else 'NOT_READY',P2='NO_KNOWN_SOURCE_RECOGNITION_TEST',P3='NO_NATIVE_OR_TRANSLATION_ADMISSION',prediction_fixed_layout_and_synthetic_preprocess_agree=positive,evaluation=evaluation,producer_record=None if not records else records[0],reference_record=None if len(records)<2 else records[1],all_owned_children_ended=True)
