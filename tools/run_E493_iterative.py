from pathlib import Path
import sys,time,subprocess,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_dictionary_iterative import infer_iterative
from src.statistics.unit_expansion_dictionary_on_demand import infer_on_demand
p=load('data/metadata/E493_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E493/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_dictionary_iterative'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0;count=int(re.search(r'Ran (\d+) tests',q.stderr).group(1));rows=[]
base=dict(max_expansion=2,max_nodes=500000,max_word_checks=500000,max_solutions=1000)
for c in load('results/E491/v1/cases.json'):
 r=infer_iterative(**c['input'],**{**base,**c.get('overrides',{})});assert r==c['result'];rows.append(dict(arm=c['arm'],input=c['input'],result=r))
dump(o/'toy_cases.json',rows);known=[]
for i in range(12):
 c=load('results/E492/v1/case_'+str(i).zfill(2)+'.json');r=infer_iterative(c['input']['encoded'],c['input']['vocabulary'],**p['known_bounds']);assert r==c['result'];known.append(dict(case=i,exact_conformance=True,nodes=r['nodes'],word_checks=r['word_checks']))
dump(o/'known_regression.json',known)
assert sys.getrecursionlimit()==p['recursion_limit'];stress=infer_iterative([[0]]*p['stress_rows'],['ab'],max_expansion=2,max_solutions=1000);old='UNKNOWN_NO_DEPTH_FAILURE'
try:infer_on_demand([[0]]*p['stress_rows'],['ab'],max_expansion=2,max_solutions=1000)
except RecursionError:old='EXPECTED_RECURSION_ERROR'
assert sys.getrecursionlimit()==p['recursion_limit'];dump(o/'stress.json',dict(recursion_limit=p['recursion_limit'],rows=p['stress_rows'],iterative_result=stress,original_recursive_outcome=old))
dump(o/'summary.json',dict(status='pass_execution',fixtures=count,toy_cases=12,known_regressions=12,deep_stress_rows=p['stress_rows'],original_recursive_outcome=old,body_seconds=time.monotonic()-start,no_new_natural_native_data=True));print(load(o/'summary.json'))
