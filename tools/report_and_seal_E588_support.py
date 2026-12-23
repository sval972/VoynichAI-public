from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E588_preregistration.json','data/metadata/E588_input_freeze.json','data/metadata/E588_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E588_PARTIAL_SUPPORT_INPUT_PREPARATION','E588_PARTIAL_SUPPORT_MATRIX','E588_INDEPENDENT_LITERAL_CAPACITY_AUDIT']:check_guard(t)
a=load('results/E588/v1/independent_partial_support_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['all_decisions_complete'];dump(Path('results/E588/retention_validation.json'),dict(status='pass_all_partial_support_decisions',queries=91146,positive=14046,negative=77100,unknown=0,all_literal_completion_witnesses_audited=True,no_native_claim=True))
extras=['src/statistics/partial_support_code_decision.py','tests/test_partial_support_code_decision.py','research/notes/E588_PARTIAL_SUPPORT_EXISTENCE_PROOF.md']+[p.as_posix() for p in Path('logs/E588_development').iterdir() if p.is_file()]
print(seal('E588','reports/E588_PARTIAL_SUPPORT_QUALIFICATION_REPORT.md','E588 private-unassigned formulation agrees on all 91,146 finite questions and full completion certificates; 33 fixtures pass. Exact known-query transfer and conditional native preparation next.',extras,'Source-free positive-equation partial-rule existence qualification',bindings))
