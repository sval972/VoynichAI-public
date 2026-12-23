from pathlib import Path
from hashlib import sha256
from collections import Counter
import random,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz
from tools.E218_hidden_key_helpers import seed,K
from tools.E216_channel_helpers import books
O=Path('results/E218/v1');reg=load('data/metadata/E218_preregistration.json')
for p,h in {**reg['code'],**reg['inputs']}.items():assert sha(p)==h
assert sha(reg['protocol'])==reg['sha256'] and not (O/'requests.json').exists()
assert load('results/E216/v1/validation.json')['status']=='pass' and load('results/E216/v1/summary.json')['gates']['all_v2_zero_exact']
messages=readgz('results/E212/v2/messages.jsonl.gz');count=Counter();selected=[]
for i,m in enumerate(messages):
 if m['kind']=='natural' and count[m['language']]<4:selected.append(i);count[m['language']]+=1
assert count==dict(LA=4,EN=4)
ids={messages[i]['message_id'] for i in selected};book=books()['v2'];letters=sorted(load('results/E212/v2/context_counts.json')['LA']['unigrams']);rank={a:i for i,a in enumerate(letters)};requests=[];ledger=[]
for i,m in enumerate(messages):
 if m['message_id'] not in ids:continue
 unit=4*i+2;old=load(f'results/E212/v2/units/{unit:04d}.json')[0];assert old['version']=='v2' and old['rate']=='0' and old['message_index']==i
 components=[book[t] for t in old['result']['tokens']];assert all(len(v)==1 for v in components);literal=''.join(v[0] for v in components);assert literal==m['truth']
 rid=sha256(('E218_request|'+m['message_id']+'|'+m['kind']).encode()).hexdigest()[:24];perm=list(range(K));random.Random(seed('E218_hidden|'+rid)).shuffle(perm);truth_key=[None]*K
 for a,b in enumerate(perm):truth_key[b]=a
 symbols=[perm[rank[c]] for c in literal];requests.append(dict(request_id=rid,language=m['language'],symbols=symbols));observed=sorted(set(symbols))
 ledger.append(dict(request_id=rid,message_index=i,message_id=m['message_id'],language=m['language'],kind=m['kind'],source_unit=unit,literal_truth=literal,truth_key=truth_key,plaintext_to_symbol=perm,observed_symbols=observed,unused_symbols=sorted(set(range(K))-set(observed)),original_tokens=old['result']['tokens'],source_normalization='frozen E212 canonical23/120characters',known_structure='v2 ordinary token one/twoletter mapping supplied before opaque relabeling',role='AUDIT_ONLY_NOT_SOLVER_INPUT'))
assert len(requests)==len(ledger)==16;dump(O/'requests.json',requests);dump(O/'audit_only_truth.json',ledger);dump(O/'letters.json',letters);dump(O/'interface_freeze.json',dict(request_sha256=sha(O/'requests.json'),audit_only_truth_sha256=sha(O/'audit_only_truth.json'),letters_sha256=sha(O/'letters.json'),model_export_sha256=sha('results/E212/v2/context_weights.json'),counts_sha256=sha('results/E212/v2/context_counts.json'),requests=16,natural=8,shuffled=8,before_search=True,prior_exposed_FIT=True,unknown_key_but_supplied_family_structure_language=True,no_native_or_encoder_change=True));print(dict(status='prepared',requests=16))