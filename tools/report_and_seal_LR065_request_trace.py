from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/LR065_preregistration.json','data/metadata/LR065_window_amendment_v1.json','data/metadata/LR065_app_request_freeze.json','data/metadata/LR065_metadata_request_freeze.json','data/metadata/LR065_manifest_request_freeze.json','data/metadata/LR065_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['LR065_EXPLICIT_APPLICATION_SOURCE','LR065_TRACED_OBJECT_METADATA','LR065_TRACED_MANIFEST_METADATA','LR065_INDEPENDENT_REQUEST_TRACE_AUDIT']:check_guard(t)
a=load('results/LR065/v1/independent_complete_trace_audit.json');assert all(a[k] for k in ['P1','P2','P3']);dump(Path('results/LR065/retention_validation.json'),dict(status='pass_fixed_manifest_and_leaf_candidate_readiness',P1=True,P2=True,P3=True,requests=5,bytes=a['bytes'],images=0,primary_text_not_confirmed=True,no_script_claim=True))
extras=[p.as_posix() for p in Path('literature/raw/LR065').iterdir() if p.is_file()]
print(seal('LR065','reports/LR065_HISTORICAL_METADATA_REQUEST_TRACE_REPORT.md','LR065 traces five public metadata GETs, retains both historical manifests (134/232 canvases) and unique first-leaf label candidates; all byte/route audits pass. Zero image requests; H012 handwriting still untested.',extras,'Fixed historical metadata route readiness; no shape or native language evidence',bindings))
