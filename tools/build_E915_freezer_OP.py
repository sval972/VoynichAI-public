from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
source='tools/freeze_E913.py';old=read('data/metadata/E913_code_freeze.json');assert sha(source)==old['bindings'][source]
s=local(source).read_text(encoding='utf8').replace('E913','E915').replace('len(q[\'fresh_entries\'])==4','len(q[\'fresh_entries\'])==6')
s=s.replace("'OP_E915_ink_preparation_v1'","'OP_E915_selected_page_preparation_v1'").replace("'OP_E915_qualification_v1']","'OP_E915_qualification_v2','OP_E915_literal_query_repair_v1','OP_E915_freezer_build_v1']")
s=s.replace("for p in paths:\n if p.endswith('.py')", "paths.update('logs/storage_resume_2026_10_03/OP_E915_qualification_v1'+x for x in ['.log','_guard.json'])\nfor p in paths:\n if p.endswith('.py')")
ast.parse(s);target='tools/freeze_E915.py'
with local(target).open('xb')as out:out.write(s.encode('utf8'))
write('data/metadata/E915_freezer_derivation.json',dict(utc=now(),source=source,source_SHA256=sha(source),target=target,target_SHA256=sha(target),
 scope_tag_and6fresh_entry_checks_changed_only=True,before_source=True))
print('E915 freezer derived from already hash-bound syntax-checked freezer; no actual source.')
