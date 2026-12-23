from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E500_preregistration.json');f=load('data/metadata/E500_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);inp=load(p['source'])['input'];truth=dict(inp['actual_observed_key']);encoded=inp['encoded'];vocab=set(inp['vocabulary']);ledger=load('results/E500/v1/complete_pair_ledger.json');assert [r['units'] for r in ledger]==[list(pair) for pair in itertools.combinations(sorted(truth),2)];checked=0;passed=[]
for r in ledger:
 a,b=r['units'];key=dict(truth);key[a]=truth[b];key[b]=truth[a];affected=[i for i,row in enumerate(encoded) if any(u in [a,b] for u in row)];assert affected==r['affected_word_indices'];negative=None;changed=[];tests=0
 for i in affected:
  word=''.join(key[u] for u in encoded[i]);tests+=1;checked+=1
  if word not in vocab:negative=i;assert word==r['negative_reading'];break
  if word!=inp['actual_plaintext'][i]:changed.append(i)
 assert negative==r['first_negative_index'] and tests==r['affected_rows_tested']
 if negative is None:assert r['classification']=='ADMISSIBLE_VALUE_SWAP' and r['changed_word_indices']==changed;passed.append([a,b])
 else:assert r['classification']=='REFUSED_COMPLETE_DICTIONARY'
witnesses=load('results/E500/v1/admissible_countermodels.json');assert [w['units'] for w in witnesses]==passed;memberships=0
for w in witnesses:
 key=dict(w['full_key']);assert sorted(key.values())==sorted(truth.values()) and len(set(key.values()))==219;decoded=[]
 for row in encoded:
  word=''.join(key[u] for u in row);assert word in vocab;decoded.append(word);memberships+=1
 assert sum(map(len,key.values()))==w['whole_key_CP_length']==w['actual_whole_key_CP_length']==sum(map(len,truth.values()))
 assert w['weighted_decoded_CP_length_delta']==sum(map(len,decoded))-sum(map(len,inp['actual_plaintext']))
 assert w['changed_word_indices']==[i for i,word in enumerate(decoded) if word!=inp['actual_plaintext'][i]]
dump(Path('results/E500/v1/independent_swap_audit.json'),dict(status='pass',pairs=23871,affected_rows_checked=checked,admissible_full_word_memberships_checked=memberships,admissible_swaps=len(witnesses),exact_target_alphabet_and_unweighted_CP_cost=True,weighted_cost_deltas_checked=True,no_evaluator_called=True,shared_literal_string_operations=True))
