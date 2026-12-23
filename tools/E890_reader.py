import json
from tools.E865_reader import record
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','prediction_fixed_layout_and_synthetic_preprocess_agree']};e=a.get('evaluation');v['gates']=None if e is None else e['gates'];v['software_gates']=None if e is None else [r['gates'] for r in e['software']];v['adapter_valid']=None if e is None else [r['valid'] for r in e['adapter']];v['probes']=[]
 for mode in ['producer','reference']:
  row=a.get(mode+'_record');p=None if row is None else row['value']['probe']
  if p is not None:v['probes'].append(dict(role=mode,recipe=p['recipe'],case_count=len(p['cases']),primary_maxabs=max(c['primary_F64_maxabs'] for c in p['cases']),secondary_maxabs=max(c['secondary_reference_maxabs'] for c in p['cases']),heading_line_counts=[len(l['lines']) for l in p['heading_layouts']],heading_widths=[[r['width'] for r in l['lines']] for l in p['heading_layouts']],synthetic_pixel_SHA256=p['synthetic_pixel_SHA256'],synthetic_ink_bbox=p['synthetic_ink_bbox'],actual_control_pixels_created=p['actual_control_pixels_created']))
 v['limits']='Synthetic preprocessing and fixed-font layout only. Shared Pillow/FreeType/bicubic/software/OS, not independent decoder or resampler proof. No actual control raster, weight read, model construction/forward, real prompt encoding, native or holdout. Font semantics/coverage/terms/safety and general numerical correctness unproven. Four public same-book images remain exposed/nonpristine; no recognition, language, key or translation.';s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>10000:raise ValueError('E890 SUMMARY CAP')
 return s
