"""Reuse frozen original generator qualification plus bounded new statistic cost."""
import sys,time,json,random,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.free_positional_adequacy import position,permute
assert not (R/'results/E1141/v1').exists();suite=unittest.TestSuite()
for pattern in ('test_word_budget_sampling.py','test_free_positional_adequacy.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pattern))
tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful();old=json.loads((R/'data/metadata/E1131_qualification.json').read_text());assert old['feasible'];line=' '.join(['abcde']*8);rng=random.Random(1141);t=time.monotonic()
for _ in range(4000):new,_=permute(line,rng);position(line);position(new)
seconds=time.monotonic()-t;forecast=old['forecast_seconds']+1.5*seconds*88023/4000;x=dict(sourcefree=True,tests=tests.testsRun,old_generator_tests=7,new_checks=4,original_generator_forecast_seconds_unchanged=old['forecast_seconds'],new_helper_pairs=4000,synthetic_glyphs=40,synthetic_words=8,helper_seconds=seconds,forecast_seconds=forecast,forecast_output_bytes=88023*1100,native_directory_absent=True,old_generated_cohort_body_reads=0,feasible=forecast<=750 and 88023*1100<=134217728)
with (R/'data/metadata/E1141_qualification.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(x),flush=True)
