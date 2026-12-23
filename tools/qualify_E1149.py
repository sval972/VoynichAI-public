"""Necessary source-free IPF/row/count checks, no actual fitting-data pilot."""
import sys,time,json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.emission_main_effect import table,fit,TiltRows,sampler
from src.statistics.persistent_profiles import build_profiles,raw_score,mixtures
from src.statistics.productive_q_words import StoppedUnits
from tools.E1149_oracle import verify_fit,TiltOracle,engine
assert not (R/'results/E1149/v1').exists();suite=unittest.TestSuite()
for p in ('test_word_budget_sampling.py','test_emission_main_effect.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=p))
tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful();gs=tuple('abcdefghijklmnopqrstuvxyz');rows=[];teacher={}
for i in range(80):
    group=f'invented{i}';teacher[group]='A' if i%2==0 else 'B';words=[''.join(gs[(i*3+j*2+k)%25] for k in range(5)) for j in range(8)];rows.append(dict(group=group,original_line=' '.join(words)))
snapshot=StoppedUnits([(tuple(r['original_line']),'LINE') for r in rows],(*gs,' '),forbidden_first=' ').snapshot();profiles=build_profiles(snapshot,rows,teacher)['models'];line=' '.join(['abcde']*8);results={};frozen=None
for phase in ('producer','auditor'):
    start=time.monotonic()
    for _ in range(10):
        if phase=='producer':frozen={c:fit(table(snapshot,profiles[c])) for c in ('A','B')};laws={c:TiltRows(snapshot,frozen[c]) for c in ('A','B')};engines={c:sampler(laws[c]) for c in ('A','B')}
        else:
            for c in ('A','B'):verify_fit(snapshot,profiles[c],frozen[c])
            laws={c:TiltOracle(snapshot,frozen[c]) for c in ('A','B')};engines={c:engine(snapshot,frozen[c]) for c in ('A','B')}
        for e in engines.values():e.word_log(64)
    build=time.monotonic()-start;start=time.monotonic()
    for _ in range(2000):
        ells={c:(raw_score(laws[c],line)['raw_log_probability'] if phase=='producer' else laws[c].score(line))-engines[c].word_log(8) for c in ('A','B')};mixtures([ells],'1/2')
    score=time.monotonic()-start;results[phase]=dict(ten_two_class_fit_kernel_maxK64_seconds=build,invented_fit_lines=80,glyph_alphabet=25,target_glyphs=40,target_words=8,target_lines_scored=2000,score_seconds=score,forecast_seconds=1.5*(build+score*2257/2000),max_fit_IPF_iterations=max(x['iterations'] for x in frozen.values()),feasible=1.5*(build+score*2257/2000)<=750);print(phase,results[phase],flush=True)
x=dict(sourcefree=True,tests=tests.testsRun,old_generator_tests=7,new_checks=6,native_directory_absent=True,native_bias_fit_or_original_metadata_reads=0,phases=results,forecast_output_bytes=2257*13000+500000,feasible=all(x['feasible'] for x in results.values()) and 2257*13000+500000<=33554432)
with (R/'data/metadata/E1149_qualification.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(x),flush=True)
