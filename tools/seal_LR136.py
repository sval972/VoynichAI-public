from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/LR136/v1/independent_audit.json');assert a['status']=='PASS' and a['checked_bindings']==23 and a['managed_actions']==2 and a['anchors']==6
for tag in ['index_links','final_audit']:
    g=read(f'logs/storage_resume_2026_10_03/LR136_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for p in ['data/metadata/LR136_preregistration.json','data/metadata/LR136_code_freeze.json','results/LR136/v1/evidence_freeze.json']:b.update(read(p)['bindings'])
note='LR136 CLOSED:2literalclicks/toolsindex→preregisteredmicroservicesfallback, P1officialdocs-onlyPASS/P2cataloguequerysyntaxNOT_READY.210+83renderedlinks, bareCLI Search47notqualifiedbyfrozenlabelrule/no nextlink, no selectorrelaxation.10label/6branch/6invalidplancontrolsPASS;23binding/6anchor independentrecordauditPASS/guardsclean. GeneralHTTPnotcatalogue/metadataAPIcontract;0actualAPIquery/GET/item/rules/native/protectedbody.'
print(seal('LR136','reports/LR136_ARCHIVE_SEARCH_DOC_LINK_REPORT.md',note,[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR136').glob('*.json')], 'Bounded official service overview documentation, inadequate catalogue syntax discovery',b))
