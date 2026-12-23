from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.research_checkpoint_helpers_scoped_v3 import seal
audit=json.loads((root/'results/E759/v1/independent_audit.json').read_text())
assert audit['status']=='PASS_ARTIFACT_INTEGRITY_WITH_PROTOCOL_DEVIATION'
assert audit['P0']=='PARTIAL_PROTOCOL_REQUIREMENT_NOT_MET_PARSE_GUARD_OMISSION'
g=json.loads((root/'logs/storage_resume_2026_10_03/E759_final_audit_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
bindings={}
for name in ['E759_preregistration.json','E759_metadata01_code_freeze.json']:
    bindings.update(json.loads((root/'data/metadata'/name).read_text())['bindings'])
bindings.update(json.loads((root/'results/E759/v1/navigation_evidence_freeze.json').read_text())['source_bindings'])
paths=[p.relative_to(root).as_posix() for parent in ['literature/notes/E759','data/raw/external_methods/E759'] for p in (root/parent).rglob('*') if p.is_file()]
note='E759 Oxford gateway navigation CLOSED:4managedopens/1rawgatewayGET/76504bytes, catalogue managed error and no MS233 record/item/digitalroute. P0PARTIAL: separate inert-parse guard omitted; preserved and retrospective eventquery0 does not repair supervision. Source/lineage/hash audit passes artifact integrity only; no failedcatalogue retry or image/native/protected body.'
print(seal('E759','reports/E759_OXFORD_CATALOGUE_NAVIGATION_REPORT.md',note,paths,
           'Institutional metadata navigation/admission with explicitly unmet parse-guard requirement; artifact seal is not P0 compliance',bindings))
