"""Preserve failed bookkeeping edition; qualify fresh owned cleanup and syntax."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1085_io as io
def put(p,t):io.local(p).open('x',encoding='utf8',newline='\n').write(t)
assert io.read('logs/storage_resume_2026_10_03/OP_E1085_response_cleanup_v1_guard.json')['worker_returncode']==1
assert not io.local('data/metadata/E1085_response_cleanup_qualification.json').exists()
t=io.local('tools/qualify_E1085_response_cleanup.py').read_text().replace("'/qualification/response_cleanup'","'/qualification/response_cleanup_v2'").replace('OP_E1085_qualification_v1','OP_E1085_transport_qualification_v1').replace('tools/qualify_E1085_response_cleanup.py','tools/qualify_E1085_response_cleanup_v2.py')
put('tools/qualify_E1085_response_cleanup_v2.py',t)
life=io.local('tools/E1085_lifecycle.py');old=life.read_text();put('tools/E1085_lifecycle_pre_cleanup_v1.py',old)
life.write_text(old.replace("'context_qualification','response_cleanup_qualification'","'context_qualification_v2','response_cleanup_qualification'").replace("'context_qualification_v1','response_cleanup_v1'","'context_qualification_v2','response_cleanup_v2'"),encoding='utf8',newline='\n')
t=io.local('tools/qualify_E1085_context.py').read_text().replace('E1085_context_qualification.json','E1085_context_qualification_v2.json');put('tools/qualify_E1085_context_v2.py',t)
put('experiments/E1085_OWNED_CLEANUP_BOOKKEEPING_REFINEMENT.md', '''# E1085 owned cleanup qualification refinement

The first cleanup script completed four owned response-finally controls but
failed while hashing a nonexistent inherited guard filename in its result
writer. The original script, fixtures, log and failed guard remain unchanged.
A fresh v2 uses the actual completed E1085 transport qualification guard/log,
fresh owned paths and the same four controls. The lifecycle freeze now requires
that completed v2 and a fresh complete-code syntax/context v2. The original
lifecycle edition is preserved; earlier syntax qualification is superseded,
not presented as qualifying changed code. No actual source operation occurred.
''')
print('E1085 owned bookkeeping-only failure preserved; fresh cleanup/context editions prepared.')
