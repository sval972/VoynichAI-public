"""Explicit oracle-retaining lexical controls; no source repair or language choice."""
from hashlib import sha256
from math import ceil


def variants(base,external,omitted):
    if any(not isinstance(w,str) or not w for w in list(base)+list(external)):
        raise ValueError('Nonempty literal words required')
    base=sorted(set(base));external=sorted(set(external))
    if omitted not in base:raise ValueError('Omitted diagnostic word must be present in base')
    extras=sorted(set(external)-set(base),key=lambda w:(sha256(('E536_EXTRA_V1\0'+w).encode('utf8')).hexdigest(),w))
    rows=[]
    for fraction in [0,10,25,50,100]:
        n=ceil(len(extras)*fraction/100)
        rows.append(dict(identity=f'ORACLE_PLUS_{fraction:03d}',vocabulary=sorted(set(base)|set(extras[:n])),extra_words=extras[:n],oracle_base_retained=True))
    rows.append(dict(identity='ORACLE_PLUS_100_OMIT_FIRST',vocabulary=sorted((set(base)|set(extras))-{omitted}),omitted_literal_word=omitted,oracle_base_retained=False))
    rows.append(dict(identity='EXTERNAL_ONLY',vocabulary=external,oracle_base_retained=False))
    return rows
