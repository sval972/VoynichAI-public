from pathlib import Path
import sys,time,subprocess,json,gzip,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_dictionary import infer_dictionary
p=load('data/metadata/E490_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E490/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_dictionary'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 11 tests' in q.stderr
bodies=[json.loads(gzip.decompress(Path(c['path']).read_bytes()).decode('utf8')) for c in p['cohort']]
vocabularies=[]
for body,c in zip(bodies,p['cohort']):
 assert body['name']==c['name'];pack=body['views']['BASE_MARK'];vocabularies.append(sorted(set(''.join(pack['key'][u] for u in row) for row in pack['encoded'])))
systems=[s for s in load('results/E475/v1/selected_systems.json') if s['mode']=='BASE_MARK'];assert len(systems)==4
case_summaries=[];inputs=[]
for i,(system,body) in enumerate(zip(systems,bodies)):
 assert system['name']==body['name'];encoded=system['encoded'][:6];plain=system['correct_plaintext'][:6];units=sorted(set(u for row in encoded for u in row));key=body['views']['BASE_MARK']['key'];truth=[[u,key[u]] for u in units];assert all(1<=len(v)<=16 for _,v in truth)
 for arm in p['arms']:
  assert time.monotonic()-start<300
  vocab=vocabularies[i] if arm=='FULL_SOURCE_DICTIONARY' else [w for w in vocabularies[i] if w!=plain[0]] if arm=='REMOVE_FIRST_TRUE_WORD' else vocabularies[(i+1)%4]
  caseid=len(inputs);inputrow=dict(case=caseid,source=body['name'],arm=arm,source_word_indices=system['source_word_indices'][:6],encoded=encoded,actual_plaintext=plain,actual_observed_key=truth,vocabulary=vocab,next_dictionary_source=bodies[(i+1)%4]['name'] if arm=='NEXT_SOURCE_DICTIONARY' else None)
  result=infer_dictionary(encoded,vocab,**p['bounds']);actualfit=all(w in vocab for w in plain);returned=truth in result['solutions'];local_presence=[]
  for row,relation in zip(encoded,result['relations']):
   restricted=[[u,key[u]] for u in sorted(set(row))];local_presence.append(any(v['key']==restricted for v in relation))
  checks=dict(actual_key_in_model=True,actual_key_fits_assumed_vocabulary=actualfit,actual_key_returned=returned,actual_local_key_present_by_word=local_presence)
  if arm=='FULL_SOURCE_DICTIONARY' and result['status']=='COMPLETE':assert returned
  if arm=='REMOVE_FIRST_TRUE_WORD':assert not actualfit and not returned
  if returned:assert actualfit
  dump(o/('case_'+str(caseid).zfill(2)+'.json'),dict(input=inputrow,result=result,checks=checks));inputs.append(inputrow)
  summary={k:v for k,v in result.items() if k not in ['solutions','relations']};summary.update(case=caseid,source=body['name'],arm=arm,local_rows=[len(v) for v in result['relations']],**checks);case_summaries.append(summary)
  dump(o/('checkpoint_'+str(caseid+1).zfill(2)+'.json'),dict(completed_cases=caseid+1,body_seconds=time.monotonic()-start));print(dict(case=caseid,source=body['name'],arm=arm,status=result['status'],keys=result['solutions_found'],actual_key_returned=returned),flush=True)
dump(o/'inputs.json',inputs);dump(o/'summary.json',dict(status='pass_execution',cases=12,case_rows=case_summaries,status_counts=dict(collections.Counter(r['status'] for r in case_summaries)),keys=sum(r['solutions_found'] for r in case_summaries),body_seconds=time.monotonic()-start,known_TRAIN_already_exposed=True,native_values=False))
