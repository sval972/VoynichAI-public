"""Source-free joint-statistic qualification; original generation cost preserved."""
import sys,json,time,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.profile_joint_generation import statistics,densities
assert not (R/'results/E1143/v1').exists()
suite=unittest.TestSuite()
for p in ('test_word_budget_sampling.py','test_profile_joint_generation.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=p))
t=unittest.TextTestRunner(verbosity=2).run(suite);assert t.wasSuccessful()
old=json.loads((R/'data/metadata/E1131_qualification.json').read_text());last=json.loads((R/'data/metadata/E1142_qualification.json').read_text());assert old['feasible'] and last['feasible']
base=2*old['forecast_seconds']+max(x['ten_two_component_kernels_maxK64_seconds'] for x in last['phases'].values());line=' '.join(['abcde']*8);rs=[dict(sample={'k':8},**{'class':'A'},component_log_probabilities={'A':-75.,'B':-80.})]*2;start=time.monotonic()
for _ in range(4000):
    for m in ('GROUP_STYLE','IID_STYLE'):statistics({'g':[line,line]});densities(rs,'2/3','8',m)
seconds=time.monotonic()-start;forecast=base+1.5*seconds*88023/4000;x=dict(sourcefree=True,tests=t.testsRun,old_generator_tests=7,new_checks=5,original_generator_forecast_seconds=old['forecast_seconds'],base_forecast_seconds=base,helper_pairs=4000,helper_seconds=seconds,forecast_seconds=forecast,forecast_output_bytes=176046*650,native_directory_absent=True,metadata_reads=0,old_generated_body_reads=0,feasible=forecast<=750 and 176046*650<=134217728)
with (R/'data/metadata/E1143_qualification.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(x),flush=True)
