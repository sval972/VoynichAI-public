from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for p in ['data/metadata/E571_preregistration.json','data/metadata/E571_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for tag in ['E571_PARTIAL_INVERSE_FAMILY_MATRIX','E571_INDEPENDENT_PARTIAL_FAMILY_AUDIT']:check_guard(tag)
a=load('results/E571/v1/independent_family_coverage_audit.json')
assert all(a[x] for x in ['P1','P2','P3','P4','P5'])
dump(Path('results/E571/retention_validation.json'),dict(status='pass_partial_family_coverage',audit=a,witnesses_not_reading_domains=True,no_native_claim=True))
extras=['src/statistics/partial_inverse_code_families.py','tests/test_partial_inverse_code_families.py','research/notes/E571_PARTIAL_FAMILY_SOUNDNESS_NOTE.md']
print(seal('E571','reports/E571_PARTIAL_INVERSE_FAMILY_REPORT.md','E571 compact families exactly cover all 50,768 full-key records across 1,536 source-free cases. Preserve overlap and witness-versus-reading uncertainty; explicit reading queries next.',extras,'Source-free explicit-witness partial families, not translations',bindings))
