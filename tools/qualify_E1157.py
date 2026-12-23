"""Finite probability checks and invented fifty-leaf arithmetic cost; no data reads."""
import sys,time,math,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1151_io import write
from src.statistics.cohort_shape_calibration import bootstrap
from tools.E1157_oracle import bootstrap as oracle_bootstrap

def main():
    test=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_cohort_shape_calibration.py'));assert test.wasSuccessful();gs=[dict(group=f'owned_{f}_{j}',fold=f,observed_words=10+j,class_log_sums=dict(A=-float(3+j),B=-float(4+(j+f)%3)),common_count_log_probability=-5.) for f in range(5) for j in range(10)];pi={str(f):str((f+4)/10) for f in range(5)};timings={}
    for phase,func in [('producer',bootstrap),('auditor',oracle_bootstrap)]:
        start=time.monotonic();func(gs,pi,1157998);seconds=time.monotonic()-start;forecast=2*seconds+30;timings[phase]=dict(invented_groups=50,replicates=2000,seconds=seconds,forecast_seconds=forecast,passed=forecast<240)
    write('data/metadata/E1157_qualification.json',dict(tests=test.testsRun,timings=timings,feasible=all(x['passed'] for x in timings.values()),source_free=True));print('E1157qualified',timings,flush=True)
if __name__=='__main__':main()
