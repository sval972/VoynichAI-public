from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/LR138/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_METADATA_RECORDS' and a['checked_bindings']==27 and a['anchors']==1 and a['managed_calls']==1 and a['candidates']==0 and a['selected']==[]
assert a['gates']['modern_locator_mapping']=='UNVERIFIED' and a['gates']['P1']=='NOT_READY_NO_IDENTIFIED_WITNESS_METADATA'
g=read('logs/storage_resume_2026_10_03/LR138_final_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/LR138_{name}.json')['bindings'])
b.update(read('results/LR138/v1/evidence_freeze.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR138').glob('*.json')]
note='LR138 CLOSED:3fixedinstitutionalsearches/onecombinedno-resultsnotice/zerocandidatesorrecordopens. P1/P2NOT_READY;modernFlorentinelocatormappingandinstitutionrolesUNVERIFIED.30fixtures/firstroot/8invalidplans/27bindingseparateauditPASS/guards clean. Notlibraryabsence/noqueryrepair;0historicalbody/GET/pixels/native/protectedaccess. Nextcatalogueportalidentityneedsnewregistration;missingfullencoderpersists.'
print(seal('LR138','reports/LR138_FLORENTINE_WITNESS_IDENTITY_REPORT.md',note,paths,'Empty bounded institutional search with literal notice provenance and unverified locator preserved',b))
