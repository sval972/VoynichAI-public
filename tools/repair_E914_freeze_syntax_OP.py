from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
g=read('logs/storage_resume_2026_10_03/OP_E914_freeze_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason']and not g['storage_events']
assert not local('data/metadata/E914_code_freeze.json').exists()and not local('results/E914/v1/raw').exists()
name='tools/freeze_E914.py';old=local(name).read_bytes();saved='tools/freeze_E914_v1_syntax_failure.py.bin'
with local(saved).open('xb')as f:f.write(old)
s=old.decode('utf8').replace('m.__file__for','m.__file__ for').replace("completed_freeze_guard_tag='OP_E914_freeze_v1'","completed_freeze_guard_tag='OP_E914_freeze_v2'")
s=s.replace("'OP_E914_qualification_v2']","'OP_E914_qualification_v2','OP_E914_freeze_syntax_repair_v1']")
s=s.replace("tags+['OP_E914_qualification_v1']","tags+['OP_E914_qualification_v1','OP_E914_freeze_v1']")
ast.parse(s);local(name).write_bytes(s.encode('utf8'))
write('data/metadata/E914_pre_source_freeze_syntax_repair.json',dict(utc=now(),failed_guard='OP_E914_freeze_v1',
 preserved_script=saved,preserved_SHA256=sha(saved),corrected_script=name,corrected_SHA256=sha(name),
 failure='SyntaxError: missing whitespace between module __file__ attribute and comprehension for',
 corrected_completed_guard_tag='OP_E914_freeze_v2',before_any_freeze_output_or_search=True,
 scientific_code_criteria_and_qualification_unchanged=True,no_actual_rerun_or_new_P0_partial=True))
print('Original freezer syntax-failure script retained; syntax and completed guard tag corrected before source.')
