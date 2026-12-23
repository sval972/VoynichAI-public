from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools import E1034_io as io
old='logs/storage_resume_2026_10_03/OP_E1034_intent_v1_guard.json';new='logs/storage_resume_2026_10_03/OP_E1034_call_intent_v1_guard.json'
g=io.guard('OP_E1034_intent_v1');i=read(io.BASE+'/tool_intent.json')
assert g['script']=='tools/authorize_E1034_call.py' and g['worker_pid']==i['creator_pid'] and g['started_utc']<=i['utc']<=g['finished_utc']
assert i['exact_args']==read(io.SPEC)['call'] and not list(io.local(io.BASE+'/raw').iterdir())
io.inputs();io.local(new).open('xb').write(io.local(old).read_bytes());assert sha(new)==sha(old)
write('data/metadata/E1034_intent_guard_alias_note.json',dict(utc=now(),status='EXACT_BYTE_NAME_ALIAS_NOT_NEW_INVOCATION',original=old,alias=new,SHA256=sha(old),intent_SHA256=sha(io.BASE+'/tool_intent.json'),original_guard_and_intent_unchanged=True,frozen_code_unchanged=True,source_calls_before_correction=0,preflight_failure='First functions.exec capture script stopped at prospective readiness because expected call_intent_v1 guard path absent; web.run was never reached. The exec tool retained its original failure message in conversation; underlying exec_command diagnostic return was not separately retained or displayed. No reconstruction claimed.',alias_not_fresh_guard_execution=True,semantic_observations_before_correction=0))
print('Original completed exclusive intent guard verified; exact-byte filename alias documented, no new intent or source call.')
