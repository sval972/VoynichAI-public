from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
root=Path(__file__).resolve().parents[1]
q=json.loads((root/'results/E764/v1/scientific_qualification_v2.json').read_text());a=json.loads((root/'results/E764/v1/independent_control_qualification.json').read_text())
assert q['status']==a['status']=='PASS' and q['tests']==22 and not (root/'results/E764/v1/admission').exists()
paths=['src/corpus/wattenbach_literal_routes.py','src/corpus/wattenbach_literal_routes_v2.py','logs/E764_failed_v1_test_snapshot.py','logs/E764_failed_test_quarantine.json','tools/quarantine_E764_failed_test.py','tests/test_wattenbach_literal_routes_v2.py',
 'tools/qualify_E764_routes.py','tools/qualify_E764_routes_v2.py','tools/prepare_E764_routes_v2.py','tools/E764_independent_policy.py','tools/qualify_E764_audit_controls.py','tools/qualify_E764_audit_controls_v2.py','tools/prepare_E764_audit_controls_v2.py',
 'tools/run_E764_pipeline.py','tools/audit_E764_entity.py','tools/audit_E764_final.py','tools/audit_E764_final_v2.py','tools/freeze_E764_code.py','tools/freeze_E764_code_v2.py','tools/prepare_E764_freeze_v2.py',
 'results/E764/v1/scientific_qualification.json','results/E764/v1/scientific_qualification_v2.json','results/E764/v1/independent_control_qualification.json',
 'data/metadata/E764_preregistration.json','src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py','src/corpus/inert_html_document.py','tools/run_with_storage_base_guard_v4.py']
ast.parse(Path(__file__).read_text())
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,route_fixtures=q['tests'],independent_source_free_controls=a['source_free_controls'],
 v1_import_syntax_failure_preserved=True,active_route_module='src/corpus/wattenbach_literal_routes_v2.py',
 metadata_identity='Exact canonical OL6923028M, title/author, PublishDate1875,2.verm.aufl.; frozen comparison fields not fitted after body',
 additional_pre_request_restriction='Every archive PDF hop retains the source item path segment and PDF suffix; relative URI resolution only, no rewritten request',
 bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E764_code_freeze.json').open('x',encoding='utf-8') as out:json.dump(r,out,indent=2);out.write('\n')
print(json.dumps(dict(frozen_paths=len(paths),fixtures=q['tests'],controls=a['source_free_controls'],before_GET=True)))
