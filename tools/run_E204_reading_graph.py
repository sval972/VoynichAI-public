from pathlib import Path
import sys,json,itertools,unittest,time
from collections import defaultdict
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.statistics.reading_graph import ReadingGraph
O=Path('results/E204/v1');r=load('data/metadata/E204_preregistration.json');assert not (O/'short_queries.jsonl').exists()
for group in ('inputs','code'):
 for p,h in r[group].items():assert sha(p)==h
q=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_reading_graph'));assert q.wasSuccessful() and q.testsRun==18
start=time.perf_counter();book={'x':['a'],'xx':['b'],'y':['c'],'xy':['ab'],'yy':['cc'],'yx':['d']};perm=str.maketrans({'a':'d','b':'c','c':'b','d':'a'});books={'original':book,'bijective_labels':{k:[p.translate(perm) for p in v] for k,v in book.items()}};graphs={k:ReadingGraph(v) for k,v in books.items()};queries=[''.join(chars) for n in range(9) for chars in itertools.product('xy',repeat=n)];assert len(queries)==511;invariants=('paths','minimum_components','maximum_components','minimum_plaintext_length','maximum_plaintext_length','supported','readable_nonempty','unique_plaintext');rows=[]
for i,text in enumerate(queries):
 pair={k:g.parse(text) for k,g in graphs.items()};assert all(pair['original'][key]==pair['bijective_labels'][key] for key in invariants)
 for k,z in pair.items():rows.append(dict(query_index=i,book=k,result=z))
(O/'short_queries.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rows),encoding='utf8');dump(O/'invented_codebooks.json',books);longs={str(n):ReadingGraph({'x':['a'],'xx':['b']}).parse('x'*n) for n in (100,500)};dump(O/'long_queries.json',longs)
u=[json.loads(x) for x in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf8').splitlines()];b=[json.loads(x) for x in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf8').splitlines()];source=defaultdict(set)
for x in u:
 if x['active']:source[x['ciphertext']].add(x['plaintext'])
for x in b:
 if x['active'] and x['v2_safe']:source[x['ciphertext']].add(x['plaintext'])
g=ReadingGraph(dict(source));witness=[]
for case in load('results/E203/v2/witnesses.json'):
 z=g.parse(case['ciphertext']);checks=[]
 for alt in case['alternatives']:
  pos=0;labels=''
  for token in alt['plan']:
   end=pos+len(token['ciphertext']);assert any(e['start']==pos and e['end']==end and e['plaintext']==token['plaintext'] and e['active'] for e in z['edges']);pos=end;labels+=token['plaintext']
  assert pos==len(case['ciphertext']) and labels==alt['plaintext'] and z['lexical_minimum']<=labels<=z['lexical_maximum'];checks.append(dict(plaintext=labels,components=len(alt['plan']),full_path_present=True))
 witness.append(dict(case_index=case['case_index'],result=z,known_source_plans=checks))
dump(O/'source_witnesses.json',witness);summary=dict(short_queries=1022,distinct_queries=511,bijection_invariant_pairs=511,long_queries=[100,500],source_witnesses=20,known_source_plans=sum(len(x['known_source_plans']) for x in witness),prediction_bijection_invariants_pass=True,all_known_source_plans_present=True,exponential_plaintext_sets_enumerated_by_production=False,new_native_or_corpus_exposure=False);dump(O/'summary.json',summary);dump(O/'execution.json',dict(seconds=time.perf_counter()-start,fixtures=18));print(summary)
