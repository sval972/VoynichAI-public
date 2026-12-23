from pathlib import Path
from fractions import Fraction as F
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode
from tools.E342_conditional_edit_spec import *
from tools.E282_process_memory import memory
from src.statistics.conditional_edit_expected_counts import ConditionalEditParameters
T=time.perf_counter();reg=load('data/metadata/E342_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E342/v1');assert not R.exists();R.mkdir(parents=True)
t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E342_conditional_edit_expected_counts'));assert t.wasSuccessful() and t.testsRun==12;dump(R/'fixtures.json',dict(tests=12,errors=0,failures=0,pass_=True))
records=[];updates=[];derivatives=[]
for name,params in PROFILES.items():
 old=ConditionalEditParameters(params)
 for x in words(2):
  for y in words(3):records.append(dict(profile=name,previous=x,target=y,**old.posterior(x,y)))
 for dataset,pairs in DATASETS.items():
  backgrounds=[background(x,y) for x,y in pairs]
  for mode,weight in MODES.items():
   new,detail=old.map_step(pairs,weight,backgrounds);before=old.objective_power(pairs,weight,backgrounds);after=new.objective_power(pairs,weight,backgrounds)
   updates.append(dict(profile=name,dataset=dataset,mode=mode,pairs=pairs,weight=weight,old_rows=old.rows,new_rows=new.rows,details=detail,objective_before=before,objective_after=after,objective_ratio=after/before))
 for profile,x,y,row in DERIVATIVE_CASES:
  if profile!=name:continue
  p=old.posterior(x,y);a,b=old.labels[row][:2];score=p['counts'][row][a]/params[row][a]-p['counts'][row][b]/params[row][b];derivatives.append(dict(profile=name,previous=x,target=y,row=row,plus=a,minus=b,posterior_score=score,probability_derivative=p['probability']*score))
 savegz(R/'posterior_cases.jsonl.gz',encode(records));savegz(R/'MAP_updates.jsonl.gz',encode(updates));savegz(R/'directional_derivatives.jsonl.gz',encode(derivatives));dump(R/'progress.json',dict(profiles_completed=len({r['profile'] for r in records}),posterior_cases=len(records),MAP_updates=len(updates),derivative_cases=len(derivatives),seconds=time.perf_counter()-T));assert time.perf_counter()-T<=120
assert (len(records),len(updates),len(derivatives))==(315,36,36);size=sum(p.stat().st_size for p in R.glob('*'));assert size<=100*2**20
dump(R/'producer_summary.json',dict(status='complete_ungraded',profiles=3,posterior_cases=315,MAP_updates=36,derivative_cases=36,scientific_fixtures=12,seconds=time.perf_counter()-T,result_bytes=size,memory=memory(),no_corpus_or_native_access=True,not_ML_or_global_optimum=True,registration_sha256=sha('data/metadata/E342_preregistration.json')));print('315 posterior cases /36 one-step MAP updates /36 derivative cases saved')
