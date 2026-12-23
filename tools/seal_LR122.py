from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((root/'results/LR122/v1/independent_audit.json').read_text());assert a['status']=='PASS'
g=json.loads((root/'logs/storage_resume_2026_10_03/LR122_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
b=json.loads((root/'data/metadata/LR122_preregistration.json').read_text())['bindings']
paths=[p.relative_to(root).as_posix() for p in (root/'literature/notes/LR122').glob('*.json')]
note='LR122 Johnen1911 trace CLOSED: firstquery empty, secondfive MGHhits are four citations and known1917shortwork;0opens/GETs/views. P0provenancePASS/P1P2NOT_READY; sixbindings and guarded auditPASS/two guards clean. No work/edition substitution or source-absence claim; no rules/native/protected body.'
print(seal('LR122','reports/LR122_JOHNEN_1911_EDITION_TRACE_REPORT.md',note,paths,'Exact1911 source trace, no qualifying copy; incidental other-work OCR retained without rule adoption',b))
