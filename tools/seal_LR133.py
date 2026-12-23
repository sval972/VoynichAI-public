from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/LR133/v1/independent_audit.json').read_text());assert a['status']=='PASS' and a['checked_bindings']==22 and a['candidates']==3 and a['selected']==[0] and a['anchors']==6
for tag in ['candidates','final_audit']:
    g=json.loads((R/f'logs/storage_resume_2026_10_03/LR133_{tag}_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for p in ['data/metadata/LR133_preregistration.json','data/metadata/LR133_code_freeze.json','results/LR133/v1/evidence_freeze.json']:b.update(json.loads((R/p).read_text())['bindings'])
note='LR133 CLOSED:4exactqueries/3returnedcandidates, firstJSTORRoseArsNotariaopened; metadataHermes8issue3(1874)303–326/24pages, no originalPDF/collation/rules. TwoincidentalHermesbookhitsrejected. P1articlemetadataPASS/P2noactionabledeliverypointer; separatepartialedition/notMentzreplacement/Tilburyunpromoted.20identity/selection/6invalidplancontrolsPASS,22binding/6anchor independentrecordauditPASS/guardsclean.0click/GET/view/native/protectedbody.'
print(seal('LR133','reports/LR133_ROSE_ARS_NOTARIA_IDENTITY_REPORT.md',note,[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR133').glob('*.json')], 'Source-specific Rose1874 article metadata only, no original text/delivery/attribution certification',b))
