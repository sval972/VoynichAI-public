from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((root/'results/LR127/v1/independent_audit.json').read_text())
assert a['status']=='PASS' and a['checked_bindings']==18 and a['opens_clicks']==4
g=json.loads((root/'logs/storage_resume_2026_10_03/LR127_final_audit_v1_guard.json').read_text())
assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b=json.loads((root/'data/metadata/LR127_preregistration.json').read_text())['bindings']
b.update(json.loads((root/'results/LR127/v1/evidence_freeze.json').read_text())['bindings'])
note='LR127 CLOSED:2queries/4opens identify museum MentzAPF8/1927/localpages35/37 and Duke Milne1934series24 metadata; BnFopen cachemiss, same P.5464 child/parent dependent. P0/P1aP1bmetadataPASS only/P2aP2bwork-routesNOT_READY; separate18binding/13anchor audit and3guardsPASS.0GET/view/rules,1931year1929 conflict unresolved; museum image pointers unvisited, separate institutionalPDF lead unadmitted.'
print(seal('LR127','reports/LR127_KNOWN_SCRIPT_MANUAL_IDENTITY_REPORT.md',note,
    [p.relative_to(root).as_posix() for p in (root/'literature/notes/LR127').glob('*.json')],
    'Primary metadata citations only, no original work route/bytes/rules; dependencies and conflicting years explicit',b))
