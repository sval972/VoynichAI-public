"""Fixed Laplace-one Markov model on the already permitted E212 context prefixes."""
from collections import Counter
from fractions import Fraction as F
from itertools import product


def count_context(paragraphs, letters):
    if not isinstance(letters,(list,tuple,str)) or not letters or len(set(letters))!=len(letters) or any(not isinstance(c,str) or len(c)!=1 for c in letters):
        raise ValueError('distinct one-character labels')
    if not isinstance(paragraphs,(list,tuple)) or any(not isinstance(s,str) or set(s)-set(letters) for s in paragraphs):
        raise ValueError('canonical paragraphs')
    uni=Counter({c:0 for c in letters});pairs=Counter({''.join(t):0 for t in product(letters,repeat=2)});triples=Counter({''.join(t):0 for t in product(letters,repeat=3)})
    for s in paragraphs:
        uni.update(s);pairs.update(s[i:i+2] for i in range(len(s)-1));triples.update(s[i:i+3] for i in range(len(s)-2))
    return dict(total=sum(uni.values()),unigrams=dict(sorted(uni.items())),pairs=dict(sorted(pairs.items())),triples=dict(sorted(triples.items())),paragraphs=len(paragraphs))


def model_weights(counts, letters, order):
    K=len(letters)
    if type(order) is not int or order not in (2,3) or not K or len(set(letters))!=K:raise ValueError('order and labels')
    names=('unigrams','pairs','triples')
    for n,name in enumerate(names,1):
        if set(counts[name])!={''.join(t) for t in product(letters,repeat=n)} or any(type(v)is not int or v<0 for v in counts[name].values()):raise ValueError('complete literal count table')
    if type(counts['total'])is not int or counts['total']!=sum(counts['unigrams'].values()):raise ValueError('total')
    u,b,t=(counts[n] for n in names);w={}
    for i,a in enumerate(letters):
        w[i,]=F(K*(u[a]+1),counts['total']+K)
        den=sum(b[a+c] for c in letters)+K
        for j,c in enumerate(letters):
            w[i,j]=F(K*(b[a+c]+1),den)
            if order==3:
                den3=sum(t[a+c+d] for d in letters)+K
                for k,d in enumerate(letters):w[i,j,k]=F(K*(t[a+c+d]+1),den3)
    return w
