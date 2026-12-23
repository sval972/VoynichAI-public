from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E670_inputs import toy,sequences
from tools.E670_independent_neighborhoods import expected
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E670_'+n+'.json')['bindings'])
check_guard('E670_NEIGHBORHOOD_QUALIFICATION');out=Path('results/E670/v1/QUALIFICATION');s=load(out/'summary.json');assert s['all_complete'] and s['fixtures']==14 and s['pairs']==14400
n=0
for i,(row,(a,b)) in enumerate(zip(read(out/'cases.jsonl.gz'),itertools.product(sequences(),repeat=2),strict=True)):
    assert row['case_id']==i and row['source']==a and row['other']==b and row['result']==expected(toy(a),toy(b));n+=1
assert n==14400;dump(out/'independent_audit.json',dict(all_complete=True,fixtures=14,pairs=n,no_matching_producer_import=True));print(dict(pairs=n))
