from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((root/'results/LR121/v1/independent_audit.json').read_text());assert a['status']=='PASS'
g=json.loads((root/'logs/storage_resume_2026_10_03/LR121_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
g2=json.loads((root/'logs/storage_resume_2026_10_03/LR121_next_citation_v1_guard.json').read_text());assert g2['worker_returncode']==0 and not g2['stop_reason'] and not g2['storage_events']
b=json.loads((root/'data/metadata/LR121_preregistration.json').read_text())['bindings']
paths=[p.relative_to(root).as_posix() for p in (root/'literature/notes/LR121').glob('*.json')]
note='LR121 independent Rose facsimile trace CLOSED: both fixed queries empty;0opens/GETs/views and no copy/rules. P0provenance/capsPASS; P1/P2NOT_READY. Sixbindings and guarded auditPASS; three guards clean including retained Johnen1911 citation check. Local-midnight protocol date clarified additively. Defer further same facsimile searches absent new lead; no historical absence claim or protected body.'
print(seal('LR121','reports/LR121_ROSE_INDEPENDENT_FACSIMILE_TRACE_REPORT.md',note,paths,'Two exact archive searches, empty results only; no availability/absence/rule claim',b))
