from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/LR134/v1/independent_audit.json');assert a['status']=='PASS' and a['checked_bindings']==19 and a['candidates']==4 and not a['selected']
g=read('logs/storage_resume_2026_10_03/LR134_final_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for p in ['data/metadata/LR134_preregistration.json','data/metadata/LR134_code_freeze.json','results/LR134/v1/evidence_freeze.json']:b.update(read(p)['bindings'])
note='LR134 CLOSED:1fixeddocsquery/4unrelatedarchivehostedPDFreturns,0eligible/opens/APIqueries. P1/P2NOT_READY, no docs/APIabsence inference.10sourcefreeeligibility/firstchoice/5invalidcallcontrolsPASS;19binding/4anchor independentrecordauditPASS/guardsclean. Incidentalnonprojectsnippets retained, no originaljournal/rules/native/protectedbody. SeparatecandidateportalURLtest needed, not assumedobservedsource.'
print(seal('LR134','reports/LR134_ARCHIVE_API_DOCUMENTATION_REPORT.md',note,[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR134').glob('*.json')], 'No official documentation admitted by fixed search; no actual API or journal query',b))
