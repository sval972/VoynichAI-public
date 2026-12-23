from pathlib import Path
import sys,itertools,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E533_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E533_output_binding_v1.json')['bindings']);o=Path('results/E533/v1');cases=load(o/'complete_toy_adapter_cases.json');assert len(cases)==1024;values=['a','b','a\u0301','b\u0301'];codebooks=0
def partition(text):
 parts=[]
 for c in text:
  if unicodedata.category(c)[0]=='M' and parts and unicodedata.category(parts[-1][0])[0]!='M':parts[-1]+=c
  else:parts.append(c)
 return parts
for c in cases:
 encoded=c['encoded'];vocab=set(c['vocabulary']);units=sorted({u for row in encoded for u in row});expected=set()
 for choices in itertools.permutations(values,len(units)):
  codebooks+=1;key=dict(zip(units,choices))
  if all(''.join(key[u] for u in row) in vocab for row in encoded):expected.add(tuple(sorted(key.items())))
 assert {tuple(map(tuple,k)) for k in c['decoded_unit_keys']}==expected;a=c['adapter'];cipher=dict(a['cipher_bridge']);plain=dict(a['plain_bridge']);assert len(cipher)==len(set(cipher.values())) and len(plain)==len(set(plain.values()));assert [a['queries'][i] for i in a['occurrence_query_indices']]==[''.join(cipher[u] for u in row) for row in encoded]
 for r in a['vocabulary_rows']:assert r['units']==partition(r['word']) and r['surrogate']==''.join(plain[u] for u in r['units'])
source=load('results/E498/v1/case_0.json')['input']['encoded'];candidates=load('results/E522/v1/candidate_and_order_control_inputs.json')[:82];saved=load(o/'known_key_encoder_consistency_diagnostic.json');assert len(saved)==82;checks=0
for c,r in zip(candidates,saved):
 key=dict(c['key']);bad=[]
 for i,word in enumerate(source):
  emissions=[key[u] for u in word];text=''.join(emissions);pieces=partition(text);same=pieces==emissions;checks+=1
  if not same:bad.append(dict(word_index=i,consistent=False,decoded=text,emissions=emissions,unitizer_partition=pieces))
 assert r['identity']==c['identity'] and r['inconsistent_word_rows']==bad and r['consistent_words']==718-len(bad) and r['all_encoder_consistent']==(not bad)
dump(o/'independent_finite_adapter_family_audit.json',dict(status='pass',toy_cases=1024,finite_codebooks_checked=codebooks,full_solution_sets_exact=True,known_word_key_predicates=checks,independent_bruteforce_and_category_partition=True,extra_known_generator_assumption_not_native_truth=True))
