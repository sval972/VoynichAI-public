"""Exact existence reductions for unrestricted injective positive equations.

This is not a full-key or global-decoding isomorphism. Preserve source domains.
"""
import hashlib
import json
import math

FIELDS = {'plaintext_words', 'observed_occurrences', 'unit_inventory',
          'atom_alphabet', 'max_codeword_length'}

def _validate(spec):
    if not isinstance(spec, dict) or set(spec) != FIELDS:
        raise ValueError('Bare positive-equation model only; restrictions unsupported')
    units = spec['unit_inventory']; alphabet = spec['atom_alphabet']; length = spec['max_codeword_length']
    if (not isinstance(units, list) or not units or len(units) > 64
            or any(type(u) is not int or u < 0 for u in units) or len(set(units)) != len(units)):
        raise ValueError('Qualified distinct inventory required')
    if (not isinstance(alphabet, list) or not alphabet or len(alphabet) > 4096
            or any(type(c) is not str or len(c) != 1 or 0xd800 <= ord(c) <= 0xdfff for c in alphabet)
            or len(set(alphabet)) != len(alphabet) or type(length) is not int or not 1 <= length <= 8):
        raise ValueError('Qualified scalar alphabet and code bound required')
    words = spec['plaintext_words']; raws = spec['observed_occurrences']
    if (not isinstance(words, list) or any(not isinstance(w, list) or not w or len(w) > 128
            or any(type(u) is not int or u not in units for u in w) for w in words)):
        raise ValueError('Qualified literal words required')
    if (not isinstance(raws, list) or any(type(r) is not str or not r or len(r) > 128
            or any(c not in alphabet for c in r) for r in raws)):
        raise ValueError('Qualified literal observed words required')
    domain = sum(len(alphabet)**i for i in range(1, length + 1))
    if domain > 2**31:
        raise ValueError('Qualified original domain bound exceeded')
    return domain

def reduce_alphabet(spec):
    domain = _validate(spec); size = len(spec['unit_inventory'])
    if domain < size:
        return dict(status='ORIGINAL_CAPACITY_IMPOSSIBLE',original_domain=domain,
                    auxiliary_domain=None,auxiliary_model=None)
    observed = set(''.join(spec['observed_occurrences']))
    alphabet = [c for c in spec['atom_alphabet'] if c in observed]
    candidates = [c for c in spec['atom_alphabet'] if c not in observed]
    length = spec['max_codeword_length']
    while not alphabet or sum(len(alphabet)**i for i in range(1,length+1)) < size:
        alphabet.append(candidates.pop(0))
    auxiliary = json.loads(json.dumps(spec,ensure_ascii=False)); auxiliary['atom_alphabet'] = alphabet
    reduced_domain = _validate(auxiliary)
    assert reduced_domain >= size and observed <= set(alphabet) <= set(spec['atom_alphabet'])
    return dict(status='EQUIVALENT_POSITIVE_EXISTENCE',original_domain=domain,
                auxiliary_domain=reduced_domain,auxiliary_model=auxiliary,
                removed_atoms=[c for c in spec['atom_alphabet'] if c not in alphabet],
                full_key_counts_not_equated=True,not_physical_alphabet_inference=True)

def canonical_signature(spec):
    domain = _validate(spec)
    if domain < len(spec['unit_inventory']):
        return None
    labels = {}; encoded = []
    for raw in spec['observed_occurrences']:
        row = []
        for c in raw:
            if c not in labels: labels[c] = len(labels)
            row.append(labels[c])
        encoded.append(row)
    payload = dict(plaintext_words=spec['plaintext_words'],unit_inventory=spec['unit_inventory'],
                   max_codeword_length=spec['max_codeword_length'],raw_pattern=encoded,
                   both_original_and_auxiliary_capacity_must_be_sufficient=True)
    digest = hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return dict(sha256=digest,payload=payload,observed_atom_ids=labels,
                original_domain=domain,not_full_key_count_isomorphism=True)

def transport_witness(witness, source, target, queries=()):
    a = canonical_signature(source); b = canonical_signature(target)
    if a is None or b is None or a['payload'] != b['payload']:
        raise ValueError('Exact positive-equation signature and sufficient capacities required')
    if not isinstance(queries,(list,tuple)) or len(queries)>128:
        raise ValueError('Bounded existing reading queries required')
    words = sorted(set(map(tuple,source['plaintext_words'])))
    raws = sorted(set(source['observed_occurrences']))
    if any(not isinstance(q,(list,tuple)) or len(q)!=2 or tuple(q[0]) not in words or q[1] not in raws for q in queries):
        raise ValueError('Reading query outside registered model')
    bindings = witness['bindings']; key = dict(bindings)
    if (len(key)!=len(bindings) or any(type(u) is not int for u in key) or not set(key)<=set(source['unit_inventory'])
            or len(set(key.values()))!=len(key)
            or any(type(v) is not str or not 1<=len(v)<=source['max_codeword_length']
                   or not set(v)<=set(a['observed_atom_ids']) for v in key.values())):
        raise ValueError('Injective partial literal witness on observed atoms required')
    certain = [[i for i,w in enumerate(words) if set(w)<=set(key) and ''.join(key[u] for u in w)==raw] for raw in raws]
    if witness.get('certain_lexical_witness_indices')!=certain or not all(certain) or any(not set(w)<=set(key) or ''.join(key[u] for u in w)!=raw for w,raw in queries):
        raise ValueError('Required observation/query witnesses must be fully bound')
    unassigned = [u for u in source['unit_inventory'] if u not in key]
    if witness['unassigned_units']!=unassigned or witness['full_completion_count']!=math.perm(a['original_domain']-len(key),len(unassigned)):
        raise ValueError('Original witness capacity/count mismatch')
    reverse = {i:c for c,i in b['observed_atom_ids'].items()}
    rename = {c:reverse[i] for c,i in a['observed_atom_ids'].items()}
    mapped = {u:''.join(rename[c] for c in value) for u,value in key.items()}
    target_raws = sorted(set(target['observed_occurrences']))
    target_certain = [[i for i,w in enumerate(words) if set(w)<=set(mapped) and ''.join(mapped[u] for u in w)==raw] for raw in target_raws]
    assert all(target_certain)
    mapped_queries = [[list(w),''.join(rename[c] for c in raw)] for w,raw in queries]
    assert all(''.join(mapped[u] for u in w)==raw for w,raw in mapped_queries)
    return dict(bindings=[[u,mapped[u]] for u in sorted(mapped)],unassigned_units=unassigned,
                full_completion_count=math.perm(b['original_domain']-len(mapped),len(unassigned)),
                certain_lexical_witness_indices=target_certain,transported_queries=mapped_queries,
                atom_bijection=[[c,rename[c]] for c in a['observed_atom_ids']],
                source_completion_count=witness['full_completion_count'],
                not_full_key_count_isomorphism=True,no_translation_claim=True)
