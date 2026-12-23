from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/LR131/v1/independent_audit.json').read_text());assert a['status']=='PASS' and a['checked_bindings']==24 and a['candidate_count']==0 and a['anchors']==2
g=json.loads((R/'logs/storage_resume_2026_10_03/LR131_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for p in ['data/metadata/LR131_preregistration.json','data/metadata/LR131_code_freeze.json','results/LR131/v1/evidence_freeze.json']:b.update(json.loads((R/p).read_text())['bindings'])
note='LR131 CLOSED:3exactprimaryplatformqueries/1combined managedcall returned noresults,0candidates/opens/followups. P1/P2NOT_READY,57vs67unresolved; no perlibraryabsence inference.20eligibility/selection/6invalidbudgetfixturesPASS,24binding/2anchor independentrecordauditPASS/guardsclean. No retry/closedroute/sourcebody/native/protected/encoder claim.'
print(seal('LR131','reports/LR131_MENTZ_SERIAL_HOLDING_REPORT.md',note,[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR131').glob('*.json')], 'Bounded no-results catalogue search record, not absence of historical source or rules',b))
