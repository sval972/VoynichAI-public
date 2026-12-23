from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E927_io as io
old='tools/record_E927_claims_OP_failed_v1.py.bin';new='tools/record_E927_claims_OP_v2.py';gpath='logs/storage_resume_2026_10_03/OP_E927_claims_record_v1_guard.json';g=io.read(gpath)
assert g['worker_returncode']==1 and not g['stop_reason']and not g['storage_events']
absent=[io.BASE+'/claims.json','data/metadata/E927_read_window_overlap.json','data/metadata/E927_human_claim_recording.json',io.BASE+'/independent_audit.json']
assert all(not io.local(p).exists()for p in absent)
s=io.local(old).read_text(encoding='utf8')
try:ast.parse(s)
except SyntaxError as e:assert e.msg=="unmatched ')'"and e.lineno==24
else:raise AssertionError('failededition must remain invalid')
before='assert common==len(os.path.commonprefix([oldbody,newbody])))';after='assert common==len(os.path.commonprefix([oldbody,newbody]))'
assert s.count(before)==1;t=s.replace(before,after);ast.parse(t)
with io.local(new).open('xb')as f:f.write(t.encode('utf8'))
io.write('data/metadata/E927_ancillary_claim_recording_failure.json',dict(utc=io.now(),classification='ANCILLARY_PRE_FINAL_HUMAN_LEDGER_RECORDER_SYNTAX_FAILURE',failed_original_script_path='tools/record_E927_claims_OP.py',failed_script_preserved_as=old,failed_script_SHA256=io.sha(old),failed_guard=gpath,failed_guard_SHA256=io.sha(gpath),failed_returncode=1,
 before_any_failed_script_execution_or_ledger_write=True,outputs_observed_absent_before_v2=absent,new_script=new,new_script_SHA256=io.sha(new),change='Remove one unmatched closing parenthesis; no source, prediction or gating criterion changes.',
 original_final_not_yet_executed_or_repaired=True,no_actual_request_or_original_reading_rerun=True,original_window_and_reading_return_unchanged=True,not_an_additional_original_P0_actor_partial=True))
print('E927failedrecorder/log archived; outputsabsent verified/newv2syntaxchecked/criteriaunchanged/no source rerun.')
