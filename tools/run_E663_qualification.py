from pathlib import Path
import sys,itertools,unittest,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.observed_crib_recovery import recover_observed
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E663_'+n+'.json')['bindings'])
out=Path('results/E663/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False)
tr=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_observed_crib_recovery.py'));assert tr.wasSuccessful()
unitwords=[list(w) for n in range(1,4) for w in itertools.product([0,1],repeat=n)];texts=[''.join(w) for n in range(1,5) for w in itertools.product('ab',repeat=n)]
rng=random.Random(663);two=[([rng.choice(unitwords),rng.choice(unitwords)],[rng.choice(texts),rng.choice(texts)]) for _ in range(128)];rows=[]
for L in [1,2,4]:
    cases=[([w],[text]) for w in unitwords for text in texts]+two
    for ws,ts in cases:rows.append(dict(case_id=f'Q{len(rows):04}',encoded=ws,plaintext=ts,L=L,result=recover_observed(ws,ts,[0,1],['a','b'],L,max_nodes=1000000,max_solutions=10000)))
assert len(rows)==1644;savegz(out/'all_questions.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=tr.testsRun,questions=1644));print(dict(questions=1644))

