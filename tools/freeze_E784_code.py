from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
q=read('results/E784/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and q['no_source_PDF_read']
g=read('logs/storage_resume_2026_10_03/E784_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E784').exists() and not (R/'results/E784/v1/admission').exists()
paths=q['AST_paths']+['data/metadata/E784_preregistration.json','results/E784/v1/qualification.json','results/E784/v1/exclusive_fixture.json','tools/E765_pdf_gate.py']
for p in q['AST_paths']:ast.parse((R/p).read_text(),filename=p)
for p,h in read('data/metadata/E784_preregistration.json')['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
v=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET_parse_pixels_views=True,registration_commit='b60e809ce',renderer=q['binaries']['pdftoppm'],pdfinfo=q['binaries']['pdfinfo'],runtime_preflight=q['preflight'],aggregate_storage_safeguard_before_pixels=q['aggregate_storage_safeguard_before_pixels'],bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E784_code_freeze.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print('E784 producer+independent checker+preflight frozen before source bytes')
