from pathlib import Path
import sys,json,gzip,time,unittest
from collections import Counter
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.statistics.naibbe_table_audit import source_functions,Rows,ACTIVE
from src.statistics.naibbe_join_controls import expand_rendered,fixture_dictionary,legal_dictionary,inverse_join,outcome_category
O=Path('results/E202/v1');r=load('data/metadata/E202_preregistration.json');assert O.exists() and not (O/'joined_cases.jsonl.gz').exists()
for group in ('inputs','code'):
 for p,h in r[group].items():assert sha(p)==h
q=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_naibbe_table_audit','tests.test_naibbe_join_controls']));assert q.wasSuccessful() and q.testsRun==42
start=time.perf_counter();u=[json.loads(x) for x in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf8').splitlines()];b=[json.loads(x) for x in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf8').splitlines()];fixtures=fixture_dictionary(u,b,ACTIVE);assert len(fixtures)==667;legal=legal_dictionary(u,b);rows=load('results/E201/v1/table_rows.json');dec=source_functions('data/raw/LR007_naibbe/v2_sources/09_decrypt_naibbe.py',['_uniq','build_reverse_mappings','decrypt_naibbe_token','decrypt_compound_token']);maps=dec['build_reverse_mappings'](Rows(rows));isolated=[]
for x in fixtures:
 val=dec['decrypt_naibbe_token'](x['ciphertext'],*maps,basic=True,compound=False);assert val==x['plaintext'];isolated.append(val)
dump(O/'fixtures.json',fixtures);dump(O/'isolated_controls.json',isolated);counters={kind:Counter() for kind in ('UU','UB','BU','BB')};examples={k:[] for k in ('published_missing_truth','published_nonunique','inverse_nonunique')};n=0;incomplete=False
with gzip.open(O/'joined_cases.jsonl.gz','wt',encoding='utf8',compresslevel=6,newline='\n') as out:
 for i,left in enumerate(fixtures):
  for j,right in enumerate(fixtures):
   glyph=left['ciphertext']+right['ciphertext'];truth=left['plaintext']+right['plaintext'];kind=left['kind']+right['kind'];ordinary=dec['decrypt_naibbe_token'](glyph,*maps,basic=True,compound=False);published=dec['decrypt_naibbe_token'](glyph,*maps,basic=True,compound=True);options=expand_rendered(published);one,two=inverse_join(glyph,legal);assert truth in two;union=sorted(set(one+two));category=outcome_category(options,truth);invcat=outcome_category(union,truth);record=dict(case_index=n,left=i,right=j,kind=kind,ciphertext=glyph,truth=truth,ordinary_rendered=ordinary,published_rendered=published,published_readings=options,one_token_readings=one,two_token_readings=two,published_category=category,inverse_category=invcat,left_CSV_fragment=left['ciphertext'] in maps[3],right_CSV_fragment=right['ciphertext'] in maps[3]);out.write(json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n');z=counters[kind];z['cases']+=1;z['published_'+category]+=1;z['inverse_'+invcat]+=1;z['both_CSV_fragments']+=int(record['left_CSV_fragment'] and record['right_CSV_fragment']);z['ordinary_output_nonunknown']+=int(ordinary!='[?]')
   for name,flag in [('published_missing_truth',truth not in options),('published_nonunique',options!=[truth]),('inverse_nonunique',union!=[truth])]:
    if flag and len(examples[name])<20:examples[name].append(record)
   n+=1
   if n%4096==0:
    elapsed=time.perf_counter()-start;out.flush();dump(O/'progress.json',dict(cases=n,total=444889,seconds=elapsed));print(dict(cases=n,seconds=elapsed),flush=True)
    if elapsed>600:incomplete=True;break
  if incomplete:break
total=Counter()
for z in counters.values():total.update(z)
summary=dict(full_budget_completed=n==444889,fixtures=667,cases=n,counts_by_kind={k:dict(v) for k,v in counters.items()},total=dict(total),first20_counterexamples=examples,predicates=dict(published_contains_truth_all=not examples['published_missing_truth'] and n==444889,published_unique_truth_all=not examples['published_nonunique'] and n==444889,qualified_inverse_unique_truth_all=not examples['inverse_nonunique'] and n==444889),correctness_true_stream_in_every_two_token_inverse=True,known_join_intervention_not_stochastic_frequency=True,new_corpus_or_native_exposure=False);summary['joint_recovery_pass']=all(summary['predicates'].values());dump(O/('execution_incomplete.json' if incomplete else 'summary.json'),summary);dump(O/'execution.json',dict(seconds=time.perf_counter()-start,cases=n,fixtures=42,incomplete=incomplete,output_bytes=(O/'joined_cases.jsonl.gz').stat().st_size));assert not incomplete;print(dict(status='complete',cases=n,predicates=summary['predicates'],totals=dict(total),seconds=time.perf_counter()-start))
