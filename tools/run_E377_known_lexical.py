from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E376_joint_lexical_constraints import solve
reg=load('data/metadata/E377_preregistration.json');freeze=load('data/metadata/E377_case_freeze.json');verify_bindings(reg['bindings']);verify_bindings(freeze['bindings']);start=time.perf_counter();voc=load('results/E377/v1/fitting_vocabularies.json');runs=load('results/E377/v1/cipher_runs.json')
R=Path('results/E377/v1/solver_outputs');assert not R.exists();R.mkdir();progress=[]
for run in runs:
    words=[e['word'] for e in voc[run['view']] if e['word']!=run['omitted_word']];res=solve(run['queries'],words,reg['solution_cap'],reg['node_cap']);p=R/(run['run_id']+'.json');assert not p.exists();dump(p,dict(run_id=run['run_id'],result=res));progress.append(dict(run_id=run['run_id'],status=res['status'],solutions_found=res['solution_count_found'],nodes=res['nodes'],seconds=time.perf_counter()-start));dump(Path('results/E377/v1/producer_checkpoint.json'),dict(completed_runs=len(progress),last_run_id=run['run_id'],seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['math_seconds_cap']
dump(Path('results/E377/v1/producer_summary.json'),dict(runs=len(progress),complete=sum(r['status']=='COMPLETE' for r in progress),censored=sum(r['status']=='CENSORED' for r in progress),seconds=time.perf_counter()-start,solver_not_given_truth_file=True));dump(Path('results/E377/v1/run_progress.json'),progress);assert sum(p.stat().st_size for p in Path('results/E377').rglob('*') if p.is_file())<reg['artifact_cap_bytes'];print(load('results/E377/v1/producer_summary.json'))
