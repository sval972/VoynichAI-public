from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a=json.loads((R/'results/LR128/v1/independent_audit.json').read_text());assert a['status']=='PASS' and a['checked_bindings']==18 and a['anchors']==20
g=json.loads((R/'logs/storage_resume_2026_10_03/LR128_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
b=json.loads((R/'data/metadata/LR128_preregistration.json').read_text())['bindings'];b.update(json.loads((R/'results/LR128/v1/evidence_freeze.json').read_text())['bindings'])
note='LR128 CLOSED:2queries/3opens/1click identify SchmitzCNT1893 and separate RuessKassel1914 metadata only. Kassel title includes Wolfenbüttel supplements;4page/selected21 conflict, CNT117page/section130 unresolved. First source-order EPUB link failed Cache miss, no retry/PDF substitution. P1aP1bmetadataPASS/P2aNOT_READY/P2bpointer-only-failed-fetch;18binding/20anchor independent auditPASS, guards clean. No book bytes/rules/views/native/protected body.'
print(seal('LR128','reports/LR128_CNT_AND_KASSEL_EDITION_IDENTITY_REPORT.md',note,[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR128').glob('*.json')],
    'Primary catalogue metadata only; failed EPUB and unvisited pointers separate, no physical collation/glyph admission',b))
