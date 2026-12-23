from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E580_preregistration.json','data/metadata/E580_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E580_LAZY_EXACT_QUERY_MATRIX','E580_INDEPENDENT_LAZY_QUERY_AUDIT']:check_guard(t)
a=load('results/E580/v1/independent_lazy_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4']);dump(Path('results/E580/retention_validation.json'),dict(status='pass_lazy_exact_decisions',audit=a,no_native_claim=True))
print(seal('E580','reports/E580_LAZY_EXACT_READING_DECISION_REPORT.md','E580 lazy exact decisions agree on all 44,805 source-free queries and positive completion witnesses. No family list needed; known-control query transfer next.',['src/statistics/lazy_inverse_reading_decision.py','tests/test_lazy_inverse_reading_decision.py','research/notes/E580_LAZY_DECISION_SOUNDNESS_NOTE.md'],'Source-free exact existential reading decisions and conservative caps, not native meanings',bindings))
