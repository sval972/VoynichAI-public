from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/E772/v1/independent_audit.json').read_text());assert a['status']=='PASS' and a['P1']=='PASS_COMPLETE_PDF_ENTITY' and a['P2']=='PASS_BYTES_AND_CONTAINER_ONLY' and a['HTTP_status']==200 and a['retained_bytes']==21591516
c=json.loads((R/'results/E772/v1/admission/pypdf_container.json').read_text());assert c['pages']==392 and not c['encrypted'] and not c['text_extracted'] and not c['images_rendered']
permission=json.loads((R/'data/metadata/E772_execution_permission_receipt.json').read_text());assert permission['sandbox_permissions_requested']=='require_escalated' and permission['request_was_executed'] and permission['tool_exit_code']==0
for tag in ['implementation','final_audit']:
    g=json.loads((R/f'logs/storage_resume_2026_10_03/E772_{tag}_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for n in ['preregistration','code_freeze']:b.update(json.loads((R/f'data/metadata/E772_{n}.json').read_text())['bindings'])
note='E772 CLOSED:separately registered approved network-permission condition, exactCNTCDN GET200/21591516bytes completePDF, SHA83b0dd56..., P1entityPASS/P2container-onlyPASS. Strictpypdf/Poppler392pages unencrypted vs catalogue394UNRESOLVED; no source view/rules/completeness admission. E771socketfailure unchanged, timeconfounded not causalproof.13sourcefreecontrols/23binding separate auditPASS, guards clean/childrenended, no redirect/retry/native/protected body.'
print(seal('E772','reports/E772_CNT_NETWORK_PERMISSION_ENTITY_REPORT.md',note,[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E772').rglob('*') if p.is_file()],
    'Complete exact PDF entity and agreed container count only, approval execution receipt limited; source identity/collation/rules unread',b))
