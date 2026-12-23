from pathlib import Path
from math import log
import sys,time,unittest,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E343_log_MAP_spec import *
from tools.E282_process_memory import memory
from src.statistics.log_conditional_edit_MAP import LogConditionalEditModel
T=time.perf_counter();reg=load('data/metadata/E343_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E343/v1');assert not R.exists();R.mkdir(parents=True)
t=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E343_log_conditional_MAP'));assert t.wasSuccessful() and t.testsRun==14;dump(R/'fixtures.json',dict(tests=14,failures=0,errors=0,pass_=True))
cases=[];updates=[];histories=[];stress=[]
for name,params in PROFILES.items():
 old=LogConditionalEditModel(params)
 for x in words(2):
  for y in words(3):cases.append(dict(profile=name,previous=x,target=y,**old.posterior(x,y)))
 for dataset,pairs in DATASETS.items():
  bg=[log(float(background(x,y))) for x,y in pairs]
  for mode,w in MODES.items():
   new,details=old.step(pairs,w,bg);updates.append(dict(profile=name,dataset=dataset,mode=mode,new_rows=new.rows,details=details,objective_before=old.objective(pairs,w,bg),objective_after=new.objective(pairs,w,bg)))
 savegz(R/'posterior_cases.jsonl.gz',cases);savegz(R/'one_step_updates.jsonl.gz',updates);dump(R/'progress.json',dict(profiles_complete=len({r['profile'] for r in cases}),posterior_cases=len(cases),one_step_updates=len(updates),seconds=time.perf_counter()-T));assert time.perf_counter()-T<=180
for dataset,pairs in DATASETS.items():
 for mode,w in MODES.items():
  initial=LogConditionalEditModel(PROFILES['UNIFORM']);bg=[log(float(background(x,y))) for x,y in pairs];fitted,h=initial.fit(pairs,ITERATIONS,w,bg);histories.append(dict(dataset=dataset,mode=mode,iterations=ITERATIONS,history=h,final_rows=fitted.rows));savegz(R/'iterative_histories.jsonl.gz',histories);dump(R/'progress.json',dict(histories_completed=len(histories),iterative_updates=sum(len(r['history']) for r in histories),seconds=time.perf_counter()-T));assert time.perf_counter()-T<=180
for i,(x,y) in enumerate(STRESS):
 stress.append(dict(index=i,previous=x,target=y,**LogConditionalEditModel(EXTREME).posterior(x,y)));savegz(R/'stress_cases.jsonl.gz',stress);assert time.perf_counter()-T<=180
assert (len(cases),len(updates),len(histories),len(stress))==(315,36,12,3);size=sum(p.stat().st_size for p in R.glob('*'));assert size<=100*2**20
dump(R/'producer_summary.json',dict(status='complete_ungraded',posterior_cases=315,one_step_updates=36,iterative_histories=12,iterative_updates=192,stress_cases=3,scientific_fixtures=14,seconds=time.perf_counter()-T,result_bytes=size,memory=memory(),no_corpus_or_native_access=True,binary64_approximate_not_exact=True,fixed_iterations_not_convergence=True,registration_sha256=sha('data/metadata/E343_preregistration.json')));print('315 log posteriors/36one-step comparisons/192fixed updates/3stress cases saved')
