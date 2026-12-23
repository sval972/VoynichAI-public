from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
old='tools/freeze_E946.py';s=(R/old).read_text();assert 'm.__file__for m' in s
assert not (R/'data/metadata/E946_code_freeze.json').exists() and not (R/'results/E946/v1/raw').exists()
g=read('logs/storage_resume_2026_10_03/OP_E946_freeze_v1_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
s=s.replace('m.__file__for m','m.__file__ for m').replace("if p.endswith('.py'):","if p.endswith('.py') and p!='tools/freeze_E946.py':").replace("completed_freeze_guard_tag='OP_E946_freeze_v1'","completed_freeze_guard_tag='OP_E946_freeze_v2'")
s=s.replace("for p in paths:\n", "paths.update(['logs/storage_resume_2026_10_03/OP_E946_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E946_freeze_v1_guard.json'])\nfor p in paths:\n",1)
ast.parse(s);(R/'tools/freeze_E946_v2.py').open('xb').write(s.encode())
write('data/metadata/E946_pre_source_freezer_failure.json',dict(utc=now(),failed_path=old,failed_SHA256=sha(old),failure='SyntaxError: missing space before for in freezer runtime comprehension; module did not execute',freeze_and_actual_raw_absent=True,failed_guard='OP_E946_freeze_v1',new_freezer_path='tools/freeze_E946_v2.py',new_freezer_SHA256=sha('tools/freeze_E946_v2.py'),selector_qualification_protocol_unchanged=True,not_original_P0_partial=True))
print('Preserved original syntax failure; separate v2 freezer only; no source accessed.')
