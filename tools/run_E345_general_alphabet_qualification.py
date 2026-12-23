from pathlib import Path
from math import log
import sys,time,unittest,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E345_natural_MAP_spec import *
from src.statistics.log_conditional_edit_MAP import LogConditionalEditModel
from src.statistics.rational_projected_edit_model import RationalProjectedEditModel
T=time.perf_counter();reg=load('data/metadata/E345_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E345/math_v1');assert not R.exists();R.mkdir(parents=True)
t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E345_general_alphabet_MAP'));assert t.wasSuccessful() and t.testsRun==8;dump(R/'fixtures.json',dict(tests=8,failures=0,errors=0,pass_=True))
cases=[];histories=[]
for name,rows in PROFILES.items():
 m=LogConditionalEditModel(rows,ALPHABET);p=RationalProjectedEditModel(m.rows,ALPHABET)
 for x in PREVIOUS:
  for y in TARGETS:cases.append(dict(profile=name,previous=x,target=y,posterior=m.posterior(x,y),projected_rows=p.projected_rows,projection_receipt=p.projection_receipt,projected_word=p.word_probability(x,y)))
 for dataset,records in DATASETS.items():
  for w in (F(1),FITTED_EDIT_WEIGHT):
   new,h=m.fit(records,ITERATIONS,w,[log(background(x,y)) for x,y in records]);histories.append(dict(profile=name,dataset=dataset,weight=w,initial=m.rows,history=h,final=new.rows))
savegz(R/'cases.jsonl.gz',encode(cases));dump(R/'histories.json',encode(histories));assert len(cases)==72 and len(histories)==18 and time.perf_counter()-T<MATH_SECONDS;dump(R/'producer_summary.json',dict(status='complete_ungraded',cases=72,histories=18,updates=288,seconds=time.perf_counter()-T,no_natural_fitting_yet=True));print('72 general-alphabet cases and288 updates saved before natural fitting')
