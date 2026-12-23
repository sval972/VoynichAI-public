from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_dictionary import infer_dictionary
p=load('data/metadata/E489_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E489/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_dictionary'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 11 tests' in q.stderr
cases=[]
for i,c in enumerate(p['cases']):cases.append(dict(case=i,arm='exhaustive_binary',input=c,result=infer_dictionary(c['encoded'],c['vocabulary'],max_expansion=2,join_solutions=1000)))
for name,kw in [('local_nodes',{'per_crib_nodes':1}),('joint_checks',{'join_checks':1}),('local_rows',{'local_row_cap':1}),('total_nodes',{'total_crib_nodes':1})]:
 c=dict(encoded=[[0],[1]],vocabulary=['a','b']);cases.append(dict(arm=name,input=c,overrides=kw,result=infer_dictionary(**c,max_expansion=2,join_solutions=1000,**kw)))
for name,c in [('known_compound_unique',dict(encoded=[[0,0],[0,1],[1]],vocabulary=['abab','aba','a'])),('wrong_vocabulary',dict(encoded=[[0,0],[0,1],[1]],vocabulary=['baba','bab','b'])),('empty_vocabulary',dict(encoded=[[0,0],[0,1],[1]],vocabulary=[]))]:cases.append(dict(arm=name,input=c,result=infer_dictionary(**c,max_expansion=2,join_solutions=1000)))
dump(o/'cases.json',cases);dump(o/'summary.json',dict(status='pass_execution',cases=len(cases),complete=sum(c['result']['status']=='COMPLETE' for c in cases),censored=sum(c['result']['status']=='CENSORED' for c in cases),keys=sum(c['result']['solutions_found'] for c in cases),body_seconds=time.monotonic()-start));print(load(o/'summary.json'))
