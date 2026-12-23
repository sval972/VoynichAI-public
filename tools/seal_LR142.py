from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/LR142/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_LITERAL_DOCUMENT_RECORDS' and a['checked_bindings']==28 and a['managed_calls']==2 and a['anchors']==15
assert a['gates']['PUBLIC_ACCESS']=='UNKNOWN_IN_PROVIDED_SCOPE' and a['gates']['P3']=='ACTUAL_TENANT_METADATA_NOT_EXECUTED'
g=read('logs/storage_resume_2026_10_03/LR142_final_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/LR142_{name}.json')['bindings'])
b.update(read('results/LR142/v1/evidence_freeze.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR142').glob('*.json')]
note='LR142 CLOSED:twoexactlocalizeddocopensbothredirectclassicversion. P1primarydocs/P2literalread-onlyXMLJSONcollection-listtemplate/HTTPSconstraintadmitted. PUBLIC_ACCESS+TENANT_VERSIONUNKNOWN/P3actualtenantNOT_EXECUTED. Overview0–104of105/function0–498of599partial,translations/samples/versionformsseparate.28bindingauditPASS/15anchors/guards clean;0API/GET/images/native/protectedbody. NextoneunauthreadinessGETneedsnewregisteredqualifiedfrozenprotocol;fullencoder/witnessNOT_READY.'
print(seal('LR142','reports/LR142_LITERAL_CONTENTDM_DOCUMENT_ADMISSION_REPORT.md',note,paths,'Literal read-only documentation syntax only; public access, actual tenant version/schema and witness identity remain unverified',b))
