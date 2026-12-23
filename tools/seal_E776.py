from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/E776/v1/preflight_independent_audit.json').read_text());assert a['status']=='PASS_FAILURE_RECORD_PRESERVATION_ONLY' and a['P0']=='PARTIAL_NO_COMPLETED_QUALIFICATION' and a['checked_bindings']==33 and a['source_views']==a['text_extractions']==0
g=json.loads((R/'logs/storage_resume_2026_10_03/E776_preflight_close_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for n in ['preregistration','preflight_close_freeze']:b.update(json.loads((R/f'data/metadata/E776_{n}.json').read_text())['bindings'])
note='E776 CLOSEDbeforeSOURCE:qualificationFileNotFoundError/Win2 for assumedpdftotext, worker1; no completedqualification/codefreeze/manualview/text. Inspectedbundle/PATHmissingtool, not systemwideabsence. P0PARTIAL/P1P2NOT_EXECUTED; separate33binding failurepreservationauditPASSonly/guards clean. Installedpdfplumber metadata candidate not qualified; newprotocolrequired.0sourceexposure/native/protected/network, discrepancy/oldrecords unchanged.'
print(seal('E776','reports/E776_LITERAL_LABEL_DISCREPANCY_AUDIT_REPORT.md',note,[],
    'Failed tool preflight only; byte integrity is not completed qualification, planned literal audit never executed',b))
