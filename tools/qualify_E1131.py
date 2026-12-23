"""Source-free fixed test/cost gate; never opens a native model/source."""
import sys,time,json,unittest,platform
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.continuous_line import ContinuousLine
from src.statistics.word_budget_sampling import ConditionalWordSampler,draw_k
from tools.E1131_sampling_oracle import SamplingOracle
def main():
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_word_budget_sampling.py'));assert tests.wasSuccessful()
    gs=tuple('abcdefghijklmnopqrstuvxyz');snap=ContinuousLine(['ab cd ef gh ij','kl mn op qr st','uv xy za bc de'],gs).lm.snapshot()
    start=time.monotonic()
    for _ in range(10):engine=ConditionalWordSampler(snap)
    kernel_seconds=time.monotonic()-start;begin=time.monotonic();bytes_seen=0;maxlog=0.;maxk=0
    for model in range(2):
        rng=np.random.Generator(np.random.PCG64(1131990+model));lam=None
        for i in range(1000):
            if model==1 and i%10==0:lam=float(rng.gamma(2.,4.))
            value,k=draw_k(rng,8.,lam);x=engine.sample(rng,k);maxlog=max(maxlog,abs(x['conditional_log_probability']-engine.log_probability(x['line'],k)));bytes_seen+=len(json.dumps(x))+250;maxk=max(maxk,k)
    sample_seconds=time.monotonic()-begin;forecast=1.5*(kernel_seconds+sample_seconds*176046/2000);output_forecast=bytes_seen*176046/2000
    begin=time.monotonic();oracle=SamplingOracle(snap);oracle.ensure(maxk);oracle_seconds=time.monotonic()-begin
    reg=json.loads((R/'data/metadata/E1131_preregistration.json').read_text());feasible=forecast<=reg['qualification_forecast_cap'] and output_forecast<=reg['output_cap_bytes'] and maxlog<=1e-8
    result=dict(source_free=True,native_directory_absent=not (R/'results/E1131/v1').exists(),tests=tests.testsRun,kernel_seconds_ten=kernel_seconds,sampling_seconds_2000=sample_seconds,forecast_seconds=forecast,forecast_bytes=output_forecast,feasible=feasible,max_density_residual=maxlog,max_transition_residual=engine.max_transition_residual,oracle_seconds_to_max_sampledK=oracle_seconds,max_sampledK=maxk,numpy=np.__version__,python=platform.python_version())
    with (R/'data/metadata/E1131_qualification.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
