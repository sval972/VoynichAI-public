from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/LR129/v1/independent_audit.json').read_text());assert a['status']=='PASS' and a['checked_bindings']==7 and a['anchors']==1
g=json.loads((R/'logs/storage_resume_2026_10_03/LR129_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b=json.loads((R/'data/metadata/LR129_preregistration.json').read_text())['bindings'];b.update(json.loads((R/'results/LR129/v1/evidence_freeze.json').read_text())['bindings'])
note='LR129 CLOSED:one literal UPenn managed open timed out, no record/HathiTrust link/bytes/rules. Cached LR128 snippet not substituted. P1P2NOT_READY, sevenbinding/oneanchor independent record auditPASS, guards clean, secondconditionalaction unused. No retry/search/GET/view/native/protected body or source absence claim.'
print(seal('LR129','reports/LR129_CNT_LIBRARY_POINTER_REPORT.md',note,[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR129').glob('*.json')],
    'One failed catalogue open, cached snippet separate, no source identity/availability inferred',b))
