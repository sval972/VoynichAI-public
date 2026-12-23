from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((root/'results/E767/v1/independent_audit.json').read_text())
assert a['status']=='PASS' and a['P1']==a['P2']=='NOT_READY' and a['HTTP_status']==403 and a['retained_bytes']==5735
for tag in ['E767_implementation_v1','E767_final_audit_v1']:
    g=json.loads((root/f'logs/storage_resume_2026_10_03/{tag}_guard.json').read_text())
    assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b={}
for name in ['E767_preregistration.json','E767_code_freeze.json']:b.update(json.loads((root/'data/metadata'/name).read_text())['bindings'])
note='E767 CLOSED:one exact institutionalPDF GET403/5735bytes, no retry/redirect/body interpretation/container parsing. P0scopedPASS/P1P2NOT_READY; reused13case transport controls, preflight and frozen independent auditsPASS; all children terminal/guards clean. Source identity/content/rules unadmitted, no availability/root-cause/native claim; next explicit museum digitization lead requires new scope.'
print(seal('E767','reports/E767_LITERAL_IAS_PDF_ENTITY_REPORT.md',note,
    [p.relative_to(root).as_posix() for p in (root/'data/raw/external_methods/E767').rglob('*') if p.is_file()],
    'Single rejected403 institutional entity retained; no PDF/container/source identity or historical-rule admission',b))
