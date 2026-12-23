from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((root/'results/LR120/v1/independent_audit.json').read_text());assert a['status']=='PASS_ARTIFACT_INTEGRITY_WITH_PROTOCOL_DEVIATION' and a['P0']=='PARTIAL_REGISTRATION_EXTRACTION_GUARD_OMISSION'
g=json.loads((root/'logs/storage_resume_2026_10_03/LR120_final_audit_v2_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b=json.loads((root/'data/metadata/LR120_preregistration.json').read_text())['bindings']
paths=[p.relative_to(root).as_posix() for p in (root/'literature/notes/LR120').glob('*.json')]
note='LR120 Rose1874 partial-edition trace CLOSED:2exactqueries/1JSTORopen identify exact Hermes8(3),1874,303–326 article; availability claim but no literal scan/PDF route. P1metadataPASS/P2NOT_READY. P0PARTIAL: registration-anchor extraction omitted guard; failed selector/deviation preserved, later guarded check does not repair. Independent record/anchor audit passes; no bytes/rules/images/protected body.'
print(seal('LR120','reports/LR120_ROSE_PARTIAL_EDITION_TRACE_REPORT.md',note,paths,'Exact article publication metadata with registration extraction guard deviation; artifact seal is not full protocol compliance',b))
