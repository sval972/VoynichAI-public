"""Conditional word allocations given the page stocks and the recorded slot shapes."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations
from math import comb,exp,expm1,fsum,log,log1p
from random import Random

from src.models.ordered_parent_tree import edge_counts,log_factors,sample_parents,shapes
from src.statistics.unit_edit_support import erasure_contexts,one_unit_pair,unit_heads

LAWS=("BAG","INDEPENDENT","TREE")


def relation(units,audit=False):
    heads=unit_heads(units)
    @lru_cache(maxsize=8192)
    def signatures(word):
        return frozenset(erasure_contexts(word,heads))
    @lru_cache(maxsize=65536)
    def classify(x,y):
        if x==y:return "exact"
        if len(x)==len(y) and sum(a!=b for a,b in zip(x,y))==1:return "typed"
        if abs(len(x)-len(y))>5:return "other"
        related=one_unit_pair(x,y,units) if audit else not signatures(x).isdisjoint(signatures(y))
        return "added" if related else "other"
    return lambda x,y:classify(min(x,y),max(x,y))


def slots(words):
    n=len(words)
    for i,w in enumerate(words):
        role="single" if n==1 else "first" if i==0 else "last" if i==n-1 else "internal"
        yield (len(w),w.startswith("q"),w.endswith("y"),role)


def stocks(lines):
    bank=defaultdict(Counter)
    for words in lines:
        for cell,w in zip(slots(words),words):bank[cell][w]+=1
    return bank


def take(stock,word):
    assert stock[word]>0
    stock[word]-=1
    if not stock[word]:del stock[word]


def observe(lines,kind):
    bank=stocks(lines)
    ledger=[]
    fit=Counter()
    for words in lines:
        rows=[]
        base=0.
        responsive=0
        marginals=edge_counts(len(words))
        for j,(cell,word) in enumerate(zip(slots(words),words)):
            stock=bank[cell]
            total=sum(stock.values())
            base+=log(stock[word]/total)
            row=[]
            distinct_masks=set()
            for i,parent in enumerate(words[:j]):
                alternatives=frozenset(w for w in stock if kind(w,parent)=="added")
                available=sum(stock[w] for w in alternatives)
                hit=int(word in alternatives)
                if 0<available<total:distinct_masks.add(alternatives)
                row.append((available,total,hit))
                key=(available,total,hit)
                fit[key]+=marginals[j][i]/shapes(len(words))
            responsive+=len(distinct_masks)>=2
            rows.append(row)
            take(stock,word)
        ledger.append(dict(base=base,rows=rows,responsive=responsive))
    assert not any(bank.values())
    return ledger,fit


def derivative(hist,theta):
    odds=exp(theta)
    return fsum(count*(hit-(odds*yes)/(total-yes+odds*yes)) for (yes,total,hit),count in hist.items())-theta


def strength(hist):
    lo,hi=-log(16),log(16)
    if derivative(hist,lo)<=0:return lo
    if derivative(hist,hi)>=0:return hi
    for _ in range(52):
        mid=(lo+hi)/2
        if derivative(hist,mid)>0:lo=mid
        else:hi=mid
    return (lo+hi)/2


def score(entry,theta,audit=False):
    alpha=expm1(theta)
    if audit:
        rows=[[log(exp(theta*hit)/(1+alpha*yes/total)) for yes,total,hit in row] for row in entry["rows"]]
    else:
        rows=[[theta*hit-log1p(alpha*yes/total) for yes,total,hit in row] for row in entry["rows"]]
    tree,ind=log_factors(rows,audit)
    base=entry["base"]
    return dict(BAG=base,INDEPENDENT=base+ind,TREE=base+tree)


def generate(lines,kind,theta,law,seed):
    assert law in LAWS
    rng=Random(seed)
    bank=stocks(lines)
    output=[]
    for words in lines:
        parents=sample_parents(len(words),law=="TREE",rng) if law!="BAG" else [-1]*len(words)
        produced=[]
        for cell,parent in zip(slots(words),parents):
            stock=bank[cell]
            choices=sorted(stock)
            weights=[stock[w]*(exp(theta) if parent>=0 and kind(produced[parent],w)=="added" else 1.) for w in choices]
            draw=rng.random()*fsum(weights)
            chosen=choices[-1]
            for w,weight in zip(choices,weights):
                draw-=weight
                if draw<0:
                    chosen=w
                    break
            take(stock,chosen)
            produced.append(chosen)
        output.append(produced)
    assert not any(bank.values()) and stocks(lines)==stocks(output)
    return output


def moments(words,kind,audit=False):
    n=len(words)
    matches=Counter()
    edges=[]
    for i,j in combinations(range(n),2):
        tag=kind(words[i],words[j])
        matches[tag]+=1
        if tag=="added":edges.append((i,j))
    adjacent=sum(j==i+1 for i,j in edges)
    if audit:
        # For each possible inner edge, count strict spanning and crossing edges.
        signed=sum(sum(a<i<b<j for a,b in edges)-sum(a<i<j<b for a,b in edges) for i,j in edges)
    else:
        signed=sum(int(a<c<b<d)-int(a<c<d<b) for (a,b),(c,d) in combinations(edges,2))
    return [comb(n,2),max(0,n-1),comb(n,4),matches["exact"],matches["typed"],len(edges),adjacent,signed]
