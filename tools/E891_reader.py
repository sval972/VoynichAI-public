import json
from tools.E865_reader import record
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','prediction_independent_failure_metadata_agrees','prediction_exact_stage_types','evaluation']};v['limits']='Two retained E890 receipt JSON editions only. Selected derived failure type/stage/font identities, not exact failing line/root cause, unreturned intermediate raster extent, source code or recognition. No rerun/font parsing/API/library import/image decode/model/native/holdout; E890 original NOT_READY unchanged. Shared retained evidence/OS/JSON/hash primitives limit independence; no translation.';s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if len(s)>6000 or not s.isascii():raise ValueError('E891 SUMMARY CAP')
 return s
