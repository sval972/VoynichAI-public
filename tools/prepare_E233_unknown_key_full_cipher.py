from pathlib import Path
from hashlib import sha256
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E216_channel_helpers import books
from tools.E233_unknown_key_full_cipher_helpers import validate_request,uniform_first
O=Path('results/E233/v1');reg=load('data/metadata/E233_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'requests.json').exists();letters=load('results/E218/v1/letters.json');rank={a:i for i,a in enumerate(letters)};book=books()['v2'];oldrequests={r['request_id']:r for r in load('results/E226/v1/requests.json')};oldrandom=load('results/E226/v1/common_random_starts.json');cases={(c['message_id'],c['kind'],c['rate']):c for c in load('results/E228/v1/cases.json')};prepared=[]
for truth in load('results/E223/v1/audit_only_truth.json'):
    if truth['size']!='POOLED':continue
    oldid=truth['request_id'];perm=truth['plaintext_to_symbol'];basis={glyph:sorted(''.join(letters[perm[rank[a]]] for a in p) for p in values) for glyph,values in book.items()}
    for rate in ('0','0.03'):
        source=[cases[mid,truth['kind'],rate] for mid in truth['source_message_ids']];assert [c['truth'] for c in source]==truth['truth_streams'];rid=sha256(f'E233_full|{oldid}|{rate}'.encode()).hexdigest()[:24]
        r=dict(request_id=rid,book=basis,streams=[c['tokens'] for c in source],rate=rate);validate_request(r,letters)
        first=uniform_first(r,letters)
        if rate=='0':assert first==''.join(letters[v] for v in oldrequests[oldid]['streams'][0])
        ledger=dict(request_id=rid,source_request_id=oldid,language=truth['language'],kind=truth['kind'],replicate=truth['replicate'],rate=rate,source_case_ids=[c['case_id'] for c in source],source_units=[c['source_unit'] for c in source],source_message_ids=truth['source_message_ids'],truth_streams=truth['truth_streams'],truth_key=truth['truth_key'],plaintext_to_symbol=perm,truth_observed_symbols=truth['observed_symbols'],role='AUDIT_ONLY_NOT_SOLVER_INPUT')
        prepared.append((r,ledger,oldrandom[oldid]))
prepared.sort(key=lambda z:z[0]['request_id']);assert len(prepared)==32 and len({r['request_id'] for r,z,k in prepared})==32
dump(O/'requests.json',[r for r,z,k in prepared]);dump(O/'audit_only_truth.json',[z for r,z,k in prepared]);dump(O/'common_random_starts.json',{r['request_id']:k for r,z,k in prepared})
dump(O/'interface_freeze.json',dict(requests=32,candidate_models=2,restarts=256,requests_sha256=sha(O/'requests.json'),random_sha256=sha(O/'common_random_starts.json'),truth_sha256=sha(O/'audit_only_truth.json'),source_language_key_kind_not_solver_fields=True,supplied_family_alphabet_book_channelrate=True,before_unknown_key_search=True,zero_uniform_base_reading_E226_exact=True,algorithmic_capacity_not_cryptographic_human_OS_blindness=True));print(dict(status='prepared',requests=32))
