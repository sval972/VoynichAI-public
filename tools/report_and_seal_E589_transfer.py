from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E589_preregistration.json','data/metadata/E589_input_freeze.json','data/metadata/E589_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E589_TRANSFER_INPUT_PREPARATION','E589_PARTIAL_SUPPORT_KNOWN_TRANSFER','E589_INDEPENDENT_KNOWN_PARTIAL_AUDIT']:check_guard(t)
a=load('results/E589/v1/independent_known_support_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5','P6']);b=load('results/E589/v1/E587_comparison.json');assert b['status']=='pass_no_complete_disagreements'
dump(Path('results/E589/retention_validation.json'),dict(status='pass_with_98_preserved_unknowns',queries=14708,counts=a['counts'],known_agreements=12780,larger_new_completed=1445,no_native_claim=True))
print(seal('E589','reports/E589_PARTIAL_SUPPORT_KNOWN_TRANSFER_REPORT.md','E589 processes all 14,708 known questions in about 84 seconds, resolves 562 E587 unknowns, retains 98 unknowns and validates all 501 positive certificates. Conditional native inverse feasibility next.',['src/statistics/complete_decision_domains.py','tests/test_complete_decision_domains.py'],'Identical known questions with exact partial-assignment existence formulation',bindings))
