"""Exact one-edit spelling prediction with a common marginal route family."""

from collections import Counter, defaultdict
from fractions import Fraction
from string import ascii_lowercase


ALPHABET = ascii_lowercase
HALF = Fraction(1,2)
SHRINK = 8
LAWS = ('GLOBAL','LOCAL','WORD')


def region(i, n):
    return 'ONLY' if n==1 else 'FIRST' if i==0 else 'LAST' if i==n-1 else 'BODY'


def paths(word):
    out = defaultdict(list)
    for i,old in enumerate(word):
        context = (word[i-1:i] if i else '', word[i+1:i+2])
        for new in ALPHABET:
            if new!=old:
                out[word[:i]+new+word[i+1:]].append((('SUB',old,region(i,len(word))),context,new))
        if len(word)>1:
            out[word[:i]+word[i+1:]].append((('DEL',old,region(i,len(word))),context,''))
    for i in range(len(word)+1):
        context = (word[i-1:i] if i else '', word[i:i+1])
        for new in ALPHABET:
            out[word[:i]+new+word[i:]].append((('INS','',region(i,len(word)+1)),context,new))
    assert word not in out and '' not in out
    return dict(out)


def fit(events):
    family, context, pairs = defaultdict(Counter),defaultdict(Counter),defaultdict(Counter)
    for source,target in events:
        routes = paths(source)[target]
        for key,neighbors,new in routes:
            weight = Fraction(1,len(routes))
            family[key][new] += weight
            context[key,neighbors][new] += weight
        pairs[source][target] += 1
    return family,context,pairs


def forecast(source, model, audit=False):
    family, context, pairs = model
    candidates = paths(source)
    opportunities = Counter(k for rs in candidates.values() for k,_,_ in rs)
    count = {k:len(ALPHABET)-1 if k[0]=='SUB' else len(ALPHABET) if k[0]=='INS' else 1
             for k in opportunities}
    assert all(opportunities[k]%count[k]==0 for k in opportunities)
    totals = {k:family[k].total() for k in opportunities}
    mass = {k:totals[k]+HALF for k in opportunities}
    scale = sum(mass.values())
    source_pairs = pairs.get(source,Counter())
    seen = source_pairs.total()
    results = {k:{} for k in LAWS}
    for word,rs in sorted(candidates.items()):
        global_score = local_score = Fraction()
        for k, neighbors, new in rs:
            by_context = context[k,neighbors]
            route = mass[k]*count[k]/(scale*opportunities[k])
            p_global = (family[k][new]+HALF)/(totals[k]+HALF*count[k])
            if audit:
                n = by_context.total()
                mixing = Fraction(SHRINK)/(n+SHRINK)
                p_local = (by_context[new]/n)*(1-mixing)+mixing*p_global if n else p_global
            else:
                p_local = (by_context[new]+SHRINK*p_global)/(by_context.total()+SHRINK)
            global_score += route*p_global
            local_score += route*p_local
        results['GLOBAL'][word] = global_score
        results['LOCAL'][word] = local_score
        results['WORD'][word] = (source_pairs[word]+SHRINK*global_score)/(seen+SHRINK)
    assert all(sum(p.values())==1 and min(p.values())>0 for p in results.values())
    return results
