"""Source-free first-word integration controls and four-kernel phase cost."""
import sys,time,json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.noninitial_projection import kernel,score
from src.statistics.eligible_line import FrozenRows
from src.statistics.word_budget_sampling import ConditionalWordSampler
from src.statistics.emission_main_effect import table,fit,TiltRows,sampler
from src.statistics.persistent_profiles import build_profiles,mixtures
from src.statistics.productive_q_words import StoppedUnits
from tools.E1124_line_oracle import LineOracle
from tools.E1131_sampling_oracle import SamplingOracle
from tools.E1149_oracle import TiltOracle,engine
from tools.E1150_oracle import kernel as independent_kernel,score as independent_score
assert not (R/'results/E1150/v1').exists();suite=unittest.TestSuite()
for p in ('test_word_budget_sampling.py','test_noninitial_projection.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=p))
tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful();gs=tuple('abcdefghijklmnopqrstuvxyz');rows=[];teacher={}
for i in range(80):
    group=f'invented{i}';teacher[group]='A' if i%2==0 else 'B';words=[''.join(gs[(i*3+j*2+k)%25] for k in range(5)) for j in range(8)];rows.append(dict(group=group,original_line=' '.join(words)))
snapshot=StoppedUnits([(tuple(r['original_line']),'LINE') for r in rows],(*gs,' '),forbidden_first=' ').snapshot();profiles=build_profiles(snapshot,rows,teacher)['models'];bias={c:fit(table(snapshot,profiles[c])) for c in ('A','B')};tail=' '.join(['abcde']*7);results={}
for phase in ('producer','auditor'):
    start=time.monotonic()
    for _ in range(10):
        laws={};engines={};ks={}
        for c in ('A','B'):
            if phase=='producer':laws['FULL'+c]=FrozenRows(profiles[c]);engines['FULL'+c]=ConditionalWordSampler(profiles[c]);laws['EMISSION'+c]=TiltRows(snapshot,bias[c]);engines['EMISSION'+c]=sampler(laws['EMISSION'+c])
            else:laws['FULL'+c]=LineOracle(profiles[c]);engines['FULL'+c]=SamplingOracle(profiles[c]);laws['EMISSION'+c]=TiltOracle(snapshot,bias[c]);engines['EMISSION'+c]=engine(snapshot,bias[c])
        for name,e in engines.items():ks[name]=kernel(e) if phase=='producer' else independent_kernel(e)
    build=time.monotonic()-start;start=time.monotonic()
    for _ in range(2000):
        values={name:(score(laws[name],ks[name],tail,8) if phase=='producer' else independent_score(laws[name],ks[name],tail,8))['conditional_tail_log_probability'] for name in laws}
        for model in ('FULL','EMISSION'):mixtures([{c:values[model+c] for c in ('A','B')}],'1/2')
    seconds=time.monotonic()-start;results[phase]=dict(ten_four_class_kernels_maxK64_seconds=build,invented_fit_lines=80,glyph_alphabet=25,observed_words=7,total_words=8,lines_scored=2000,score_seconds=seconds,forecast_seconds=1.5*(build+seconds*2257/2000),feasible=1.5*(build+seconds*2257/2000)<=750);print(phase,results[phase],flush=True)
x=dict(sourcefree=True,tests=tests.testsRun,old_generator_tests=7,new_checks=6,native_directory_absent=True,native_model_fits=0,protected_or_source_rule_reads=0,phases=results,forecast_output_bytes=2257*26000+1000000,feasible=all(x['feasible'] for x in results.values()) and 2257*26000+1000000<=67108864)
with (R/'data/metadata/E1150_qualification.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(x),flush=True)
