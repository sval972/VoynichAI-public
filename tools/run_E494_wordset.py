from pathlib import Path
import sys,time,subprocess,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_dictionary_iterative import infer_iterative
p=load('data/metadata/E494_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E494/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_dictionary_iterative'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 24 tests' in q.stderr
source=json.loads(gzip.decompress(Path(p['source']).read_bytes()).decode('utf8'));pack=source['views']['BASE_MARK'];encoded=pack['encoded'];words=[''.join(pack['key'][u] for u in row) for row in encoded];assert len(words)==718
union=sorted(set(u for row in encoded for u in row));truth=[[u,pack['key'][u]] for u in union];assert len(set(v for _,v in truth))==len(truth) and all(1<=len(v)<=16 for _,v in truth)
other=json.loads(gzip.decompress(Path(p['next_source']).read_bytes()).decode('utf8'))['views']['BASE_MARK'];otherwords=[''.join(other['key'][u] for u in row) for row in other['encoded']]
inputs=[];summaries=[]
for arm,vocab in [('FULL_SOURCE_DICTIONARY',sorted(set(words))),('REMOVE_FIRST_TRUE_WORD',sorted(set(words)-{words[0]})),('NEXT_SOURCE_DICTIONARY',sorted(set(otherwords)))]:
 assert time.monotonic()-start<600;i=len(inputs);inp=dict(case=i,arm=arm,source=source['name'],encoded=encoded,actual_plaintext=words,actual_observed_key=truth,vocabulary=vocab,first_removed_word=words[0] if arm=='REMOVE_FIRST_TRUE_WORD' else None);inputs.append(inp)
 r=infer_iterative(encoded,vocab,**p['bounds']);actualfit=all(w in vocab for w in words);returned=truth in r['solutions']
 if arm=='FULL_SOURCE_DICTIONARY' and r['status']=='COMPLETE':assert returned
 if arm=='REMOVE_FIRST_TRUE_WORD':assert not actualfit and not returned
 checks=dict(actual_key_in_model=True,actual_key_fits_assumed_vocabulary=actualfit,actual_key_returned=returned)
 dump(o/('case_'+str(i)+'.json'),dict(input=inp,result=r,checks=checks));row={k:v for k,v in r.items() if k!='solutions'};row.update(case=i,arm=arm,**checks);summaries.append(row);dump(o/('checkpoint_'+str(i+1)+'.json'),dict(completed_cases=i+1,body_seconds=time.monotonic()-start));print(dict(case=i,status=r['status'],keys=r['solutions_found'],actual_key_returned=returned),flush=True)
dump(o/'inputs.json',inputs);dump(o/'summary.json',dict(status='pass_execution',source_words=718,source_unit_types=len(union),cases=3,case_rows=summaries,body_seconds=time.monotonic()-start,source_occurrences_not_deduplicated=True,no_native_values=True))
