from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_dictionary_forward import infer_forward
p=load('data/metadata/E498_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E498/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_dictionary_forward_v2'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 13 tests' in q.stderr;summaries=[]
for inp in load(p['inputs']):
 assert time.monotonic()-start<600;i=inp['case'];r=infer_forward(inp['encoded'],inp['vocabulary'],**p['bounds']);truth=inp['actual_observed_key'];returned=truth in r['solutions'];actualfit=all(w in inp['vocabulary'] for w in inp['actual_plaintext'])
 if inp['arm']=='FULL_SOURCE_DICTIONARY' and r['status']=='COMPLETE':assert returned
 if inp['arm']=='REMOVE_FIRST_TRUE_WORD':assert not actualfit and not returned
 reconstruction=[]
 for j,solution in enumerate(r['solutions']):
  key=dict(solution);exact=sum(''.join(key[u] for u in row)==word for row,word in zip(inp['encoded'],inp['actual_plaintext']));reconstruction.append(dict(key_index=j,exact_source_word_occurrences=exact,total_source_words=718,actual_key=solution==truth))
 checks=dict(actual_key_returned=returned,actual_key_fits_assumed_vocabulary=actualfit,word_reconstruction=reconstruction)
 dump(o/('case_'+str(i)+'.json'),dict(input=inp,result=r,checks=checks));summary={k:v for k,v in r.items() if k!='solutions'};summary.update(case=i,arm=inp['arm'],actual_key_returned=returned,word_reconstruction_exact_counts=[v['exact_source_word_occurrences'] for v in reconstruction]);summaries.append(summary);dump(o/('checkpoint_'+str(i+1)+'.json'),dict(completed_cases=i+1,body_seconds=time.monotonic()-start));print(dict(case=i,status=r['status'],keys=r['solutions_found'],actual_key_returned=returned,pruned=r['forward_pruned_branches'],gate_calls=r['gate_calls']),flush=True)
dump(o/'summary.json',dict(status='pass_execution',cases=3,case_rows=summaries,P2='SUPPORTED_ACTUAL_KEY_RETURNED' if summaries[0]['actual_key_returned'] else 'FAIL_OR_CENSORED_ACTUAL_KEY_NOT_RETURNED',body_seconds=time.monotonic()-start,no_native_values=True))
