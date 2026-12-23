import json
from tools.E865_reader import record
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','independent_analyses_agree']};p=a['projection']
 if p is not None:v['diagnosis']={k:p[k] for k in ['selected_rows','distinct_casefolded_path_strings','row_category_counts','failed_rows','distinct_failed_path_strings','failure_groups','denials','prediction_absent','prediction_denied_provenance_unknown','referenced_payload_stat_resolve_readlink_body_reads','new_target_imports_or_process_exceptions']}
 v['limits']='Retained metadata only. No referenced payload file stat/resolve/readlink/body read, new target import or current file hash. Distinct path strings not physical file uniqueness or independent witnesses. Missing index is not changed bytes, package ownership, publisher integrity or compromise. Original subprocess command/callsite remain UNKNOWN if unrecorded. E877 NOT_READY and all original gates/holdouts unchanged. No weights/model/images/native/language/key/meaning/translation;14originalP0partials.';s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>14000:raise ValueError('E878 summary cap')
 return s
