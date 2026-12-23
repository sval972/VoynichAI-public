from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','output_freeze','audit_method_freeze']:verify_bindings(load('data/metadata/E640_'+n+'.json')['bindings'])
check_guard('E640_INDEPENDENT_REFUTATION_AND_FULL_KEY_AUDIT');a=load('results/E640/v1/independent_finite_table_full_key_audit.json');assert a['all_complete'];paths=['tests/test_E640_deep_refutations.py','tools/run_E640_deep_stress.py','tools/amend_E640_deep_stress.py','results/E640/v1/independent_finite_table_full_key_audit.json'];p=Path('data/metadata/E640_deep_stress_amendment.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_stress_execution=True,bindings={x:sha(x) for x in paths},reason='Bulk source-free negatives have mostly shallow DAGs; add long constraint chains before real-table deployment',supplementary_fixtures=4,sourcefree_cases=10,planned_expectation='6odd-cycle negatives,2even positives,1censor with no refutation,1corruption rejected',main_fixture_count_remains30=True,no_engine_verifier_or_prior_output_changes=True,no_real_tables=True))
