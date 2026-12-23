"""Artificial fixed composite signs over a literal known source; no native claim."""
from collections import Counter
import random

def ngram_rankings(words,lengths):
    if any(not isinstance(w,str) or not w for w in words):raise ValueError('Nonempty literal words')
    if any(type(n) is not int or not 2<=n<=4 for n in lengths):raise ValueError('Qualified chunk lengths2..4')
    result={}
    for n in lengths:
        counts=Counter(w[i:i+n] for w in words for i in range(len(w)-n+1))
        result[n]=[dict(value=v,count=k) for v,k in sorted(counts.items(),key=lambda x:(-x[1],x[0]))]
    return result

def make_codebook(words,lengths,seed,top=8,max_units=64):
    if not words or type(seed) is not int or type(top) is not int or top<1:raise ValueError('Design words and controls')
    chars=sorted(set(''.join(words)));rankings=ngram_rankings(words,lengths)
    selected=[r['value'] for n in lengths for r in rankings[n][:top]]
    values=sorted(set(chars+selected))
    if len(values)>max_units:raise ValueError('NOTREADY unit inventory exceeds registered bound')
    labels=list(range(len(values)));random.Random(seed).shuffle(labels)
    bindings=sorted([[u,v] for v,u in zip(values,labels)])
    return dict(bindings=bindings,unit_inventory=list(range(len(values))),design_characters=chars,
        selected_composites=selected,pre_permutation_sorted_values=values,
        permuted_unit_labels=labels,seed=seed,top_per_length=top,rankings=rankings)

def encode_literal(word,bindings):
    key=dict(bindings);reverse={v:u for u,v in bindings}
    if not isinstance(word,str) or not word or len(key)!=len(bindings) or len(reverse)!=len(key) or any(not isinstance(v,str) or not v for v in key.values()):
        raise ValueError('Literal word and injective nonempty codebook')
    singles={v:u for v,u in reverse.items() if len(v)==1}
    if any(ch not in singles for v in reverse for ch in v):raise ValueError('Complete single-character fallback required')
    unknown=sorted(set(word)-set(singles))
    if unknown:return dict(status='TEACHER_UNDEFINED',unknown_characters=unknown,canonical_units=None,single_units=None)
    lengths=sorted({len(v) for v in reverse},reverse=True);units=[];i=0
    while i<len(word):
        value=next(word[i:i+n] for n in lengths if len(word[i:i+n])==n and word[i:i+n] in reverse)
        units.append(reverse[value]);i+=len(value)
    return dict(status='DEFINED',unknown_characters=[],canonical_units=units,single_units=[singles[ch] for ch in word])

def alias_certificates(bindings):
    key=dict(bindings);reverse={v:u for u,v in bindings};out=[]
    for u,v in sorted(key.items()):
        if len(v)>1:out.append(dict(composite_units=[u],single_units=[reverse[c] for c in v],plaintext=v,distinct_native_sequences=True))
    return out

def first_distinct_indices(words,count):
    seen=set();out=[]
    for i,w in enumerate(words):
        if w not in seen:seen.add(w);out.append(i)
        if len(out)==count:break
    if len(out)!=count:raise ValueError('Insufficient distinct anchor words')
    return out

def novelty_role(word,anchors,design_words):
    return 'ANCHOR_TYPE' if word in anchors else 'DESIGN_OTHER_TYPE' if word in design_words else 'NEW_AFTER_DESIGN'

