"""Exact annotated partition of local one-substitution excess under slot permutation."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb
from src.statistics.lemma_control import sentences, eligible

LEVELS=("POS","FEATURES")
CATEGORIES=("same_inflection","same_other","distinct_case_number","distinct_other")


def corpus_blocks(raw):
    block=[]
    for comments,rows in sentences(raw):
        ids=[s[12:] for s in comments if s.startswith("# sent_id = ")]
        assert len(ids)==1
        tokens,dispositions=eligible(rows)
        assert len({t[0] for t in tokens})==len(tokens)
        tail=[(w,lemma,pos,tuple(sorted(attrs)),j==len(tokens)-1)
              for j,(idx,w,lemma,pos,attrs) in enumerate(tokens) if j]
        block.append((ids[0],tail,Counter(r[2] for r in dispositions),bool(tokens)))
        if len(block)==100:
            yield block
            block=[]
    if block:
        yield block


def category(x,y):
    if x[1]==y[1]:
        return 0 if x[2]==y[2] and x[3] and y[3] and x[3]!=y[3] else 1
    def dimension(attrs,prefix):
        return tuple(a for a in attrs if a.startswith(prefix))
    if all(dimension(x[3],k) and dimension(x[3],k)==dimension(y[3],k) for k in ("Case=","Number=")):
        return 2
    return 3


def cell(x,level):
    return (len(x[0]),x[2],x[4],x[3] if level=="FEATURES" else ())


def one_sub(a,b):
    return len(a)==len(b) and sum(c!=d for c,d in zip(a,b))==1


def surface_edges(forms,audit):
    if audit:
        lengths=defaultdict(list)
        for w in sorted(forms):
            lengths[len(w)].append(w)
        for family in lengths.values():
            for a,b in combinations(family,2):
                if one_sub(a,b):
                    yield a,b
    else:
        patterns=defaultdict(list)
        for w in sorted(forms):
            for i in range(len(w)):
                patterns[i,w[:i],w[i+1:]].append(w)
        for family in patterns.values():
            yield from combinations(family,2)


def analyze(block,audit=False):
    forms=defaultdict(Counter)
    observed=[0]*4
    opportunities=0
    slots={level:Counter() for level in LEVELS}
    counts={level:Counter() for level in LEVELS}
    sources=Counter()
    initial=0
    for _,tail,disposition,had_first in block:
        initial+=had_first
        sources.update(disposition)
        local=defaultdict(Counter)
        for t in tail:
            local[t[0]][t]+=1
            forms[t[0]][t]+=1
        if audit:
            for x,y in combinations(tail,2):
                if len(x[0])!=len(y[0]):
                    continue
                opportunities+=1
                if one_sub(x[0],y[0]):
                    observed[category(x,y)]+=1
                for level in LEVELS:
                    p,q=sorted((cell(x,level),cell(y,level)))
                    slots[level][p,q]+=1
        else:
            opportunities+=sum(comb(n,2) for n in Counter(len(t[0]) for t in tail).values())
            for a,b in surface_edges(local,False):
                for x,n in local[a].items():
                    for y,m in local[b].items():
                        observed[category(x,y)]+=n*m
        for level in LEVELS:
            tally=Counter(cell(t,level) for t in tail)
            counts[level].update(tally)
            if not audit:
                for p,n in sorted(tally.items()):
                    if n>1:
                        slots[level][p,p]+=comb(n,2)
                    for q,m in tally.items():
                        if p<q and p[0]==q[0]:
                            slots[level][p,q]+=n*m
    donor_pairs={level:defaultdict(Counter) for level in LEVELS}
    for a,b in surface_edges(forms,audit):
        for x,n in forms[a].items():
            for y,m in forms[b].items():
                k=category(x,y)
                for level in LEVELS:
                    p,q=sorted((cell(x,level),cell(y,level)))
                    if (p,q) in slots[level]:
                        donor_pairs[level][p,q][k]+=n*m
    expected={}
    for level in LEVELS:
        assert sum(slots[level].values())==opportunities
        result=[Fraction(0) for _ in CATEGORIES]
        for (p,q),by_kind in donor_pairs[level].items():
            population=counts[level]
            pairs=comb(population[p],2) if p==q else population[p]*population[q]
            assert sum(by_kind.values())<=pairs
            for k,n in by_kind.items():
                result[k]+=Fraction(slots[level][p,q]*n,pairs)
        expected[level]=[str(x) for x in result]
    assert sum(observed)<=opportunities
    return dict(sentences=len(block),rows=dict(sources),first_excluded=initial,
                opportunities=opportunities,observed=observed,expected=expected)


def summarize(records,level):
    totals=[sum(b["observed"][k] for b in records) for k in range(4)]
    ex=[sum((Fraction(b["expected"][level][k]) for b in records),Fraction()) for k in range(4)]
    opp=sum(b["opportunities"] for b in records)
    def metric(obs,exp,n):
        d=[Fraction(1000)*(a-b)/n for a,b in zip(obs,exp)]
        return sum(d),sum(d[:2])-sum(d[2:])
    if opp==0:
        return dict(status="INSUFFICIENT_SUPPORT")
    full=metric(totals,ex,opp)
    omissions=[metric([a-c for a,c in zip(totals,b["observed"])],
                      [a-Fraction(c) for a,c in zip(ex,b["expected"][level])],opp-b["opportunities"])
               for b in records if b["opportunities"]<opp]
    cases=[full,*omissions]
    if len(records)<20 or sum(totals)<100 or sum(ex)<100 or opp<1000:
        status="INSUFFICIENT_SUPPORT"
    elif min(x[0] for x in cases)<=Fraction(1,2):
        status="POSITIVE_SURPLUS_FLOOR_MISSED"
    elif min(x[1] for x in cases)>Fraction(1,2):
        status="SHARED_HEADWORD_DOMINATES"
    elif max(x[1] for x in cases)<Fraction(-1,2):
        status="DISTINCT_HEADWORDS_DOMINATE"
    else:
        status="UNRESOLVED_COMPOSITION"
    return dict(status=status,blocks=len(records),opportunities=opp,observed=totals,
                expected=[str(x) for x in ex],excess_per_thousand=[float(1000*(a-b)/opp) for a,b in zip(totals,ex)],
                total_excess=float(full[0]),same_minus_different=float(full[1]),
                total_range=[float(min(x[0] for x in cases)),float(max(x[0] for x in cases))],
                difference_range=[float(min(x[1] for x in cases)),float(max(x[1] for x in cases))])
