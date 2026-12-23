from pathlib import Path
import sys,time,subprocess,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_word_incidence import components,replacement_domain
from src.statistics.unit_expansion_boundary_diagnostic import compare
p=load('data/metadata/E499_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E499/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_word_incidence','tests.test_unit_expansion_boundary_diagnostic'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr
c=load(p['source']);inp=c['input'];encoded=inp['encoded'];truth=dict(inp['actual_observed_key']);solutions=c['result']['solutions'];summaryrows=[];readingvectors=[]
for ki,solution in enumerate(solutions):
 key=dict(solution);rows=[]
 for wi,row in enumerate(encoded):
  r=compare(row,truth,key);rows.append(dict(source_word_index=wi,result=r))
 vector=[r['result']['candidate_reading'] for r in rows];readingvectors.append(vector);summaryrows.append(dict(key_index=ki,different_unit_count=sum(truth[u]!=key[u] for u in truth),classes=dict(collections.Counter(r['result']['classification'] for r in rows)),wrong_source_word_indices=[r['source_word_index'] for r in rows if r['result']['classification']=='CHANGED_WORD_READING']))
 dump(o/('key_'+str(ki).zfill(2)+'.json'),rows)
graph=components(encoded);dump(o/'unit_word_components.json',graph);witnesses=[]
for component in graph:
 if not component['one_unit_only_component']:continue
 u=component['unit_ids'][0];values=replacement_domain(u,truth,inp['vocabulary'],16);alternatives=[v for v in values if v!=truth[u]];record=dict(unit=u,actual_value=truth[u],source_word_indices=component['source_word_indices'],admissible_replacement_values=values,nonactual_alternatives=len(alternatives),witness=None)
 if alternatives:
  key=dict(truth);key[u]=alternatives[0];assert len(key)==len(set(key.values())) and all(''.join(key[v] for v in row) in inp['vocabulary'] for row in encoded);record['witness']=dict(value=alternatives[0],full_key=[[v,key[v]] for v in sorted(key)],all718dictionary_constraints_pass=True,actual_word_changes=sum(''.join(key[v] for v in row)!=word for row,word in zip(encoded,inp['actual_plaintext'])))
 witnesses.append(record)
dump(o/'singleton_counterfactuals.json',witnesses);wordconsensus=[]
for wi,actual in enumerate(inp['actual_plaintext']):
 readings=sorted(set(vector[wi] for vector in readingvectors));wordconsensus.append(dict(source_word_index=wi,distinct_returned_readings=readings,actual_reading=actual,unanimous_uncertified=len(readings)==1,unanimous_wrong=len(readings)==1 and readings[0]!=actual))
dump(o/'word_consensus.json',wordconsensus);dump(o/'key_summaries.json',summaryrows)
dump(o/'summary.json',dict(status='pass_execution',keys=80,word_key_rows=57440,distinct_full_reading_vectors=len(set(tuple(v) for v in readingvectors)),source_components=len(graph),singleton_one_unit_components=len(witnesses),nonunique_witnesses=sum(w['witness'] is not None for w in witnesses),P2='SUPPORTED_NON_IDENTIFIABLE_SINGLETON' if any(w['witness'] is not None for w in witnesses) else 'FAIL_NO_SINGLETON_WITNESS',partial_list_unanimous_words=sum(r['unanimous_uncertified'] for r in wordconsensus),partial_list_unanimous_wrong_words=sum(r['unanimous_wrong'] for r in wordconsensus),body_seconds=time.monotonic()-start,no_native_values=True));print(load(o/'summary.json'))
