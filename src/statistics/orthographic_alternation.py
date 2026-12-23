"""Known-answer discrimination of retained and deleted written vowel letters."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import pairwise
import numpy as np

VOWELS = frozenset("aeiou")
SIZE = 2048


@lru_cache(maxsize=None)
def pieces(char, mixed):
    code = 3*ord(char)
    if mixed and sha256(char.encode("utf8")).digest()[0]%2:
        return (code+1,code+2)
    return (code,)


def record(word, deleted, mixed):
    return tuple(s for c in word if not deleted or c not in VOWELS for s in pieces(c,mixed))


def learn_joins(words):
    previous, following, support = defaultdict(set), defaultdict(set), Counter()
    for word in set(words):
        support.update(set(pairwise(word)))
        for i,c in enumerate(word):
            previous[c].add(word[i-1] if i else None)
            following[c].add(word[i+1] if i+1 < len(word) else None)
    candidates = [(a,b) for (a,b),n in support.items()
                  if a!=b and n>=8 and following[a]=={b} and previous[b]=={a}]
    degrees = Counter(c for pair in candidates for c in pair)
    return {pair:-i-1 for i,pair in enumerate(sorted(candidates))
            if all(degrees[c]==1 for c in pair)}


def join(word, pairs):
    i = 0
    out = []
    while i<len(word):
        unit = pairs.get(word[i:i+2])
        if unit is None:
            out.append(word[i])
            i += 1
        else:
            out.append(unit)
            i += 2
    return tuple(out)


@lru_cache(maxsize=16)
def masks(n):
    ids = np.arange(1<<max(n-1,0),dtype=np.int32)
    return np.column_stack([np.zeros(len(ids),dtype=bool)]+[(ids & (1<<(i-1)))!=0 for i in range(1,n)])


def learn(words, audit):
    mass = Counter(c for w in words for c in w)
    stock = sorted(mass,key=lambda c:(-mass[c],c))[:16]
    if not stock:
        return {},0
    ids = {c:i for i,c in enumerate(stock)}
    graph = Counter(tuple(sorted((ids[a],ids[b]))) for w in words for a,b in pairwise(w)
                    if a!=b and a in ids and b in ids)
    choices = masks(len(stock))
    scores = np.zeros(len(choices),dtype=np.int64)
    for (a,b),n in graph.items():
        scores += n*(choices[:,a]!=choices[:,b])
    ix = int(np.argmax(scores))
    if audit:
        # Across-cut mass equals incident degree on one side minus twice its internal edges.
        degrees = np.zeros(len(stock),dtype=np.int64)
        counted = np.zeros_like(scores)
        for (a,b),n in graph.items():
            degrees[a]+=n
            degrees[b]+=n
            counted+=2*n*(choices[:,a]&choices[:,b])
        assert np.array_equal(choices@degrees-counted,scores)
    return {c:int(b) for c,b in zip(stock,choices[ix])},int(scores[ix])


def evaluate(fitting, queries, fused, plain_truth, audit):
    pairs = learn_joins(fitting) if fused else {}
    fit = [join(w,pairs) for w in fitting if w]
    seen = set(fit)
    words = [join(w,pairs) for w in queries if w]
    held = [w for w in words if w not in seen]
    classes, best = learn(fit,audit)
    strata = defaultdict(Counter)
    total = count = opposite = 0
    for w in held:
        for i,(a,b) in enumerate(pairwise(w)):
            total+=1
            if a in classes and b in classes:
                x,y = classes[a],classes[b]
                count+=1
                opposite+=x!=y
                strata[len(w),i][x,y]+=1
    expected = 0.
    for v in strata.values():
        n = sum(v.values())
        x = v[1,0]+v[1,1]
        y = v[0,1]+v[1,1]
        expected += ((n-x)*y+x*(n-y))/n
    accuracy=None
    if plain_truth:
        # Plain letters have no synthetic suffix. Score only unmerged single-letter inputs.
        by = {t:[b for c,b in classes.items() if c>=0 and (chr(c//3) in VOWELS)==t]
              for t in (True,False)}
        if all(by.values()):
            v,c = (sum(by[t])/len(by[t]) for t in (True,False))
            accuracy = max((v+1-c)/2,(c+1-v)/2)
    return dict(score=(opposite-expected)/count if count else None,eligible=count,total_edges=total,
                analyzed=count>=200 and 2*count>=total,held_tokens=len(held),query_tokens=len(words),
                joins=len(pairs),stock=sorted(classes.items()),max_cut=best,accuracy=accuracy)


def chunks(words,audit,limit=8):
    out=[]
    for i in range(min(limit,len(words)//SIZE)):
        original = words[i*SIZE:(i+1)*SIZE]
        cases={}
        for deleted in (False,True):
            for mixed in (False,True):
                ws=[record(w,deleted,mixed) for w in original]
                for fused in (False,True):
                    tag = ("deleted" if deleted else "present","mixed" if mixed else "plain","fused" if fused else "raw")
                    cases["/".join(tag)] = evaluate(ws[:SIZE//2],ws[SIZE//2:],fused,
                                                   not deleted and not mixed,audit)
        out.append(cases)
    return out


def decision(books):
    out={}
    for pipeline in ("raw","fused"):
        for modes in (("plain",),("plain","mixed")):
            def collect(names,condition):
                return [r["/".join((condition,mode,pipeline))] for name in names for r in books[name] for mode in modes]
            fit=[collect(("Latin_GEN","Latin_EXO"),s) for s in ("present","deleted")]
            ext=[collect(("ITTB",),s) for s in ("present","deleted")]
            support=min(len(r) for r in books.values())>=3 and all(r["analyzed"] for side in fit+ext for r in side)
            if not all(r["score"] is not None for side in fit+ext for r in side) or not all(fit+ext):
                out[(pipeline+"_"+"+".join(modes))] = {"support":False,"passed":False}
                continue
            low=min(r["score"] for r in fit[0])
            high=max(r["score"] for r in fit[1])
            threshold=(low+high)/2
            correct=[sum((r["score"]>threshold if i==0 else r["score"]<threshold) for r in side)
                     for i,side in enumerate(ext)]
            accuracy=[r["present/plain/"+pipeline]["accuracy"] for r in books["ITTB"]]
            accurate=all(v is not None and v>=.85 for v in accuracy)
            out[pipeline+"_"+"+".join(modes)]=dict(support=support,positive_low=low,negative_high=high,
                threshold=threshold,correct=correct,external=[len(x) for x in ext],accuracy=accuracy,
                passed=support and low>high and all(n==len(side) for n,side in zip(correct,ext)) and accurate)
    return out
