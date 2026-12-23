from pathlib import Path
import sys,shutil,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E854_io as io
g=io.read('logs/storage_resume_2026_10_03/E854_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason'] and not g['storage_events'];assert not io.local(io.BASE+'/work').exists()
folder=io.BASE+'/source_free_failure_v1';io.local(folder).mkdir();copies={}
for p in (R/'tools').glob('*E854*.py'):
 if p.name=='preserve_E854_failure_v1.py':continue
 path=folder+'/'+p.name;shutil.copyfile(p,io.local(path));copies[path]=io.sha(path)
paths=[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/qualification').rglob('*') if p.is_file()]+['logs/storage_resume_2026_10_03/E854_qualification_v1'+x for x in ['.log','_guard.json']]
io.write('data/metadata/E854_source_free_failure_v1.json',dict(utc=io.now(),actual_book_render_or_views=0,network_requests=0,actual_P0_partial=False,cause='Qualification positive cap fixture450x1000points actually requires86.4millionRGBbytes for16frames, exceeding64MiB. Production cap correctly refused it; assertion expecting pass exposed test arithmetic error. No production parameter/schema change.',original_code_copies=copies,original_diagnostic_bindings={p:io.sha(p) for p in paths},prospective_next='additivequalify_E854_v2 with300x1000pointpositive57.6millionRGBbytes and400x1000negative76.8million; full freshqualification beforebooksource'))
print('Preserved E854 source-free cap-fixture failure; no source book render/views')
