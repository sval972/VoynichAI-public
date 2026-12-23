"""Preserve original source-free freezer SyntaxError; create additive v2."""
from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
old='tools/freeze_E902.py';new='tools/freeze_E902_v2.py'
g='logs/storage_resume_2026_10_03/OP_E902_freeze_v1_guard.json';guard=read(g)
assert guard['worker_returncode']==1 and not guard['storage_events']and not guard['stop_reason']
assert not(R/'data/metadata/E902_code_freeze.json').exists()and not(R/'results/E902/v1/run').exists()
b=(R/old).read_bytes()
try:ast.parse(b.decode('utf8'))
except SyntaxError as e:line=e.lineno
else:raise AssertionError('original failure must be reproducible')
write('data/metadata/E902_freeze_sourcefree_failure_v1.json',dict(utc=now(),
    original_freezer=old,original_freezer_SHA256=sha(old),failure_type='SyntaxError',line=line,
    original_guard=g,original_guard_SHA256=sha(g),no_code_freeze_created=True,
    no_actual_run_or_source_request_started=True,no_new_actual_P0_partial=True,
    correction='Whitespace in runtime __file__ comprehension; separate v2 and dynamic completed-freeze guard admission only',
    scientific_selector_query_capture_and_qualification_unchanged=True))
s=b.decode('utf8')
assert s.count('m.__file__for')==1
s=s.replace('m.__file__for','m.__file__ for',1)
s=s.replace("completed_freeze_guard_tag='OP_E902_freeze_v1'","completed_freeze_guard_tag='OP_E902_freeze_v2'",1)
needle="    if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))"
assert s.count(needle)==1
s=s.replace(needle,"""    if p=='tools/freeze_E902.py':
        failed=read('data/metadata/E902_freeze_sourcefree_failure_v1.json')
        assert sha(p)==failed['original_freezer_SHA256']
        try:ast.parse((R/p).read_text(encoding='utf8'))
        except SyntaxError:pass
        else:raise AssertionError('preserved failed edition changed')
    elif p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))""",1)
needle="for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])"
assert s.count(needle)==1
s=s.replace(needle,needle+"\npaths.update(['logs/storage_resume_2026_10_03/OP_E902_freeze_v1_guard.json','logs/storage_resume_2026_10_03/OP_E902_freeze_v1.log'])",1)
s=s.replace('before_real_catalogue_GET=True,','source_free_freeze_v1_failure_preserved=True,before_real_catalogue_GET=True,',1)
ast.parse(s)
with (R/new).open('xb')as f:f.write(s.encode('utf8'))
assert (R/old).read_bytes()==b
print('Original failed freezer preserved; v2 parses and changes no scientific data rules.')
