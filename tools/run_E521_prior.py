from pathlib import Path
import sys,itertools,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.segment_character_prior import fit,Prior
p=load('data/metadata/E521_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E521/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_segment_character_prior'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 9 tests' in q.stderr
tests=[''.join(c) for n in range(5) for c in itertools.product('ab',repeat=n)]+['?','a?','\x00'];cases=[]
for pair in itertools.product(p['training_strings'],repeat=2):
 for order in p['orders']:
  m=fit(list(pair),order,p['alpha'],p['tau']);pr=Prior(m);cases.append(dict(training=list(pair),model=m,scores=[dict(text=t,result=pr.score(t,order)) for t in tests]))
assert len(cases)==147 and sum(len(c['scores']) for c in cases)==4998;dump(o/'finite_cases.json',cases);dump(o/'summary.json',dict(status='pass_execution',models=147,scores=4998,fixtures=9,body_seconds=time.monotonic()-start,no_natural_inputs=True));print(load(o/'summary.json'),flush=True)
