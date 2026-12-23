"""Exact IID card-choice surrogate, explicitly not finite-deck likelihood."""
from fractions import Fraction as F
from itertools import product

def rejection_conditioned(raw, safe):
    if not isinstance(raw,dict) or not raw or any(isinstance(v,bool) or not isinstance(v,(int,F)) or v<=0 for v in raw.values()):raise ValueError('positive exact distribution')
    if sum(raw.values())!=1:raise ValueError('normalized raw distribution')
    if not isinstance(safe,(set,frozenset)) or not safe or not safe<=raw.keys():raise ValueError('nonempty supported safe choices')
    acceptance=sum((F(raw[k]) for k in safe),F(0))
    return {k:F(raw[k])/acceptance for k in sorted(safe)},acceptance

def finite_fuse(raw,safe,retries):
    if type(retries)is not int or retries<1:raise ValueError('positive literal retry cap')
    conditioned,A=rejection_conditioned(raw,safe);r=1-A
    return {k:(conditioned[k]*(1-r**retries) if k in safe else F(raw[k])*r**(retries-1)) for k in sorted(raw)}

def derive_emissions(unigrams,bigrams,card_counts):
    if not isinstance(card_counts,dict) or not card_counts or any(type(v)is not int or v<=0 for v in card_counts.values()):raise ValueError('positive integer card counts')
    total=sum(card_counts.values());P={t:F(v,total) for t,v in card_counts.items()};tables=set(P);U={};B={}
    for row in unigrams:
        if not row['active']:continue
        tag,t,a=row['code'].split('_');plain=row['plaintext'];glyph=row['ciphertext']
        if tag!='unigram' or a!=plain or len(plain)!=1 or t not in tables or not glyph:raise ValueError('literal unigram table row')
        if (plain,t) in U:raise ValueError('duplicate unigram table row')
        U[plain,t]=glyph
    alphabet=sorted({p for p,t in U})
    if not alphabet or set(U)!={(a,t) for a in alphabet for t in tables}:raise ValueError('complete unigram table choices')
    for row in bigrams:
        if not row['active']:continue
        tag,t,a=row['prefix_code'].split('_');tag2,u,b=row['suffix_code'].split('_');plain=row['plaintext'];glyph=row['ciphertext']
        if tag!='prefix' or tag2!='suffix' or a+b!=plain or a not in alphabet or b not in alphabet or t not in tables or u not in tables or not glyph or type(row['v2_safe'])is not bool:raise ValueError('literal bigram table row')
        key=(plain,t,u)
        if key in B:raise ValueError('duplicate bigram table row')
        B[key]=(glyph,row['v2_safe'])
    if set(B)!={(''.join(p),t,u) for p in product(alphabet,repeat=2) for t in tables for u in tables}:raise ValueError('complete bigram table choices')
    emissions={};acceptance={}
    for a in alphabet:
        for t in sorted(tables):
            key=(U[a,t],a);emissions[key]=emissions.get(key,F(0))+P[t]
    for a,b in product(alphabet,repeat=2):
        p=a+b;raw={(t,u):P[t]*P[u] for t in tables for u in tables};safe={(t,u) for t,u in raw if B[p,t,u][1]};conditioned,A=rejection_conditioned(raw,safe);acceptance[p]=A
        for (t,u),v in conditioned.items():
            key=(B[p,t,u][0],p);emissions[key]=emissions.get(key,F(0))+v
    book={}
    for glyph,p in sorted(emissions):book.setdefault(glyph,[]).append(p)
    return book,emissions,acceptance
