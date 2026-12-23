"""Finite width-44 boundary edit certificates. No corpus access."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from tools.stock_occurrence_bound import charges, direct


def invariant(stream, a, b):
    shared = (set(a) & set(b)) | {0, len(stream)}
    offsets = sorted(shared | set(a) | set(b))
    return [(i,j) for i,j in zip(offsets,offsets[1:]) if i in shared and j in shared]


def proof(lines, rows):
    spans=[(key,s,invariant(s,a,b)) for key,s,a,b in lines]
    counts=Counter(s[i:j] for _,s,blocks in spans for i,j in blocks)
    words=sorted(counts)
    values,budget=charges({"words":words},[r for r in rows if r[0] in counts])
    total=sum(values)
    margin=total-budget
    removed=direct([counts[w] for w in words],values,margin)
    shares={w:Fraction(v,counts[w]) for w,v in zip(words,values)}
    credits=[]
    for _,s,blocks in spans:
        by_offset=defaultdict(Fraction)
        for i,j in blocks:
            for offset in range(max(i,1),min(j,len(s)-1)+1):
                by_offset[offset]+=shares[s[i:j]]
        credits.extend(by_offset.values())
    current=Fraction(0)
    n=0
    for credit in sorted(credits,reverse=True):
        if current>=margin: break
        current+=credit
        n+=1
    if current<margin:
        raise ValueError("no finite edit bound from available offsets")
    return dict(budget=budget,total=total,occurrences=removed,adjacency=n)


def choose_stocks(lines, certificate, width=44):
    ref=Counter(s[i:j] for _,s,a,b in lines for i,j in invariant(s,a,b))
    alphabet=sorted({ch for _,s,_,_ in lines for ch in s})
    stocks=[{""} for _ in range(3)]
    for i,ch in enumerate(alphabet):
        stocks[i%3].add(ch)
    if max(map(len,stocks))>width: raise ValueError("singleton capacity")
    usage=[Counter() for _ in stocks]
    for w,cut in zip(certificate["words"],certificate["cuts"],strict=True):
        for role,piece in enumerate(cut):
            if ref[w]: usage[role][piece]+=ref[w]
    for role,stock in enumerate(stocks):
        for p in sorted(usage[role],key=lambda p:(-usage[role][p],p)):
            if len(stock)>=width:break
            stock.add(p)
    return [sorted(stock) for stock in stocks]


def best_path(stream, mandatory, optional, vocabulary, maxlen):
    # Missing all required cuts is the initial cost. Placing one saves one edit.
    costs=[None]*(len(stream)+1)
    costs[0]=(len(mandatory),())
    for j in range(1,len(costs)):
        inc=0 if j==len(stream) or j in optional else (-1 if j in mandatory else 1)
        paths=((costs[i][0]+inc,costs[i][1]+((j,) if j<len(stream) else ()))
               for i in range(max(0,j-maxlen),j)
               if costs[i] is not None and stream[i:j] in vocabulary)
        costs[j]=min(paths,default=None)
    return costs[-1]


def construct(lines,stocks,mode):
    vocab={"".join(triple) for triple in product(*stocks)}-{""}
    maxlen=max(map(len,vocab))
    paths={};total=0
    for key,s,a,b in lines:
        a,b=set(a),set(b)
        choices=[(a,set()),(b,set())] if mode=="witness" else [(a&b,a^b)]
        cost,path=min(best_path(s,x,y,vocab,maxlen) for x,y in choices)
        paths[key]=list(path);total+=cost
    return paths,total


def evaluate(lines,cert,mode):
    schedules={n:proof(lines,v) for n,v in cert["prices"].items()}
    floor=max(max((r["occurrences"]+1)//2,r["adjacency"]) for r in schedules.values())
    stocks=choose_stocks(lines,cert)
    cuts,upper=construct(lines,stocks,mode)
    assert 0<=floor<=upper
    return dict(proofs=schedules,lower=floor,upper=upper,cuts=cuts,stocks=stocks)
