"""Exact hypergeometric chances and matched-inventory shuffles for local spelling paths."""
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import comb,prod
from random import Random

from src.statistics import word_allocation as allocation

DRAWS=999


def structures(words,audit):
    words=sorted(set(words));stock=set(words)
    adj={w:set() for w in words}
    if audit:
        for a,b in combinations(words,2):
            if allocation.edge(a,b,True):adj[a].add(b);adj[b].add(a)
    else:
        for w in words:
            for x in allocation.shorter_forms(w)&stock:
                adj[w].add(x);adj[x].add(w)
    triples={tuple(sorted((a,w,b))) for w in words for a,b in combinations(sorted(adj[w]),2)}
    chains=set()
    for x in words:
        for y in adj[x]:
            if x>=y:continue
            for a in adj[x]-{y}:
                for b in adj[y]-{x}:
                    if a!=b:chains.add(tuple(sorted((a,x,y,b))))
    return sorted(triples),sorted(chains)


def absence_calculator(pools,sizes,audit):
    @lru_cache(maxsize=32768)
    def absence(subset):
        p=Fraction(1)
        for cell,m in sizes.items():
            n,counts=pools[cell]
            z=sum(counts.get(x,0) for x in subset)
            if not z:continue
            if n-z<m:return Fraction()
            if audit:p*=Fraction(comb(n-m,z),comb(n,z))
            else:p*=Fraction(comb(n-z,m),comb(n,m))
        return p
    return absence


def present_probability(event,absence):
    total=sum((-1)**k*absence(subset) for k in range(len(event)+1) for subset in combinations(event,k))
    assert 0<=total<=1
    return total


def cell(i,words,mode):
    w=words[i]
    k=(allocation.role(i,len(words)),len(w))
    return k+(w[0],w[-1]) if mode=="ENDS" else k


def page(records,mode,seed,audit,checkpoint=lambda:None):
    pools=defaultdict(list);slots=defaultdict(list);sizes=[];observed_sets=[]
    for r,words in enumerate(records):
        book=Counter()
        for i,w in enumerate(words):
            c=cell(i,words,mode);book[c]+=1;pools[c].append(w);slots[c].append(r)
        sizes.append(book);observed_sets.append(set(words))
    books={c:(len(ws),Counter(ws)) for c,ws in pools.items()}
    candidate=structures((w for words in records for w in words),audit)
    possible=[[],[]];expected=[Fraction(),Fraction()];maximum=Fraction();observed=[0,0]
    count_all=[0,0]
    for r,available in enumerate(sizes):
        universe=set().union(*(books[c][1].keys() for c in available))
        absence=absence_calculator(books,available,audit)
        for j,events in enumerate(candidate):
            for e in events:
                if not universe.issuperset(e):continue
                count_all[j]+=1
                if sum(count_all)>50000:raise RuntimeError("page event cap")
                p=present_probability(e,absence)
                if p:
                    possible[j].append((r,e));expected[j]+=p
                    observed[j]+=int(observed_sets[r].issuperset(e))
                    if j==1:maximum=max(maximum,p)
                else:assert not observed_sets[r].issuperset(e)
        checkpoint()
    lower=max(Fraction(),1-expected[1]);upper=1-maximum
    frozen=[set() for _ in records];mobile=[]
    for c in sorted(pools):
        ws=pools[c];rs=slots[c]
        if len(set(ws))==1 or len(set(rs))==1:
            for w,r in zip(ws,rs):frozen[r].add(w)
        else:mobile.append((ws,rs))
    rng=Random(seed);samples=[]
    if not any(possible):samples=[[0,0]]*DRAWS
    else:
        for i in range(DRAWS):
            sets=[s.copy() for s in frozen]
            for ws,rs in mobile:
                perm=ws.copy();rng.shuffle(perm)
                for w,r in zip(perm,rs):sets[r].add(w)
            samples.append([sum(sets[r].issuperset(e) for r,e in events) for events in possible])
            if i%100==0:checkpoint()
    return dict(records=len(records),types=len(set().union(*observed_sets)),page_patterns=list(map(len,candidate)),
                possible=list(map(len,possible)),observed=observed,expectation=[str(x) for x in expected],
                zero_bounds=[str(lower),str(upper)],samples=samples)


def assess(book,groups):
    test={}
    for drop in [None,*sorted(set(groups.values()))]:
        active=[r for p,r in book.items() if groups[p]!=drop]
        obs=[sum(r["observed"][j] for r in active) for j in range(2)]
        exp=[sum(Fraction(r["expectation"][j]) for r in active) for j in range(2)]
        lo,hi=[prod(Fraction(r["zero_bounds"][j]) for r in active) for j in range(2)]
        sums=[[sum(r["samples"][d][j] for r in active) for j in range(2)] for d in range(DRAWS)]
        absent=sum(s[1]==0 for s in sums)
        # Round analytical bounds outwards to one billionth. Each page fraction is retained exactly.
        scale=10**9
        test[drop or "FULL"]=dict(observed=obs,expected=[float(x) for x in exp],null_zero_n=absent,
            zero_probability_bound=[(lo*scale).__floor__()/scale,(hi*scale).__ceil__()/scale],
            no_more_chains_rank=1+sum(s[1]<=obs[1] for s in sums),at_least_wedges_rank=1+sum(s[0]>=obs[0] for s in sums),
            possible_pages=sum(r["possible"][1]>0 for r in active))
    cases=list(test.values())
    if any(c["observed"][1]!=0 for c in cases):tag="OBSERVED_CONFLICT"
    elif all(c["zero_probability_bound"][0]>=.5 for c in cases):tag="COMMON_BY_EXACT_BOUND"
    elif all(c["null_zero_n"]>=540 for c in cases):tag="COMMON_IN_SHUFFLES"
    elif test["FULL"]["no_more_chains_rank"]<=25 and all(c["no_more_chains_rank"]<=50 for c in cases) and test["FULL"]["possible_pages"]>=5:tag="UNUSUAL_ABSENCE"
    else:tag="OPEN"
    wedge=test["FULL"]["at_least_wedges_rank"]<=25 and all(c["at_least_wedges_rank"]<=50 and c["observed"][0]>c["expected"][0] for c in cases)
    return dict(status=tag,compatible_triple_excess=wedge,cases=test)


def evaluate(views,audit,checkpoint):
    result={}
    for v,grouped in views.items():
        bypage=defaultdict(list);groups={}
        for record in grouped:
            p=record["page"];assert groups.setdefault(p,record["group"])==record["group"]
            bypage[p].append(record["words"])
        result[v]={}
        for mode in ("ENDS","WIDTH"):
            book={}
            for p,records in sorted(bypage.items()):
                seed=int.from_bytes(sha256(("E2257/"+v+"/"+mode+"/"+p).encode()).digest(),"big")
                book[p]=page(records,mode,seed,audit)
                checkpoint(v,mode,p)
            result[v][mode]=dict(pages=book,**assess(book,groups))
    return result
