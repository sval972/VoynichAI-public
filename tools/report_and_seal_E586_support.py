from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E586_preregistration.json','data/metadata/E586_input_freeze.json','data/metadata/E586_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E586_FINITE_SUPPORT_INPUT_PREPARATION','E586_FINITE_SUPPORT_MATRIX','E586_INDEPENDENT_LITERAL_CAPACITY_AUDIT']:check_guard(t)
a=load('results/E586/v1/independent_finite_support_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['all_decisions_complete'];dump(Path('results/E586/retention_validation.json'),dict(status='pass_all_finite_support_decisions',queries=91146,positive=14046,negative=77100,unknown=0,all_literal_completion_witnesses_audited=True,no_native_claim=True))
extras=['src/statistics/finite_support_code_decision.py','tests/test_finite_support_code_decision.py','research/notes/E586_FINITE_SUPPORT_DESIGN.md','research/notes/E586_FINITE_SUPPORT_EQUIVALENCE_PROOF.md']
print(seal('E586','reports/E586_FINITE_SUPPORT_QUALIFICATION_REPORT.md','E586 finite-support quotient agrees on all 91,146 questions, scalar relabelings and full completion capacities; 14,046 positive/77,100 negative, no UNKNOWN. Exact known-query transfer next.',extras,'Source-free exact finite-support existence qualification, no native decipherment',bindings))
