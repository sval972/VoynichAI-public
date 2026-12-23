from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_dictionary_forward import infer_forward
p=load('data/metadata/E497_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E497/v2');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_dictionary_forward_v2'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 13 tests' in q.stderr;rows=[]
for c in p['cases']:rows.append(dict(**c,result=infer_forward(**c['input'],**p['bounds'])))
for name,kw in [('node_cap',dict(max_nodes=1)),('word_cap',dict(max_word_checks=1)),('solution_cap',dict(max_solutions=1)),('gate_cap',dict(max_gate_calls=1))]:
 inp=dict(encoded=[[0],[1]],vocabulary=['a','b']);rows.append(dict(arm=name,input=inp,overrides=kw,result=infer_forward(**inp,**{**p['bounds'],**kw})))
inp=dict(encoded=[[0,1,2]],vocabulary=['ab']);rows.append(dict(arm='initial_contradiction',input=inp,result=infer_forward(**inp,**p['bounds'])))
deep=infer_forward([[0]]*1200,['ab'],**p['bounds']);dump(o/'deep_case.json',deep);dump(o/'cases.json',rows);dump(o/'summary.json',dict(status='pass_execution',cases=len(rows),complete=sum(r['result']['status']=='COMPLETE' for r in rows),censored=sum(r['result']['status']=='CENSORED' for r in rows),keys=sum(r['result']['solutions_found'] for r in rows),deep_rows=1200,body_seconds=time.monotonic()-start));print(load(o/'summary.json'))
