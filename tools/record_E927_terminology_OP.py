from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E927_io as io
io.guard('OP_E927_freeze_v1');assert not io.local(io.BASE+'/raw').exists()
plan=io.read('data/metadata/E927_tool_plan.json');assert plan['calls']==[dict(click=[dict(ref_id='turn104view0',id=37)],response_length='long')]
io.write('data/metadata/E927_freeze_terminology_note.json',dict(utc=io.now(),phase='AFTER_FREEZE_BEFORE_RELEASE_OR_ACTUAL_ACCESS',freeze_SHA256=io.sha(io.FREEZE),exact_tool_plan_SHA256=io.sha('data/metadata/E927_tool_plan.json'),exact_capture_code_SHA256=io.sha('data/metadata/E927_capture_code.js.txt'),
 actual_authorized_call_kind='ONE_MANAGED_CLICK_ONLY',legacy_field='before_actual_managed_open',legacy_messages_may_say_open_or_search=True,
 meaning='Copied lifecycle wording denotes before source access. The immutable exact plan and capture authorize one click only; zero separate open/search calls are authorized or implied.',
 original_freeze_code_and_values_unchanged=True,no_prediction_gate_or_source_budget_change=True,no_actual_source_request_yet=True))
print('E927 additive terminology note retained: exact oneclick authoritative, copied lifecycle labels unchanged.')
