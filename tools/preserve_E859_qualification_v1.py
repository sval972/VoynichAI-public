from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
g=read('logs/storage_resume_2026_10_03/E859_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
root=R/'results/E859/v1/source_free_failure_v1';root.mkdir(parents=True)
paths=[p for p in (R/'tools').glob('*E859*') if p.is_file()]+[R/'logs/storage_resume_2026_10_03/E859_qualification_v1.log',R/'logs/storage_resume_2026_10_03/E859_qualification_v1_guard.json'];rows=[]
for p in paths:
 dest=root/p.name;dest.open('xb').write(p.read_bytes());rows.append(dict(source=p.relative_to(R).as_posix(),source_SHA256=sha(p.relative_to(R)),preserved=dest.relative_to(R).as_posix(),preserved_SHA256=sha(dest.relative_to(R))))
for p in ['data/metadata/E859_code_freeze.json','results/E859/v1/run','results/E859/v1/independent_audit.json']:assert not (R/p).exists()
write('data/metadata/E859_source_free_failure_v1.json',dict(utc=now(),cause='Reference outline typo __name__in parsed as attribute, AttributeError on synthetic class method before actual source',actual_source_module_workers=0,actual_module_views=0,no_actual_P0_partial_added=True,original_code_and_guard_preserved=rows,prospective_v2_fix_and_full_requalification_required=True));print('Original source-free failure preserved; no actual source read')
