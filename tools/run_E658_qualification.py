from pathlib import Path
import sys,itertools,unittest,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.fixed_partial_word_reading import candidate_reading
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E658_'+n+'.json')['bindings'])
out=Path('results/E658/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False)
tr=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_fixed_partial_word_reading.py'));assert tr.wasSuccessful()
codes=['0','1','00','01','10','11'];partials=[[]]+[[[u,c]] for u in [0,1] for c in codes]+[[[0,a],[1,b]] for a,b in itertools.permutations(codes,2)]
words=[list(w) for n in range(1,5) for w in itertools.product([0,1],repeat=n)];raws=[''.join(w) for n in range(1,7) for w in itertools.product('01',repeat=n)]
rows=[];counts={};start=time.monotonic()
for p in partials:
    for raw in raws:
        results=[candidate_reading(w,raw,[0,1],['0','1'],p) for w in words]
        rows.append(dict(partial=p,raw=raw,word_results=results))
savegz(out/'questions.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=tr.testsRun,candidate_questions=len(rows)*len(words),partial_raw_pairs=len(rows),seconds=time.monotonic()-start));print(dict(questions=len(rows)*len(words)))

