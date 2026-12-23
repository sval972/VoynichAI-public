from pathlib import Path
import sys,random,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.partial_map_consensus import forecast_partial_disjunction
from tools.E708_full_completion_oracle import independent_forecast
for n in ['preregistration','qualification_code_freeze']:verify_bindings(load('data/metadata/E708_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_partial_map_consensus.py');t=unittest.TextTestRunner().run(suite);assert t.wasSuccessful();rng=random.Random(708);records=[];fullkeys=0;forced=0;emissions=0
for ci in range(512):
    A=rng.randint(2,4);alphabet=list('ABCD'[:A]);scope=['u'+str(i) for i in range(rng.randint(1,A))];maps=[]
    for j in range(rng.randint(0,3)):
        subset=rng.sample(scope,rng.randint(0,len(scope)));maps.append(dict(zip(subset,rng.sample(alphabet,len(subset)),strict=True)))
    units=[rng.choice(scope) for _ in range(rng.randint(1,8))];result=forecast_partial_disjunction(units,maps,alphabet,scope);oracle,n=independent_forecast(units,maps,alphabet,scope);assert result==oracle
    records.append(dict(case=ci,units=units,maps=maps,alphabet=alphabet,observed_scope=scope,result=result,distinct_full_completions=n));fullkeys+=n;forced+=sum(p['conditional_unique_uncovered'] for p in result['positions']);emissions+=sum(p['status']=='EMIT' for p in result['positions'])
out=Path('results/E708/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_questions.jsonl.gz',records);dump(out/'summary.json',dict(all_complete=True,fixtures=t.testsRun,cases=512,distinct_full_key_instances=fullkeys,conditional_unique_uncovered_not_emitted=forced,explicit_consensus_emission_instances=emissions,before_selected_source_values=True));print(load(out/'summary.json'))
