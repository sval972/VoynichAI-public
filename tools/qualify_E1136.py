"""Source-free dimensioned conditional-mask test/cost gate; native inputs unopened."""
import sys,time,json,random,math,unittest,platform
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.conditional_mask_sampling import BinaryCountBridge,gap_potentials
def main():
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_conditional_mask_sampling.py'));assert tests.wasSuccessful()
    gap=gap_potentials([.12+.02*(i%3) for i in range(45)]);cont=([[[math.log(.88-.01*(i%5)),math.log(.12+.01*(i%5))],[math.log(.65),math.log(.35)]] for i in range(45)],[math.log(.2),math.log(.3)])
    start=time.monotonic()
    # Each synthetic line needs BOTH rival plans: conservative4514builds/2257lines.
    for _ in range(2257):engines=[BinaryCountBridge(m,t,8) for m,t in (gap,cont)]
    builds=time.monotonic()-start;begin=time.monotonic();nbytes=0;maxdensity=0.;maxmass=0.
    for mi,e in enumerate(engines):
        rng=random.Random(1136990+mi)
        for _ in range(2000):
            x=e.sample(rng);nbytes+=len(json.dumps(x))+350;maxdensity=max(maxdensity,x['trace_residual']);maxmass=max(maxmass,x['max_transition_mass_residual'])
    samples=time.monotonic()-begin;forecast=1.5*(builds+samples*176046/4000);outforecast=nbytes*176046/4000;reg=json.loads((R/'data/metadata/E1136_preregistration.json').read_text());feasible=forecast<=reg['qualification_forecast_cap'] and outforecast<=reg['output_cap_bytes']
    result=dict(source_free=True,tests=tests.testsRun,synthetic_lines=2257,model_plans_built=4514,gaps=45,required_cuts=8,build_seconds=builds,sampled_masks=4000,sampling_seconds=samples,forecast_seconds=forecast,forecast_bytes=outforecast,feasible=feasible,max_density_residual=maxdensity,max_transition_mass_residual=maxmass,native_directory_absent=not (R/'results/E1136/v1').exists(),python=platform.python_version())
    with (R/'data/metadata/E1136_qualification.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
