from pathlib import Path
from itertools import product
from fractions import Fraction as F
from math import prod
import sys,time,unittest,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E326_control_spec import CASES,THRESHOLDS,ALPHA
from src.statistics.composite_profile_refusal import family_refusal
from tools.E282_process_memory import memory
T=time.perf_counter();reg=load('data/metadata/E326_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E326/v1');assert not R.exists();R.mkdir(parents=True)
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_E326_composite_refusal');test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful() and test.testsRun==12
dump(R/'fixtures.json',dict(tests=12,failures=0,errors=0,pass_=True));nodes=0
for ci,case in enumerate(CASES):
    rows=[];profiles=case['rows'];width=len(profiles[0])
    for n in range(case['length']+1):
        for obs in product(range(width),repeat=n):
            records=[family_refusal(profiles,obs,t,ALPHA) for t in THRESHOLDS]
            null=[prod((row[i] for i in obs),start=F(1)) for row in profiles]
            rows.append(dict(observations=obs,null_likelihoods=null,refusal_records=records));nodes+=1
    savegz(R/f'case_{ci}.jsonl.gz',encode(rows));dump(R/'progress.json',dict(cases_complete=ci+1,nodes=nodes,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
assert nodes==982;elapsed=time.perf_counter()-T;mem=memory();dump(R/'producer_summary.json',dict(nodes=nodes,scientific_fixtures=12,seconds=elapsed,memory=mem,operational=elapsed<=300 and mem['peak_working_set_bytes']<512*2**20,registration_sha256=sha('data/metadata/E326_preregistration.json')));print('982 refusal nodes saved; no native corpus')
