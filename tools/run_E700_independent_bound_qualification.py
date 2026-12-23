from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E700_fraction_grid_oracle import FractionGridOracle
for n in ['preregistration','oracle_code_freeze']:verify_bindings(load('data/metadata/E700_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_fraction_grid_oracle.py');assert suite.countTestCases()==12 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();n=0
for c in read('results/E699/v1/QUALIFICATION/all_questions_bounds_and_comparisons.jsonl.gz'):
    oracle=FractionGridOracle(c['model'])
    for q in c['bounds']:assert oracle.bound(c['texts'][q['variant']],q['precision_bits'])==q['interval'];n+=1
assert n==18432;out=Path('results/E700/v1/ORACLE_QUALIFICATION');out.mkdir(parents=True,exist_ok=False);dump(out/'summary.json',dict(all_complete=True,fixtures=12,independent_bounds=18432,entire_endpoints_exponents_and_diagnostics_equal=True,no_producer_interval_DP_or_prior_imports=True,before_new_source_preparation=True));print(load(out/'summary.json'))
