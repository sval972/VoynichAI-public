from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
g=read('logs/storage_resume_2026_10_03/E862_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason'];root=R/'results/E862/v1/source_free_failure_v1';root.mkdir(parents=True);rows=[]
for p in [*(R/'tools').glob('*E862*.py'),R/'logs/storage_resume_2026_10_03/E862_qualification_v1.log',R/'logs/storage_resume_2026_10_03/E862_qualification_v1_guard.json']:
 dest=root/(p.name+'.txt' if p.suffix=='.py' else p.name);dest.open('xb').write(p.read_bytes());rows.append(dict(source=p.relative_to(R).as_posix(),source_SHA256=sha(p.relative_to(R)),preserved=dest.relative_to(R).as_posix(),preserved_SHA256=sha(dest.relative_to(R))))
for p in ['data/metadata/E862_code_freeze.json','results/E862/v1/run','results/E862/v1/independent_audit.json']:assert not (R/p).exists()
write('data/metadata/E862_source_free_failure_v1.json',dict(utc=now(),cause='SyntaxError dictionary key used assignment syntax in matching-row field projection; qualification stopped on import before fixtures/source parse',original_code_and_guards_preserved=rows,invalid_original_code_preserved_as_nonexecutable_text_not_repaired=True,no_actual_source_audit_workers_or_reading=True,no_actual_P0_partial_added=True,prospective_v2_fix_requires_full_qualification=True));print('Original syntax failure preserved as nonexecuted text')
