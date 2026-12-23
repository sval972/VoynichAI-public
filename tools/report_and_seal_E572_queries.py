from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E572_preregistration.json','data/metadata/E572_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E572_SHARED_READING_QUERY_MATRIX','E572_INDEPENDENT_SHARED_QUERY_AUDIT']:check_guard(t)
a=load('results/E572/v1/independent_query_audit.json');assert all(a[x] for x in ['P1','P2','P3','P4'])
dump(Path('results/E572/retention_validation.json'),dict(status='pass_shared_reading_queries',audit=a,no_semantic_claim=True))
print(seal('E572','reports/E572_SHARED_READING_QUERY_REPORT.md','E572 all 44,805 exact reading queries agree with independent full enumeration; 1,872 individually possible vectors are jointly impossible. Known TRAIN hidden-boundary pilot next.', ['src/statistics/partial_family_reading_queries.py','tests/test_partial_family_reading_queries.py'],'Source-free shared-rule reading existence and conservative censoring, not translations',bindings))
