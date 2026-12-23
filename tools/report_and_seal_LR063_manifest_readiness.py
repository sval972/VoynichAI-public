from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/LR063_preregistration.json','data/metadata/LR063_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['LR063_HISTORICAL_MANIFEST_READINESS','LR063_INDEPENDENT_ROUTE_AUDIT']:check_guard(t)
a=load('results/LR063/v1/independent_route_audit.json');assert a['P1'];dump(Path('results/LR063/retention_validation.json'),dict(status='pass_preserved_static_route_not_ready',P1=True,P2=a['P2'],P3=a['P3'],http_requests=2,manifests=0,images=0,no_script_claim=True))
extras=['src/statistics/literal_manifest_routes.py','tests/test_literal_manifest_routes.py','literature/raw/LR063_web_primary_opens.json']+[p.as_posix() for p in Path('literature/raw/LR063').iterdir() if p.is_file()]
print(seal('LR063','reports/LR063_HISTORICAL_INDIC_MANIFEST_READINESS_REPORT.md','LR063 retains both complete historical comparator HTML pages but finds no qualifying static manifest URL; P2/P3 NOT READY, no image requests or shape evidence. Explicit viewer module is a later bounded lead.',extras,'Historical Indic source-route readiness only; original static criterion not broadened',bindings))
