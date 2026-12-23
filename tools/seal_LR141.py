from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/LR141/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_METADATA_RECORDS' and a['checked_bindings']==24 and a['candidates']==17 and a['selected']==[] and a['managed_calls']==1 and a['anchors']==6
assert a['gates']['P1']=='NOT_READY_NO_ELIGIBLE_OPENED_DOCUMENTATION'
g=read('logs/storage_resume_2026_10_03/LR141_final_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/LR141_{name}.json')['bindings'])
b.update(read('results/LR141/v1/evidence_freeze.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR141').glob('*.json')]
note='LR141 CLOSED:2fixedproviderqueries/17combinedrecords/zeroselectedopens;localizedhelp-de/help-nl/help-itexcludedbyfrozenexacthostlist, exacthelp.oclc.orgresultfailstitle. P1/P2NOT_READY;24bindingauditPASS/sixanchors/guards clean. Technical/sample/searchDEVELOPMENTonly,notadmittedpublicAPIoractualtenantdata.0API/GET/pixels/native/protectedaccess. Nextdirectliteralnonclassicdocsneedsnewregistration;noqueryrepair/endpointguess;fullencoderNOT_READY.'
print(seal('LR141','reports/LR141_CONTENTDM_PUBLIC_METADATA_DOCUMENTATION_REPORT.md',note,paths,'Closed official-documentation lead filter failure; localized search excerpts are future leads only, no API or tenant call',b))
