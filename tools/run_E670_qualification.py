from pathlib import Path
import sys,unittest,itertools,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E670_inputs import toy,sequences
from src.corpus.local_neighborhoods import compare_neighborhoods
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E670_'+n+'.json')['bindings'])
out=Path('results/E670/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_local_neighborhoods.py');assert suite.countTestCases()==14
tr=unittest.TextTestRunner(verbosity=2).run(suite);assert tr.wasSuccessful()
rows=[];start=time.monotonic()
for i,(a,b) in enumerate(itertools.product(sequences(),repeat=2)):rows.append(dict(case_id=i,source=a,other=b,result=compare_neighborhoods(toy(a),toy(b))))
assert len(rows)==14400;savegz(out/'cases.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=14,pairs=len(rows),seconds=time.monotonic()-start));print(dict(pairs=len(rows)))
