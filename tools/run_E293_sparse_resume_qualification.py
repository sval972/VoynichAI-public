from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E285_control_spec import CASES,FIT_PRIOR
from tools.E285_independent_reference import enumerate_paths
from src.statistics.sparse_spelling_rule_channel import SparseRuleDecoder
from src.statistics.resumable_sparse_rule_fit import continue_sparse_fit
T=time.perf_counter();O=Path('results/E293/v1');reg=load('data/metadata/E293_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True);suite=unittest.defaultTestLoader.discover('tests',pattern='test_resumable_sparse_rule_fit.py');f=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==10
rows=[]
for ci,case in enumerate(CASES):
    counts=defaultdict(F)
    for word,p in FIT_PRIOR:
        for raw,(q,c,r,b) in enumerate_paths(word,case['units'],2,case['rules'],case['background'],case['weights'])[0].items():counts[raw]+=1000*p*q
    data=sorted(counts.items());dump(O/f'case_{ci}_data.json',encode(dict(prior=FIT_PRIOR,observations=data,exact_expected_counts=True)))
    def decoder():return SparseRuleDecoder(FIT_PRIOR,case['units'],2,case['rules'],case['background'])
    original=decoder().fit(data,60);uninterrupted=continue_sparse_fit(decoder(),data,60);assert original==uninterrupted;prefix=[];cuts=[]
    for budget in [7,23,60]:
        result=continue_sparse_fit(decoder(),data,budget,prefix);path=O/f'case_{ci}_cut_{budget}.json';dump(path,result['trace']);prefix=load(path);assert prefix==result['trace'];cuts.append(dict(iterations=budget,path=path.as_posix(),sha256=sha(path)))
    assert result==original;savegz(O/f'case_{ci}_fits.jsonl.gz',[encode(dict(original=original,uninterrupted=uninterrupted,segmented=result))]);rows.append(dict(case=ci,observations=len(data),total_expected_count=1000,cuts=cuts,all_execution_fields_equal_exactly=True,seconds=time.perf_counter()-T));dump(O/'progress.json',rows);print(rows[-1],flush=True)
    if time.perf_counter()-T>600:raise RuntimeError('registered ten-minute source-free cap')
dump(O/'cases.json',rows);dump(O/'summary.json',dict(cases=4,scientific_fixtures=10,EM_updates_each=60,checkpoint_cuts=[7,23,60],all_execution_fields_equal_exactly=True,source_free_only=True,qualification_requires_independent_audit=True,seconds=time.perf_counter()-T));print(dict(status='producer complete'))
