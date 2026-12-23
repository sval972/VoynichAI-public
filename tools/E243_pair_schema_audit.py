"""Independent check of original pair identity, including optional shuffle provenance."""
from collections import Counter
from hashlib import sha256

BASE = frozenset(('message_id','language','group','paragraph_id','eligible_span_ids',
                  'normalized_source_sha256','prefix_start','prefix_end','truth','kind'))

def check_pair(a, b):
    for m in (a,b):
        assert BASE <= set(m) <= BASE | {'natural_truth_sha256'}
        assert m['kind'] in ('natural','shuffled')
    assert {a['kind'],b['kind']} == {'natural','shuffled'}
    n,s = (a,b) if a['kind']=='natural' else (b,a)
    assert 'natural_truth_sha256' not in n
    assert all(n[k]==s[k] for k in BASE-{'truth','kind'})
    assert Counter(n['truth']) == Counter(s['truth'])
    if 'natural_truth_sha256' in s:
        assert s['natural_truth_sha256'] == sha256(n['truth'].encode('utf-8')).hexdigest()

