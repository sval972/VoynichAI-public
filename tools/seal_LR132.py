from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/LR132/v1/independent_audit.json').read_text());assert a['status']=='PASS' and a['checked_bindings']==21 and a['candidates']==1 and not a['selected'] and a['anchors']==4
g=json.loads((R/'logs/storage_resume_2026_10_03/LR132_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for p in ['data/metadata/LR132_preregistration.json','data/metadata/LR132_code_freeze.json','results/LR132/v1/evidence_freeze.json']:b.update(json.loads((R/p).read_text())['bindings'])
note='LR132 CLOSED:4fixedserialdirectoryqueries/1combinedcall returnedonlyexactexcludedLR116catalogue,0eligible/opens/hops; no failedroute retry. P1/P2NOT_READY,57vs67unresolved; cachedproseincidental/partial notprinted-digit or ruleverification.20eligibility/selection/link/11navigationnegativecontrolsPASS;21binding/4anchor independentrecordauditPASS/guardsclean. No sourcebytes/native/protected/encoder claim.'
print(seal('LR132','reports/LR132_SERIAL_DIRECTORY_DISCOVERY_REPORT.md',note,[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR132').glob('*.json')], 'Bounded excluded-catalogue return, not serial absence or historical rule certification',b))
