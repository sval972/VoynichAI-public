from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_dictionary_on_demand import infer_on_demand
p=load('data/metadata/E492_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E492/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();summaries=[]
q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_dictionary_on_demand'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 11 tests' in q.stderr
for inp in load(p['inputs']):
 assert time.monotonic()-start<300;i=inp['case'];r=infer_on_demand(inp['encoded'],inp['vocabulary'],**p['bounds']);truth=inp['actual_observed_key'];actualfit=all(v in inp['vocabulary'] for v in inp['actual_plaintext']);returned=truth in r['solutions']
 if inp['arm']=='FULL_SOURCE_DICTIONARY' and r['status']=='COMPLETE':assert returned
 if inp['arm']=='REMOVE_FIRST_TRUE_WORD':assert not actualfit and not returned
 assert not returned or actualfit
 checks=dict(actual_key_in_model=True,actual_key_fits_assumed_vocabulary=actualfit,actual_key_returned=returned)
 dump(o/('case_'+str(i).zfill(2)+'.json'),dict(input=inp,result=r,checks=checks));row={k:v for k,v in r.items() if k!='solutions'};row.update(case=i,source=inp['source'],arm=inp['arm'],**checks);summaries.append(row)
 dump(o/('checkpoint_'+str(i+1).zfill(2)+'.json'),dict(completed_cases=i+1,body_seconds=time.monotonic()-start));print(dict(case=i,status=r['status'],keys=r['solutions_found'],actual_key_returned=returned),flush=True)
dump(o/'summary.json',dict(status='pass_execution',cases=12,case_rows=summaries,complete=sum(v['status']=='COMPLETE' for v in summaries),censored=sum(v['status']=='CENSORED' for v in summaries),actual_keys_returned=sum(v['actual_key_returned'] for v in summaries),keys=sum(v['solutions_found'] for v in summaries),body_seconds=time.monotonic()-start,no_native_values=True))
