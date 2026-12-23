from pathlib import Path
import sys,time,unittest,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E344_conditional_MAP_control_spec import POOLS
from tools.E342_conditional_edit_spec import PROFILES,DATASETS,words
from src.statistics.rational_projected_edit_model import RationalProjectedEditModel
from src.statistics.causal_token_edit_probability import EndingContextModel
from src.statistics.causal_token_context_pool import CausalContextPoolPredictor
T=time.perf_counter();reg=load('data/metadata/E344_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E344/math_v1');assert not R.exists();R.mkdir(parents=True)
t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E344_rational_projected_edit'));assert t.wasSuccessful() and t.testsRun==8;dump(R/'fixtures.json',dict(tests=8,failures=0,errors=0,pass_=True))
ending=EndingContextModel('ab').fit(DATASETS['MIXED']);records=[];projection=[]
for name,rows in PROFILES.items():
 projected=RationalProjectedEditModel({r:{k:float(v) for k,v in values.items()} for r,values in rows.items()});projection.append(dict(profile=name,rows=projected.projected_rows,receipt=projected.projection_receipt))
 for pi,pool in enumerate(POOLS):
  predictor=CausalContextPoolPredictor(ending,projected,[p for p,n in pool.items() for i in range(n)])
  for x in words(2):
   for y in words(3):
    out=predictor.probabilities(x,y);records.append(dict(profile=name,pool_index=pi,previous=x,target=y,support=out['support'],word={k:out[k] for k in ('ENDING','LOCAL','POOL')}|{'EDIT':projected.word_probability(x,y)}))
savegz(R/'cases.jsonl.gz',encode(records));dump(R/'projection.json',encode(projection));assert len(records)==630 and time.perf_counter()-T<=120;dump(R/'producer_summary.json',dict(status='complete_ungraded',cases=630,scientific_fixtures=8,seconds=time.perf_counter()-T,no_generated_controls_yet=True));print('630 projected exact-density/pool cases saved before fresh draws')
