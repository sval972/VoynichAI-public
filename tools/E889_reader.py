import json
from tools.E865_reader import record
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','prediction_current_font_and_copy_identities_agree','evaluation']};v['workers']=[]
 for mode in ['producer','reference']:
  r=a[mode+'_record']
  if r is None:continue
  p=r['value'];v['workers'].append(dict(role=mode,ready=p['ready'],diagnostic=p['diagnostic'] if p['diagnostic'] in [None,'FIXED_SOURCE_OR_EXCLUSIVE_COPY_REFUSED','FIXED_SOURCE_OR_CURRENT_COPY_IDENTITY_REFUSED'] else 'UNKNOWN_OMITTED',audit_denials=len(p['denied_audit_attempts']),source_cache_pyc_count=p['source_cache_pyc_count'],no_font_parse_or_glyphs=p['no_font_parse_or_glyphs']))
 v['limits']='Current exact font-file bytes only, filename not family/version/coverage/terms/publisher/safety proof. No font semantic parsing, cmap/glyph/metrics/layout/raster/prompt/control/model/native/holdout use. Shared OS/filesystem/hash primitives and same source limit independence; raw copy local ignored/hashbound, not Git-clone availability. Prior E679embedded-font failures closed/different scope; no first-use/pristine/absence claim. No full systempaths/sourcecontents/code/headers/query values in this view.';s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>6000:raise ValueError('E889 summary cap')
 return s
