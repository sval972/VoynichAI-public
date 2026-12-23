"""Necessary scientific tests and one source-free full proposal/cut cost gate."""
import sys,json,time,unittest
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.word_wrap_position import generate,aggregate
from tools.E1145_oracle import generate as independent
from src.statistics.productive_q_words import StoppedUnits
from src.statistics.word_budget_sampling import ConditionalWordSampler
from tools.E1131_sampling_oracle import SamplingOracle
assert not (R/'results/E1145/v1').exists();suite=unittest.TestSuite()
for p in ('test_word_budget_sampling.py','test_word_wrap_position.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=p))
tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful();gs=tuple('abcdefghijklmnopqrstuvxyz');lines=[]
for i in range(80):lines.append(' '.join(''.join(gs[(i*3+j*2+k)%25] for k in range(5)) for j in range(8)))
snapshot=StoppedUnits([(tuple(line),'LINE') for line in lines],(*gs,' '),forbidden_first=' ').snapshot();old=json.loads((R/'data/metadata/E1131_qualification.json').read_text());assert old['feasible'];phases={}
for name,cls,fn in (('producer',ConditionalWordSampler,generate),('auditor',SamplingOracle,independent)):
    engine=cls(snapshot);start=time.monotonic();words=0;short=0
    for i in range(2000):
        rng=np.random.Generator(np.random.PCG64(114500+i));lam=float(rng.gamma(2.,4.));ks=[3+int(rng.poisson(lam)) for _ in range(2)];ids=[{'i':0},{'i':1}]
        for model in ('AMOUNT_CUT','WORD_WRAP'):
            x=fn(engine,np.random.Generator(np.random.PCG64(124500+i)),ids,48,model,ks);aggregate({'g':[r['line'] for r in x['kept']]});short+=len(x['short']);words+=len(x['proposals'])
            for p in x['proposals']:
                direct=engine.log_probability(p['line'],1) if name=='producer' else engine.direct(p['line'],1);assert abs(direct-p['conditional_log_probability'])<=1e-8
    seconds=time.monotonic()-start;phases[name]=dict(invented_groups=2000,paired_line_opportunities=4000,mu=8,W=48,word_proposals=words,short_lines=short,seconds=seconds,forecast_seconds=old['forecast_seconds']+1.5*seconds*88023/4000);print(name,phases[name],flush=True)
x=dict(sourcefree=True,tests=tests.testsRun,old_generator_tests=7,new_checks=5,original_generator_forecast_seconds=old['forecast_seconds'],phases=phases,forecast_output_bytes=88023*1300,native_directory_absent=True,old_generated_body_reads=0,newfit=False,feasible=all(x['forecast_seconds']<=750 for x in phases.values()) and 88023*1300<=134217728)
with (R/'data/metadata/E1145_qualification.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(x),flush=True)
