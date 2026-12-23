from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E829_io as io
q=io.read('results/E829/preservation_qualification_v2.json');assert q['status']=='PASS' and q['source_free'] and q['case_count']==17
tags=['E829_preservation_registration_v2','E829_preservation_qualification_v2']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E829*preservation*v2.py')]+['experiments/E829_PROVENANCE_PRESERVATION_ADDENDUM_v2.md','data/metadata/E829_preservation_registration_v2.json','results/E829/preservation_qualification_v2.json']
paths+=['logs/storage_resume_2026_10_03/'+tag+suffix for tag in tags for suffix in ['.log','_guard.json']]
io.write('data/metadata/E829_preservation_freeze_v2.json',dict(utc=io.now(),after_exposure_not_original_freeze_repair=True,before_actual_preservation_audit=True,bindings={p:io.sha(p) for p in sorted(set(paths))},original_status_permanently_partial=True))
print('Preservation-only code frozen; original P0 remains partial.')
