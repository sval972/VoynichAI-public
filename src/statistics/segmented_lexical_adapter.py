"""Exact finite surrogate for a fixed plaintext unitizer, not a native reading."""
from tools.E468_unit_views import groups,MODES

def adapt(encoded,vocabulary,mode):
    if mode not in MODES or not encoded or any(not row or any(type(u) is not int or u<0 for u in row) for row in encoded):raise ValueError('Declared mode and nonempty opaque unit rows required')
    if any(type(w) is not str or not w for w in vocabulary):raise ValueError('Literal nonempty vocabulary strings required')
    units=sorted({u for row in encoded for u in row});words=sorted(set(vocabulary));partitions={w:groups(w,mode) for w in words}
    if any(''.join(parts)!=w for w,parts in partitions.items()):raise ValueError('Lossless plaintext partition required')
    values=sorted({v for parts in partitions.values() for v in parts})
    if len(units)>6400 or len(values)>65534:raise ValueError('Surrogate alphabet bound exceeded')
    cipher={u:chr(0xE000+i) for i,u in enumerate(units)};plain={v:chr(0xF0000+i) for i,v in enumerate(values)};all_queries=[''.join(cipher[u] for u in row) for row in encoded];queries=list(dict.fromkeys(all_queries));qindex={q:i for i,q in enumerate(queries)};dictionary=[''.join(plain[v] for v in partitions[w]) for w in words]
    if len(set(dictionary))!=len(words):raise ValueError('Distinct literal words must retain distinct unit sequences')
    return dict(mode=mode,cipher_bridge=[[u,c] for u,c in cipher.items()],plain_bridge=[[v,c] for v,c in plain.items()],vocabulary_rows=[dict(word=w,units=partitions[w],surrogate=label) for w,label in zip(words,dictionary)],queries=queries,dictionary=dictionary,original_encoded_rows=encoded,occurrence_query_indices=[qindex[q] for q in all_queries],no_word_or_Unicode_normalization=True,source_unitizer_is_an_assumption=True)

def decode_key(adapter,key):
    cipher_inverse={c:u for u,c in adapter['cipher_bridge']};plain_inverse={c:v for v,c in adapter['plain_bridge']};mapping=dict(key)
    if len(mapping)!=len(key) or set(mapping)!=set(cipher_inverse) or len(set(mapping.values()))!=len(mapping) or any(c not in plain_inverse for c in mapping.values()):raise ValueError('Complete observed-unit bijection required')
    return [[u,plain_inverse[mapping[c]]] for u,c in adapter['cipher_bridge']]

def encoder_consistency(encoded,key,mode):
    mapping=dict(key)
    if len(mapping)!=len(key) or len(set(mapping.values()))!=len(mapping) or any(u not in mapping for row in encoded for u in row):raise ValueError('Injective key covering all observed units required')
    rows=[]
    for index,row in enumerate(encoded):
        emissions=[mapping[u] for u in row];text=''.join(emissions);partition=groups(text,mode);same=partition==emissions
        rows.append(dict(word_index=index,consistent=same,decoded=text,emissions=emissions,unitizer_partition=partition))
    return rows
