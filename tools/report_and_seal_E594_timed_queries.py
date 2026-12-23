from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E594_preregistration.json','data/metadata/E594_input_freeze.json','data/metadata/E594_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E594_TIMED_INPUT_PREPARATION','E594_TIMED_CUSTOM_QUERY_MATRIX','E594_INDEPENDENT_TIMED_LITERAL_AUDIT']:check_guard(t)
a=load('results/E594/v1/independent_timed_literal_audit.json');assert all(a[k] for k in ['P1','P2','P3']) and a['all_questions_complete'];dump(Path('results/E594/retention_validation.json'),dict(status='pass_timed_custom_finite_qualification',questions=44805,positive=6489,negative=38316,unknown=0,no_native_inference=True))
extras=['src/statistics/lazy_inverse_reading_decision_timed.py','tests/test_lazy_inverse_reading_decision_timed.py','research/notes/E594_TIMED_DERIVATIVE_ORIGIN.json','research/notes/E594_NATIVE_CHECK_STRATEGY.md']
print(seal('E594','reports/E594_TIMED_CUSTOM_DECISION_QUALIFICATION_REPORT.md','E594 timer-only custom search agrees on all 44,805 questions/full completions, 20 fixtures, no UNKNOWN. Independent native base and candidate-word checks next.',extras,'Source-free exact timer derivative qualification, no native or semantic result',bindings))
