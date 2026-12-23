import json
from tools.E865_reader import record
def text(a):
 value={k:a[k]for k in ['P0','P1','P2','P3','prediction_independent_failure_markers_agree','prediction_missing_BOS_is_first_failure','evaluation']};value['limits']='Retained frozen-validator diagnosis only. Prior missing-BOS observation disclosed before registration; not blind discovery. Own-code marker locates an exception group, not every later blocker. No score/decision/value/frame/path/code dump, model rerun, new source pixels or controls, native/holdout/translation admission. E893 original NOT_READY unchanged. Shared validator/CPython/OS/hash/BPE evidence limits independence.';s=json.dumps(value,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii()or len(s)>6000:raise ValueError('E894_SUMMARY_CAP')
 return s
