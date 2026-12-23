from pathlib import Path
import sys,shutil
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E851_io as io
g=io.read('logs/storage_resume_2026_10_03/E851_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason'] and not g['storage_events']
assert not io.local(io.BASE+'/run').exists() and not io.local('data/metadata/E851_code_freeze.json').exists()
folder=io.BASE+'/source_free_failure_v1';io.local(folder).mkdir();copies={}
for p in sorted((R/'tools').glob('*E851*.py')):
 if p.name=='preserve_E851_failure_v1.py':continue
 dest=folder+'/'+p.name;shutil.copyfile(p,io.local(dest));copies[dest]=io.sha(dest)
paths=[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/qualification').rglob('*') if p.is_file()]+['logs/storage_resume_2026_10_03/E851_qualification_v1'+x for x in ['.log','_guard.json']]
io.write('data/metadata/E851_source_free_failure_v1.json',dict(utc=io.now(),source_free=True,actual_source_PDF_XML_parses=0,real_GETs=0,actual_P0_partial=False,cause='Qualification injection matched bare filename against a command containing tools/ prefix; real failure injection never occurred, assertion correctly rejected test. Positive metadata fixture tests completed; not an actual source result.',original_code_copies=copies,original_diagnostic_bindings={p:io.sha(p) for p in paths},next_version='qualify_E851_v2.py with corrected exact command component and distinct v2 fixture paths; full qualification before actual source'))
print('E851 source-free v1 failure and original code/diagnostics preserved')
