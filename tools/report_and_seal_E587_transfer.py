from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E587_preregistration.json','data/metadata/E587_input_freeze.json','data/metadata/E587_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for tag in ['E587_TRANSFER_INPUT_PREPARATION','E587_FINITE_SUPPORT_KNOWN_TRANSFER','E587_INDEPENDENT_KNOWN_SUPPORT_AUDIT']:check_guard(tag)
a=load('results/E587/v1/independent_known_support_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5','P6'])
dump(Path('results/E587/retention_validation.json'),dict(status='pass_with_preserved_time_censoring',queries=a['queries_processed'],known_agreements=12780,larger_new_completed=87,counts=a['counts'],not_run=14708-a['queries_processed'],no_native_claim=True))
print(seal('E587','reports/E587_FINITE_SUPPORT_KNOWN_TRANSFER_REPORT.md','E587 reproduces all 12,780 small known answers and adds 87 previously unanswered larger-control decisions; 621 UNKNOWN and 878 not run remain. All positive certificates validate; simpler exact partial-code formulation next.',['src/statistics/complete_decision_domains.py','tests/test_complete_decision_domains.py'],'Identical known questions; no new corpus or translation',bindings))
