from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/LR139/v1/independent_audit_v2.json');assert a['status']=='PASS_ADDITIVE_FAILURE_PRESERVATION' and a['P0']=='PARTIAL_QUALIFICATION_GAP_DISPLAYED_HOST' and a['checked_bindings']==41 and a['source_anchors']==7 and a['child_actions']==0
assert not (R/'results/LR139/v1/independent_audit.json').exists() and not list((R/'results/LR139/v1').glob('node_check_*.json'))
g=read('logs/storage_resume_2026_10_03/LR139_additive_audit_v2_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze','failure_addendum_freeze_v2']:b.update(read(f'data/metadata/LR139_{name}.json')['bindings'])
b.update(read('results/LR139/v1/failure_evidence_freeze_v2.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR139').glob('*.json')]
note='LR139 CLOSED:P0PARTIAL_QUALIFICATION_GAP_DISPLAYED_HOST. Oneinitialtwoportalcall;Oxfordprovider403/BMLofficialEnglishhomepage. Displayedoff-rootTeca hostnameignoredbybothfrozenURL-onlypredicates;counterexamplepreserved/zerochildactions. Originalnode/finalchecksUNRUN. Additive41bindingfailurepreservationauditPASS/sevenanchors/guards clean,notprotocolrepair. P2NOT_READY;delegatedhostfutureleadonly,noobject/witness/encoder. SeventhP0partial;closedquery/routes/sourceuncertaintypreserved.'
print(seal('LR139','reports/LR139_CATALOGUE_PORTAL_DISCOVERY_REPORT.md',note,paths,'Additive failure preservation only; original navigation qualification gap/P0PARTIAL and unused stages retained',b))
