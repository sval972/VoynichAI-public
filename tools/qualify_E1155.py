"""Invented length work timing plus established array-build forecast; no native reads."""
import sys,time,unittest
from pathlib import Path
from types import SimpleNamespace
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1151_io import load,write
from src.statistics.word_budget_sampling import fixture_arrays
from src.statistics.noninitial_projection import kernel
from src.statistics.invariant_wordshape import forward
from tools.E1155_oracle import backward

def main():
    test=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_invariant_wordshape.py'));assert test.wasSuccessful();e=fixture_arrays(25);k=kernel(e);r=SimpleNamespace(n=e.g,gs=e.gs,glyph=e.glyph,space=e.space,end=e.end,post=e.jump);ls=[4]*63;timings={}
    for phase,function,arg in [('producer',forward,e),('auditor',backward,r)]:
        start=time.monotonic()
        for repeat in range(30):result=function(arg,k,ls,64)
        seconds=time.monotonic()-start;old=load('data/metadata/E1153_qualification.json')['timings'][phase]['forecast_seconds'];forecast=seconds/(30*result['propagation_steps'])*500000*1.5+old;timings[phase]=dict(seconds=seconds,repetitions=30,steps_per_repetition=result['propagation_steps'],new_propagation_step_cap=500000,reused_E1153_build_forecast_seconds=old,forecast_seconds=forecast,passed=forecast<750)
    write('data/metadata/E1155_qualification.json',dict(feasible=all(v['passed'] for v in timings.values()),timings=timings,tests=test.testsRun,invented_only=True,glyphs=25,K=64));print('E1155qualification',timings,flush=True)
if __name__=='__main__':main()
