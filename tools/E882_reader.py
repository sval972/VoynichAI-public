import json
from tools.E865_reader import record
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','prediction_bounded_data_and_interpreter_agreement','gates','projection']}
 if a['projection']is None:v['unagreed_or_refused_observations']=[dict(mode=r['mode'],value=r['value'],denied=r['denied_audit_attempts']) for r in a['original_records']]
 v['limits']='Two current built-in API observations, shared Python/kernel/backend/hardware, not independent OS backends, canonical Windows release, WMI equivalence, historical E877/E880 values, complete machine identity or runtime/model readiness. Compatibility sequence and platform_version remain separate; unknown/missing fields not defaulted. No WMI/shell/source-helper/adapter/target-package/model/image/manuscript operations; old denials/unknowns/gates/holdouts and14originalP0partials unchanged.';s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>8000:raise ValueError('E882 API data summary cap')
 return s
