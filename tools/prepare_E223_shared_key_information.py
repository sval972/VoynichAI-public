from pathlib import Path
from collections import Counter
from hashlib import sha256
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E223_shared_key_helpers import hidden_key,initial_keys,validate_request
O=Path('results/E223/v1');reg=load('data/metadata/E223_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'requests.json').exists();old=load('results/E218/v1/audit_only_truth.json');letters=load('results/E218/v1/letters.json');rank={c:i for i,c in enumerate(letters)};counts=load('results/E212/v2/context_counts.json');requests=[];ledger=[];starts={}
for lang in ('LA','EN'):
    natural=[z for z in old if z['language']==lang and z['kind']=='natural'];shuffled=[z for z in old if z['language']==lang and z['kind']=='shuffled'];assert len(natural)==len(shuffled)==4
    assert [z['message_id'] for z in natural]==[z['message_id'] for z in shuffled]
    for rep in range(4):
        perm,inverse=hidden_key(lang,rep);short=[perm[rank[c]] for c in natural[0]['literal_truth']];keys=initial_keys(short,lang,rep,[counts[lang]['unigrams'][c] for c in letters])
        for kind,source in (('natural',natural),('shuffled',shuffled)):
            for size,n in (('SHORT',1),('POOLED',4)):
                rr=source[:n];rid=sha256(f'E223_request|{lang}|{rep}|{kind}|{size}'.encode()).hexdigest()[:24];streams=[[perm[rank[c]] for c in z['literal_truth']] for z in rr]
                r=dict(request_id=rid,language=lang,streams=streams);validate_request(r);requests.append(r);starts[rid]=keys
                ledger.append(dict(request_id=rid,language=lang,replicate=rep,kind=kind,size=size,source_request_ids=[z['request_id'] for z in rr],source_message_ids=[z['message_id'] for z in rr],truth_streams=[z['literal_truth'] for z in rr],truth_key=inverse,plaintext_to_symbol=perm,observed_symbols=sorted({v for s in streams for v in s}),role='AUDIT_ONLY_NOT_SOLVER_INPUT'))
assert len(requests)==32 and len({r['request_id'] for r in requests})==32;dump(O/'requests.json',requests);dump(O/'initial_keys.json',starts);dump(O/'audit_only_truth.json',ledger)
dump(O/'interface_freeze.json',dict(requests=32,arms=64,restarts=256,request_sha256=sha(O/'requests.json'),starts_sha256=sha(O/'initial_keys.json'),truth_sha256=sha(O/'audit_only_truth.json'),before_search=True,starts_short_only_and_shared=True,source_messages_already_exposed_FIT=True,no_cross_stream_pairs_or_triples=True));print(dict(status='prepared',requests=32))
