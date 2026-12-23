import json
from tools.E865_reader import record
def safe_recipe(p):
 if p is None:return None
 try:
  assert set(p)=={'stages','resize','crop','RGB_function','mean','std','normalize_inplace'} and p['stages']==['Resize','CenterCrop','function','ToTensor','Normalize'] and p['crop']==[224,224] and p['RGB_function']==['open_clip.transform','_convert_to_rgb'] and p['mean']==[.48145466,.4578275,.40821073] and p['std']==[.26862954,.26130258,.27577711] and p['normalize_inplace']is False
  r=p['resize'];assert set(r)=={'size','interpolation','interpolation_enum','max_size','antialias'} and type(r['size'])is int and r['size']==224 and r['interpolation']=='bicubic' and r['interpolation_enum']==dict(module='torchvision.transforms.functional',type='InterpolationMode',name='BICUBIC',value='bicubic') and r['max_size']is None and type(r['antialias'])in [bool,type(None)]
 except (AssertionError,KeyError,TypeError):return 'UNKNOWN_OMITTED'
 return p
def safe_progress(p):
 if not isinstance(p,dict):return None
 return {k:p[k] if type(p.get(k))is int and 0<=p[k]<=100 else 'UNKNOWN_OMITTED' for k in ['completed_synthetic_cases','completed_heading_layouts']}|{'synthetic_raster_saved':p.get('synthetic_raster_saved')if type(p.get('synthetic_raster_saved'))is bool else 'UNKNOWN_OMITTED'}
def safe_diagnostic(d):
 if d is None:return None
 return dict(type=d.get('type')if d.get('type')in ['ImportError','OSError','RuntimeError','ValueError','AssertionError','TypeError','AttributeError','KeyError','MemoryError']else'UNKNOWN_OMITTED',stage=d.get('stage')if d.get('stage')in ['FONT_IDENTITY','FIXED_FONT_AND_TRANSFORM','RECIPE_OBSERVATION','SYNTHETIC_PROBES_AND_HEADING_METRICS','FONT_POST_IDENTITY','METADATA']else'IMPORT_OR_UNKNOWN_OMITTED',code='FIXED_FONT_OR_PREPROCESS_REFUSED'if d.get('code')=='FIXED_FONT_OR_PREPROCESS_REFUSED'else'UNKNOWN_OMITTED')
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','prediction_fixed_layout_and_synthetic_preprocess_agree']};e=a.get('evaluation');v['gates']=None if e is None else e['gates'];v['software_gates']=None if e is None else [r['gates'] for r in e['software']];v['adapter_valid']=None if e is None else [r['valid'] for r in e['adapter']];v['probes']=[]
 for mode in ['producer','reference']:
  row=a.get(mode+'_record');p=None if row is None else row['value']['probe']
  if row is not None:
   value=row['value'];v.setdefault('progress',[]).append(dict(role=mode,progress=safe_progress(value.get('progress')),recipe_observation=safe_recipe(value.get('recipe_observation')),diagnostic=safe_diagnostic(value.get('diagnostic'))))
  if p is not None:v['probes'].append(dict(role=mode,recipe=safe_recipe(p['recipe']),case_count=len(p['cases']),primary_maxabs=max(c['primary_F64_maxabs'] for c in p['cases']),secondary_maxabs=max(c['secondary_reference_maxabs'] for c in p['cases']),heading_line_counts=[len(l['lines']) for l in p['heading_layouts']],heading_widths=[[r['width'] for r in l['lines']] for l in p['heading_layouts']],synthetic_pixel_SHA256=p['synthetic_pixel_SHA256'],synthetic_ink_bbox=p['synthetic_ink_bbox'],actual_control_pixels_created=p['actual_control_pixels_created']))
 v['limits']='Synthetic preprocessing and fixed-font layout only. Shared Pillow/FreeType/bicubic/software/OS, not independent decoder or resampler proof. No actual control raster, weight read, model construction/forward, real prompt encoding, native or holdout. Font semantics/coverage/terms/safety and general numerical correctness unproven. Four public same-book images remain exposed/nonpristine; no recognition, language, key or translation.';s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>10000:raise ValueError('E892 SUMMARY CAP')
 return s
