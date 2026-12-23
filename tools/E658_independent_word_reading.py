"""Literal per-unit length vectors, no recursive producer."""
import itertools,collections,math

def independent_candidate(word,raw,units,alphabet,partial):
    p=dict(partial);D=len(alphabet)+len(alphabet)**2
    assert len(p)==len(set(p.values())) and set(p)<=set(units)
    if D<len(units):return False
    if not sum(len(p[u]) if u in p else 1 for u in word)<=len(raw)<=sum(len(p[u]) if u in p else 2 for u in word):return False
    if set(word)<=set(p):return ''.join(p[u] for u in word)==raw
    unknown=sorted(set(word)-set(p));freq=collections.Counter(word);fixed=sum(n*len(p[u]) for u,n in freq.items() if u in p);needed=len(raw)-fixed
    for lengths in itertools.product((1,2),repeat=len(unknown)):
        if sum(freq[u]*n for u,n in zip(unknown,lengths))!=needed:continue
        lens=dict(zip(unknown,lengths));key=dict(p);owner={v:u for u,v in key.items()};offset=0;ok=True
        for u in word:
            n=len(p[u]) if u in p else lens[u];v=raw[offset:offset+n];offset+=n
            if len(v)!=n or (u in key and key[u]!=v) or (v in owner and owner[v]!=u):ok=False;break
            key[u]=v;owner[v]=u
        if ok and offset==len(raw):return True
    return False

def verify_witness(word,raw,units,alphabet,partial,result):
    assert result['status']=='COMPLETE_POSSIBLE'
    p=dict(partial);key=dict(result['bindings']);D=len(alphabet)+len(alphabet)**2
    assert len(key)==len(result['bindings'])==len(set(key.values())) and set(key)<=set(units) and set(word)<=set(key)
    assert all(key[u]==v for u,v in p.items()) and all(1<=len(v)<=2 and set(v)<=set(alphabet) for v in key.values())
    assert ''.join(key[u] for u in word)==raw and result['full_completion_count']==math.perm(D-len(key),len(units)-len(key))>0
    return True

