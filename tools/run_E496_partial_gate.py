from pathlib import Path
import sys,time,subprocess,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.partial_dictionary_relaxation import DictionaryRelaxation
p=load('data/metadata/E496_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E496/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_partial_dictionary_relaxation'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr
bodies={c['name']:json.loads(gzip.decompress(Path(c['path']).read_bytes()).decode('utf8')) for c in p['cohort']};summaries=[];total_prior=0
for i in range(12):
 case=load('results/E492/v1/case_'+str(i).zfill(2)+'.json');inp=case['input'];source=bodies[inp['source']]['views']['BASE_MARK'];encoded=source['encoded'];gate=DictionaryRelaxation(inp['vocabulary'],16);models=[dict(kind='ACTUAL_PARTIAL_CONTROL',key=inp['actual_observed_key'])]+[dict(kind='RETAINED_ALTERNATIVE',key=key,prior_key_index=j) for j,key in enumerate(case['result']['solutions'])];total_prior+=len(models)-1;records=[]
 for mi,model in enumerate(models):
  assert time.monotonic()-start<300;fixed=dict(model['key']);rows=[];negative=None
  for wi,row in enumerate(encoded):
   result=gate.check(row,fixed);rows.append(dict(source_word_index=wi,result=result,fully_known=all(u in fixed for u in row)))
   if result['classification']=='IMPOSSIBLE_RELAXED_COMPLETE':negative=wi;break
  status='REJECTED_BY_COMPLETE_RELAXATION' if negative is not None else 'ALL_WORDS_POSSIBLE_RELAXED'
  if model['kind']=='ACTUAL_PARTIAL_CONTROL' and inp['arm']=='FULL_SOURCE_DICTIONARY':assert negative is None
  if model['kind']=='ACTUAL_PARTIAL_CONTROL' and inp['arm']!='FULL_SOURCE_DICTIONARY':assert negative is not None
  records.append(dict(model=model,classification=status,first_negative_index=negative,word_rows=rows))
  dump(o/('case_'+str(i).zfill(2)+'.json'),dict(case=i,source=inp['source'],arm=inp['arm'],source_words=len(encoded),models=records))
 summary=dict(case=i,source=inp['source'],arm=inp['arm'],actual_control=records[0]['classification'],alternative_classes=dict(collections.Counter(r['classification'] for r in records[1:])),alternative_keys=len(records)-1,source_words=len(encoded),word_rows_checked=sum(len(r['word_rows']) for r in records));summaries.append(summary);dump(o/('checkpoint_'+str(i+1).zfill(2)+'.json'),dict(completed_cases=i+1,body_seconds=time.monotonic()-start));print(summary,flush=True)
assert total_prior==768
dump(o/'summary.json',dict(status='pass_execution',cases=12,actual_controls=12,prior_alternatives=total_prior,case_rows=summaries,word_rows_checked=sum(r['word_rows_checked'] for r in summaries),P1='SUPPORTED_ACTUAL_FULL_DICTIONARY_PARTIAL_NEVER_REJECTED',P2='SUPPORTED_MISLEADING_DICTIONARY_ACTUAL_PARTIAL_REFUSED',P3='SUPPORTED' if any(r['arm']=='FULL_SOURCE_DICTIONARY' and r['alternative_classes'].get('REJECTED_BY_COMPLETE_RELAXATION',0) for r in summaries) else 'FAIL_NO_FULL_DICTIONARY_ALTERNATIVE_REFUSAL',body_seconds=time.monotonic()-start))
