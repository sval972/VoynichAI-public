"""Timing only on invented dense arrays; no manuscript parameter/query reads."""
import sys,time,unittest
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1151_io import write
from src.statistics.profile_renaming import Objective
from tools.E1154_oracle import DenseObjective

def main():
    suite=unittest.TestSuite()
    for pattern in ('test_profile_renaming.py','test_noninitial_projection.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pattern))
    test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful();g=25;n=28;rng=np.random.Generator(np.random.PCG64(1154009));logs=rng.normal(size=(n,n,n));dense=rng.integers(1,4,size=(n,n,n)).astype(float);terms=np.array(list(np.ndindex(n,n,n)),dtype=np.int64);ws=dense.reshape(-1);objects={'producer':Objective(logs,terms,ws,g),'auditor':DenseObjective(logs,dense,g)};timings={};key=list(range(g))
    for phase,obj in objects.items():
        start=time.monotonic()
        for repeat in range(200):
            new=key[:];a=repeat%25;b=(a+1+repeat//25)%25
            if a==b:b=(b+1)%25
            new[a],new[b]=new[b],new[a];obj.score(new)
        seconds=time.monotonic()-start;forecast=seconds/200*310000*1.5+30;timings[phase]=dict(seconds=seconds,scoring_calls=200,worst_native_calls=310000,forecast_seconds=forecast,passed=forecast<750)
    write('data/metadata/E1154_qualification.json',dict(timings=timings,feasible=all(v['passed'] for v in timings.values()),invented_arrays_only_not_writing_models=True,glyphs=25,fixed_symbols=3,dense_terms=n**3,tests=test.testsRun));print('E1154qualification',timings,flush=True)
if __name__=='__main__':main()
