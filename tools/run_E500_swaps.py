from pathlib import Path
import sys,time,subprocess,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_value_swap import evaluate
p=load('data/metadata/E500_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E500/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_value_swap'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 6 tests' in q.stderr
inp=load(p['source'])['input'];truth=dict(inp['actual_observed_key']);encoded=inp['encoded'];vocab=inp['vocabulary'];wordset=set(vocab);assert len(truth)==219 and all(''.join(truth[u] for u in row) in wordset for row in encoded);rows=[];admissible=[];actual_total=sum(len(v) for v in inp['actual_plaintext'])
for left,right in itertools.combinations(sorted(truth),2):
 r=evaluate(encoded,truth,vocab,left,right);rows.append(r)
 if r['classification']=='ADMISSIBLE_VALUE_SWAP':
  key=dict(truth);key[left],key[right]=truth[right],truth[left];assert len(key)==len(set(key.values())) and sorted(key.values())==sorted(truth.values());decoded=[''.join(key[u] for u in row) for row in encoded];assert all(w in wordset for w in decoded)
  admissible.append(dict(units=[left,right],actual_values=[truth[left],truth[right]],swapped_values=[key[left],key[right]],full_key=[[u,key[u]] for u in sorted(key)],changed_word_indices=r['changed_word_indices'],changed_words=[dict(source_word_index=i,actual=inp['actual_plaintext'][i],counterfactual=decoded[i]) for i in r['changed_word_indices']],whole_key_CP_length=sum(map(len,key.values())),actual_whole_key_CP_length=sum(map(len,truth.values())),weighted_decoded_CP_length_delta=sum(map(len,decoded))-actual_total,target_alphabet_preserved=True))
assert len(rows)==23871;dump(o/'complete_pair_ledger.json',rows);dump(o/'admissible_countermodels.json',admissible)
dump(o/'summary.json',dict(status='pass_execution',pairs=len(rows),admissible_swaps=len(admissible),nontrivial_reading_swaps=sum(bool(v['changed_word_indices']) for v in admissible),P2='SUPPORTED_NON_IDENTIFIABLE_WITH_FIXED_ALPHABET' if any(v['changed_word_indices'] for v in admissible) else 'FAIL_NO_ADMISSIBLE_NONTRIVIAL_SWAP',body_seconds=time.monotonic()-start,no_native_key_or_translation=True));print(load(o/'summary.json'))
