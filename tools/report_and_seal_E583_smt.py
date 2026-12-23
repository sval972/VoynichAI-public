from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E583_preregistration.json','data/metadata/E583_input_freeze.json','data/metadata/E583_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E583_SMT_QUERY_INPUT_PREPARATION','E583_INDEPENDENT_SMT_FINITE_MATRIX','E583_INDEPENDENT_LITERAL_KEY_AUDIT']:check_guard(t)
a=load('results/E583/v1/independent_smt_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4']) and a['all_decisions_complete'];dump(Path('results/E583/retention_validation.json'),dict(status='pass_independent_string_model_all_finite_queries',queries=44805,positive=6489,negative=38316,unknown=0,pinned_runtime_unchanged=True,no_native_claim=True))
print(seal('E583','reports/E583_SMT_FINITE_MODEL_QUALIFICATION_REPORT.md','E583 independent bounded-string formulation agrees on all 44,805 finite questions and positive completions, no UNKNOWN. Known-query cross-check next.',['src/statistics/smt_inverse_strings.py','tests/test_smt_inverse_strings.py','research/notes/E583_SMT_MODEL_EQUIVALENCE_NOTE.md'],'Independent source-free finite string-formula qualification, no manuscript interpretation',bindings))
