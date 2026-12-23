from pathlib import Path
import sys,itertools,unittest,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.partial_map_prediction import predict_word
verify_bindings(load('data/metadata/E657_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E657_code_freeze.json')['bindings'])
out=Path('results/E657/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_partial_map_prediction.py'));assert r.wasSuccessful()
codes=['0','1','00','01','10','11'];words=[''.join(w) for n in range(1,5) for w in itertools.product('ab',repeat=n)]
partials=[[]]+[[[u,c]] for u in [0,1] for c in codes]+[[[0,a],[1,b]] for a,b in itertools.permutations(codes,2)]
rows=[]
for p in partials:
    for a,b in itertools.permutations(codes,2):
        t=[[0,a],[1,b]];rows.append(dict(partial=p,teacher=t,results=[dict(word=w,result=predict_word(w,['a','b'],[0,1],p,t)) for w in words]))
savegz(out/'all_questions.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=r.testsRun,map_pairs=len(rows),word_questions=len(rows)*len(words),seconds=time.monotonic()-start));print(dict(map_pairs=len(rows),word_questions=len(rows)*len(words)))

