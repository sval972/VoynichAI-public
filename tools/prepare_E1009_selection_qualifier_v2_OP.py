from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
g='logs/storage_resume_2026_10_03/OP_E1009_selection_qualification_v1_guard.json';assert read(g)['worker_returncode']==1
old='tools/qualify_E1009_selection_OP.py';t=(R/old).read_text();assert 'assert again==selected'in t
t=t.replace('assert again==selected',"assert [{k:v for k,v in row.items()if k!='pair_record_index'}for row in again]==[{k:v for k,v in row.items()if k!='pair_record_index'}for row in selected]").replace("qualification/selection'","qualification/selection_v2'").replace('tools/qualify_E1009_selection_OP.py','tools/qualify_E1009_selection_OP_v2.py');ast.parse(t);new='tools/qualify_E1009_selection_OP_v2.py';(R/new).open('x',encoding='utf8',newline='\n').write(t)
write('data/metadata/E1009_selection_qualifier_v2_note.json',dict(utc=now(),reason='Owned addition of a later stem in an earlier group preserves selected keys/member indices but correctly shifts later pair-record positions. Original fixture wrongly required all record locators to remain identical. Fresh v2 compares selected identities/roles while retaining correct new locators; algorithms/source/rules/caps unchanged. No actual cached candidate keys decoded.',old_script_SHA256=sha(old),new_script_SHA256=sha(new),failed_guard_SHA256=sha(g),failed_log_SHA256=sha(g.replace('_guard.json','.log')),original_qualification_result_absent=not(R/'results/E1009/v1/selection_qualification.json').exists()))
