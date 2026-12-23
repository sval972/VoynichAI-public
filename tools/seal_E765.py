from pathlib import Path
import json, sys
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
a = json.loads((root/'results/E765/v1/independent_audit.json').read_text())
assert a['status'] == 'PASS' and a['P1'] == a['P2'] == 'NOT_READY'
assert a['HTTP_status'] == 302 and a['retained_bytes'] == 519
for tag in ['E765_final_audit_v1']:
    g = json.loads((root/f'logs/storage_resume_2026_10_03/{tag}_guard.json').read_text())
    assert g['worker_returncode'] == 0 and not g['stop_reason'] and not g['storage_events']
b = {}
for name in ['E765_preregistration.json', 'E765_code_freeze.json']:
    b.update(json.loads((root/'data/metadata'/name).read_text())['bindings'])
paths = [p.relative_to(root).as_posix() for p in (root/'data/raw/external_methods/E765').rglob('*') if p.is_file()]
note = 'E765 CLOSED: one exact signed GooglePDF GET returns302/519completebytes; no redirect/retry/body interpretation/container parse. P0 scoped correctness/provenance PASS; P1/P2 NOT_READY.13source-free cases and frozen separate22binding audit PASS; all children terminal and storage guards clean. No original rules/native/protected body or signature-expiry claim.'
print(seal('E765', 'reports/E765_EXACT_GOOGLE_PDF_ENTITY_REPORT.md', note, paths,
    'Exact signed PDF entity rejected before container parsing; no redirect followed or original content admitted', b))
