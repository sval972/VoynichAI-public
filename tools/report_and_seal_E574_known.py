from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E574_preregistration.json','data/metadata/E574_input_freeze.json','data/metadata/E574_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E574_ORACLE_QUALIFICATION_AND_INPUT_PREPARATION','E574_HIDDEN_BOUNDARY_KNOWN_TRAIN_PILOT','E574_INDEPENDENT_HIDDEN_BOUNDARY_AUDIT']:check_guard(t)
a=load('results/E574/v1/independent_known_audit.json');assert all(a[k] for k in ['P1','P2','P4','P5']) and a['P3'] is False
assert [r['coverage_status'] for r in a['rows']]==['EQUAL','DIFFERENT','EQUAL','EQUAL']
dump(Path('results/E574/retention_validation.json'),dict(status='sound_pilot_with_one_preserved_censored_case',complete_cases=3,censored_cases=1,all_four_complete_coverage=False,conditional_complete_case_coverage=True,queries_checked=716,actual_generator_in_all_returned_covers=True,no_native_claim=True))
extras=['tests/test_known_hidden_boundary_controls.py']
print(seal('E574','reports/E574_KNOWN_TRAIN_HIDDEN_BOUNDARY_REPORT.md','E574 known TRAIN hidden-boundary pilot: three cases complete, one remains capped at 256 families versus 960 independent families. Actual rule retained but many alternatives; disjoint source units limit identifiability.',extras,'Known TRAIN method pilot with supplied units, one incomplete case preserved; no native reading',bindings))
