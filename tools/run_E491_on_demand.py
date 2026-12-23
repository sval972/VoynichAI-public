from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_dictionary_on_demand import infer_on_demand
p=load('data/metadata/E491_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E491/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_dictionary_on_demand'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 11 tests' in q.stderr
base=dict(max_expansion=2,max_nodes=500000,max_word_checks=500000,max_solutions=1000);rows=[]
for c in p['cases']:rows.append(dict(**c,result=infer_on_demand(**c['input'],**base)))
for name,kw in [('node_cap',dict(max_nodes=1)),('word_cap',dict(max_word_checks=1)),('solution_cap',dict(max_solutions=1))]:
 inp=dict(encoded=[[0]],vocabulary=['a','b']);rows.append(dict(arm=name,input=inp,overrides=kw,result=infer_on_demand(**inp,**{**base,**kw})))
dump(o/'cases.json',rows);dump(o/'summary.json',dict(status='pass_execution',cases=len(rows),complete=sum(r['result']['status']=='COMPLETE' for r in rows),censored=sum(r['result']['status']=='CENSORED' for r in rows),keys=sum(r['result']['solutions_found'] for r in rows),nodes=sum(r['result']['nodes'] for r in rows),word_checks=sum(r['result']['word_checks'] for r in rows),body_seconds=time.monotonic()-start));print(load(o/'summary.json'))
