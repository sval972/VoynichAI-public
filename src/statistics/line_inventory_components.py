"""Exact expected local neighbors under permutations within page, role and width."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb,fsum
import numpy as np
from src.statistics.local_conflict_chance import cell
from src.statistics.word_allocation import interval

KINDS=("SUB","INDEL")
BUDGETS=("WIDTH","ENDS")


def edges(stock,audit):
    forms=sorted(stock)
    if audit:
        widths=defaultdict(list)
        for w in forms:widths[len(w)].append(w)
        for size,words in widths.items():
            for a,b in combinations(words,2):
                if sum(x!=y for x,y in zip(a,b))==1:yield a,b,0
            for b in words:
                for a in widths.get(size-1,()):
                    if any(b[:k]+b[k+1:]==a for k in range(size)):yield a,b,1
    else:
        signatures=defaultdict(list)
        for b in forms:
            for i in range(len(b)):
                key=(i,b[:i],b[i+1:])
                for a in signatures[key]:yield a,b,0
                signatures[key].append(b)
            for a in {b[:i]+b[i+1:] for i in range(len(b))}&stock:yield a,b,1


def geometry(lines,audit=False):
    inventory={w for ws in lines for w in ws}
    links=list(edges(inventory,audit))
    counts=[Counter(ws) for ws in lines]
    if audit:
        observed=[sum(c[a]*c[b] for a,b,k in links if k==j for c in counts) for j in range(2)]
    else:
        occurrence=defaultdict(dict)
        for i,cs in enumerate(counts):
            for w,n in cs.items():occurrence[w][i]=n
        observed=[0,0]
        for a,b,k in links:observed[k]+=sum(n*occurrence[b].get(i,0) for i,n in occurrence[a].items())
    out={}
    for budget in BUDGETS:
        by_word=defaultdict(Counter);capacity=Counter();contacts=Counter()
        for ws in lines:
            slots=[cell(i,ws,budget) for i in range(len(ws))]
            for w,c in zip(ws,slots):by_word[w][c]+=1;capacity[c]+=1
            if audit:
                contacts.update(tuple(sorted((c,d))) for c,d in combinations(slots,2))
            else:
                freq=Counter(slots)
                for c,n in freq.items():
                    if n>=2:contacts[c,c]+=comb(n,2)
                for c,d in combinations(sorted(freq),2):contacts[c,d]+=freq[c]*freq[d]
        def total(cd):
            c,d=cd
            return comb(capacity[c],2) if c==d else capacity[c]*capacity[d]
        counts_by_pair=defaultdict(lambda:[0,0])
        for a,b,k in links:
            for c,n in by_word[a].items():
                for d,m in by_word[b].items():
                    cd=(c,d) if c<=d else (d,c)
                    if cd in contacts:counts_by_pair[cd][k]+=n*m
        if audit:
            # Conditional on the pair of slots, how many unordered choices qualify?
            expected=[sum((Fraction(counts_by_pair[cd][j],total(cd))*n for cd,n in contacts.items()),Fraction()) for j in range(2)]
        else:
            # Each possible pair of labeled words receives its chance of sharing a line.
            expected=[Fraction(),Fraction()]
            for cd,ns in counts_by_pair.items():
                chance=Fraction(contacts[cd],total(cd))
                for j,n in enumerate(ns):expected[j]+=n*chance
        out[budget]=expected
    return observed,out,sum(comb(len(ws),2) for ws in lines)


def group(lines,pages,audit):
    pp=defaultdict(list)
    for p,ws in zip(pages,lines,strict=True):pp[p].append(ws)
    obs=[0,0];den=0;ex={m:[Fraction(),Fraction()] for m in BUDGETS}
    for p,seq in pp.items():
        count,terms,n=geometry(seq,audit);den+=n
        for j in range(2):
            obs[j]+=count[j]
            for m in BUDGETS:ex[m][j]+=terms[m][j]
    return dict(observed=obs,den=den,expected={m:[str(f) for f in x] for m,x in ex.items()})


def components(observed,draws,budget,j):
    n=observed["den"]
    assert n>0 and len(draws)==19 and all(d["den"]==n for d in draws)
    ro=Fraction(observed["expected"][budget][j])
    rg=sum(Fraction(d["expected"][budget][j]) for d in draws)/19
    raw=(Fraction(observed["observed"][j])-Fraction(sum(d["observed"][j] for d in draws),19))/n
    inv=(ro-rg)/n;place=raw-inv
    return [float(t) for t in (raw,inv,place,inv-place)]


def assess(book):
    out={}
    for m in BUDGETS:
        for j,kind in enumerate(KINDS):
            by_model={k:np.array([components(g["actual"],g[k],m,j) for _,g in sorted(book.items())]) for k in ("PAGE","EDIT")}
            out[m+"/"+kind]={}
            for key,a in dict(**by_model,floor=np.minimum(*by_model.values()),ceiling=np.maximum(*by_model.values())).items():
                row={}
                for i,col in enumerate(("raw","inventory","placement","inventory_minus_placement")):
                    x=interval(a[:,i].tolist(),2260111)
                    x["positive"]=x["min_delete"]>.002 and x["low"]>0
                    x["negative"]=x["max_delete"]<-.002 and x["high"]<0
                    row[col]=x
                out[m+"/"+kind][key]=row
    return out


def verdict(views,budget="WIDTH",kind="SUB"):
    rows=[v["assessment"][budget+"/"+kind] for v in views.values()]
    def pos(k):return all(r["floor"][k]["positive"] for r in rows)
    def neg(k):return all(r["ceiling"][k]["negative"] for r in rows)
    if not pos("raw"):return "RAW_FLOOR_OPEN"
    if pos("inventory") and pos("inventory_minus_placement"):return "INVENTORY_DOMINATES"
    if pos("placement") and neg("inventory_minus_placement"):return "PLACEMENT_DOMINATES"
    if pos("inventory") and pos("placement"):return "BOTH_CONTRIBUTE"
    return "UNRESOLVED_DECOMPOSITION"
