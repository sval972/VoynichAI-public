from pathlib import Path
from collections import Counter
import sys,random,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.frozen_literal_forecast import forecast_literals
from tools.E705_independent_literal_prediction import direct_forecast
for n in ['preregistration','qualification_code_freeze']:verify_bindings(load('data/metadata/E705_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_frozen_literal_forecast.py');assert suite.countTestCases()==24 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rng=random.Random(705);rows=[];counts=Counter();forced=0
for ci in range(512):
    A=rng.randint(2,4);alphabet=list('ABCD'[:A]);n=rng.randint(1,A);scope=[f'k{i}' for i in range(n)];keys=[dict(zip(scope,rng.sample(alphabet,n),strict=True)) for _ in range(rng.randint(1,3))];new=[f'new{i}' for i in range(rng.randint(0,A-n))];observed=rng.sample(scope,rng.randint(0,n))+new
    if not observed:observed=[rng.choice(scope)]
    units=observed+[rng.choice(observed) for _ in range(rng.randint(0,8))];rng.shuffle(units)
    for mode in ['OBSERVED_ONLY','SINGLE_REMAINDER_EXTENSION']:
        result=forecast_literals(units,keys,alphabet,mode);independent=direct_forecast(units,keys,alphabet,mode);assert result==independent;rows.append(dict(case=ci,units=units,saved_keys=keys,alphabet=alphabet,mode=mode,result=result));counts.update(p['status'] for p in result['positions']);forced+=len(result['forced_extensions'])
out=Path('results/E705/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_forecast_questions.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,fixtures=24,base_cases=512,mode_questions=len(rows),position_status_counts=dict(counts),conditional_extension_certificates=forced,all_independent_full_completion_consensus_equal=True,before_new_future_source_values=True));print(load(out/'summary.json'))
