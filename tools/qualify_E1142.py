"""No metadata values: exact profile controls and fixed two-component forecasts."""
import sys,time,json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.persistent_profiles import build_profiles,raw_score,mixtures
from src.statistics.productive_q_words import StoppedUnits
from src.statistics.word_budget_sampling import ConditionalWordSampler
from src.statistics.eligible_line import FrozenRows
from tools.E1131_sampling_oracle import SamplingOracle
from tools.E1142_profile_oracle import fit_components,integrated

assert not (R/'results/E1142/v1').exists();suite=unittest.TestSuite()
for pattern in ('test_word_budget_sampling.py','test_persistent_profiles.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pattern))
tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful();gs=tuple('abcdefghijklmnopqrstuvxyz');rows=[];teacher={}
for i in range(80):
    group=f'invented{i}';teacher[group]='A' if i%2==0 else 'B';words=[''.join(gs[(i*3+j*2+k)%25] for k in range(5)) for j in range(8)];rows.append(dict(group=group,original_line=' '.join(words)))
snapshot=StoppedUnits([(tuple(r['original_line']),'LINE') for r in rows],(*gs,' '),forbidden_first=' ').snapshot();line=' '.join(['abcde']*8);results={}
for phase,builder,cls in (('producer',build_profiles,ConditionalWordSampler),('auditor',fit_components,SamplingOracle)):
    t=time.monotonic()
    for _ in range(10):
        fit=builder(snapshot,rows,teacher);engines={c:cls(fit['models'][c]) for c in ('A','B')};laws={c:FrozenRows(fit['models'][c]) for c in ('A','B')}
        for engine in engines.values():engine.word_log(64)
    buildseconds=time.monotonic()-t;t=time.monotonic()
    for _ in range(2000):
        if phase=='producer':ell={c:raw_score(laws[c],line)['raw_log_probability']-engines[c].word_log(8) for c in ('A','B')};mixtures([ell],fit['prior_A_exact'])
        else:ell={c:engines[c].direct(line,8) for c in ('A','B')};integrated([ell],fit['prior_A_exact'])
    scoreseconds=time.monotonic()-t;forecast=1.5*(buildseconds+scoreseconds*2257/2000);results[phase]=dict(ten_two_component_kernels_maxK64_seconds=buildseconds,invented_fit_lines=80,glyph_alphabet=25,target_glyphs=40,target_words=8,target_lines_scored=2000,score_seconds=scoreseconds,forecast_seconds=forecast,feasible=forecast<=750);print(phase,results[phase],flush=True)
x=dict(sourcefree=True,tests=tests.testsRun,metadata_decompressions=0,native_directory_absent=True,phases=results,forecast_output_bytes=2257*13000+500000,feasible=all(p['feasible'] for p in results.values()) and 2257*13000+500000<=33554432)
with (R/'data/metadata/E1142_qualification.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(x),flush=True)
