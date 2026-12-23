from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/LR135/v1/independent_audit.json');assert a['status']=='PASS' and a['checked_bindings']==21 and a['managed_actions']==2 and a['anchors']==9
for tag in ['links','final_audit']:
    g=read(f'logs/storage_resume_2026_10_03/LR135_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for p in ['data/metadata/LR135_preregistration.json','data/metadata/LR135_code_freeze.json','results/LR135/v1/evidence_freeze.json']:b.update(read(p)['bindings'])
note='LR135 CLOSED:explicitcandidateportalURLopened asprimarydeveloperportal; firstqualifiedMetadataReadlink13followed,2actions. P1portalidentityPASS/P2searchsyntaxNOT_READY/P3documentedGETmetadata/{identifier}/JSON/errors-onlyPASS, examplefilesnotactualcopy.42renderedlinkoccurrences/8label/firstdedup/5invalidplancontrols;21binding/9anchor independentrecordauditPASS/guardsclean.0catalogue/APIquery/GET/view/native/protectedbody/rules, no alternateJSTORroute.'
print(seal('LR135','reports/LR135_ARCHIVE_PORTAL_CANDIDATE_REPORT.md',note,[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR135').glob('*.json')], 'Official portal and documented item metadata read route only, missing catalogue query syntax and original source',b))
