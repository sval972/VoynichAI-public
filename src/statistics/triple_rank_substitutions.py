"""Same-rank substitution concordance and joint, within-page word reallocations."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import comb
import numpy as np

VIEWS=("ZL_EVA","IT_EVA","FG_FSG")
MASKED=("f111r","f111r.14")


def project(ledger,profile,split,owned=False):
    assert profile["source_role"]=="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE" and profile["protected_access"] is False
    indexed=[]
    for name in VIEWS[:2]:
        book={}
        for r in profile["views"][name]["frames"]:
            k=(r["page"],r["locus"])
            assert k not in book and split[r["group"]]["split"]=="train" and k[0] in split[r["group"]]["pages"]
            book[k]=r
        indexed.append(book)
    fg={}
    for r in ledger:
        k=tuple(r["key"])
        assert split[r["group"]]["split"]=="train" and k[0] in split[r["group"]]["pages"]
        if r["disposition"]=="ACCEPT":
            assert k not in fg
            fg[k]=r
    matched=set(indexed[0]) & set(indexed[1]) & set(fg)
    if not owned:
        assert len(matched)==647 and MASKED in matched
    pages=defaultdict(list)
    excluded=Counter()
    metadata=[]
    for k in sorted(matched):
        g=fg[k]["group"]
        assert all(book[k]["group"]==g for book in indexed)
        if k==MASKED:
            excluded["masked"]+=1
            metadata.append([*k,g,"MASKED"])
            continue
        ws=[b[k]["text"].split(" ") for b in indexed]+[fg[k]["words"]]
        assert all(all(isinstance(w,str) and w for w in row) for row in ws)
        ns=list(map(len,ws))
        if len(set(ns))!=1:
            excluded["unequal_counts"]+=1
            metadata.append([*k,g,"UNEQUAL_COUNTS",ns])
            continue
        pages[g,k[0]].append(list(zip(*ws,strict=True)))
        metadata.append([*k,g,"EQUAL_COUNTS",ns[0]])
    return pages,dict(excluded),metadata


def matrix(words,audit):
    size=len(words)
    m=np.zeros((size,size),dtype=np.uint8)
    for view in range(3):
        if audit:
            by_word=defaultdict(list)
            for i,triple in enumerate(words):
                by_word[triple[view]].append(i)
            by_width=defaultdict(list)
            for w in sorted(by_word):
                by_width[len(w)].append(w)
            for members in by_width.values():
                for a,b in combinations(members,2):
                    if sum(x!=y for x,y in zip(a,b))==1:
                        i,j=by_word[a],by_word[b]
                        m[np.ix_(i,j)]|=1<<view
                        m[np.ix_(j,i)]|=1<<view
        else:
            masked=defaultdict(lambda:defaultdict(list))
            for i,t in enumerate(words):
                w=t[view]
                for k,c in enumerate(w):
                    masked[k,w[:k],w[k+1:]][c].append(i)
            for bins in masked.values():
                for i,j in combinations(bins.values(),2):
                    m[np.ix_(i,j)]|=1<<view
                    m[np.ix_(j,i)]|=1<<view
    return m


def page(rows,identity,mode,audit,draws=999):
    words=[t for row in rows for t in row]
    rel=matrix(words,audit)
    by_cell=defaultdict(list)
    pairs=[]
    offset=0
    for row in rows:
        positions=range(offset,offset+len(row))
        pairs.extend(combinations(positions,2))
        for j,t in zip(positions,row):
            widths=tuple(map(len,t))
            key=(j==offset+len(row)-1,widths)
            if mode=="ENDS":
                key+=tuple((w[0],w[-1]) for w in t)
            by_cell[key].append(j)
        offset+=len(row)
    index=np.array(pairs,dtype=int).reshape(-1,2)
    left,right=index.T
    def counts(assignment):
        return np.bincount(rel[assignment[left],assignment[right]],minlength=8)
    original=np.arange(len(words))
    observed=counts(original)
    cells=[np.array(members,dtype=int) for _,members in sorted(by_cell.items())]
    cell_of={j:i for i,c in enumerate(cells) for j in c}
    exposure=Counter(tuple(sorted((cell_of[a],cell_of[b]))) for a,b in pairs)
    expected=[Fraction() for _ in range(8)]
    for (i,j),n in exposure.items():
        x,y=cells[i],cells[j]
        if audit:
            pairs2=combinations(x,2) if i==j else ((a,b) for a in x for b in y)
            hist=Counter(int(rel[a,b]) for a,b in pairs2)
            den=sum(hist.values())
        else:
            sample=rel[np.ix_(x,y)]
            if i==j:
                sample=sample[np.triu_indices(len(x),1)]
            hist=enumerate(np.bincount(sample.reshape(-1),minlength=8))
            den=comb(len(x),2) if i==j else len(x)*len(y)
            hist=dict(hist)
        for mask,qty in hist.items():
            expected[mask]+=Fraction(int(qty)*n,den)
    assert sum(expected)==len(pairs)==sum(observed)
    seed=int.from_bytes(sha256(("E2265/"+mode+"/"+identity).encode()).digest()[:8],"big")
    rng=np.random.default_rng(seed)
    variable=[c for c in cells if len({words[i] for i in c})>1]
    random=np.empty((draws,8),dtype=np.int64)
    assignment=original.copy()
    for d in range(draws):
        for c in variable:
            assignment[c]=rng.permutation(c)
        random[d]=counts(assignment)
    return dict(rows=len(rows),slots=len(words),pairs=len(pairs),mobile=sum(map(len,variable)),
                observed=observed.tolist(),expected=[str(x) for x in expected],draws=random)


def assess(groups):
    opp=sum(x["pairs"] for x in groups)
    obs=np.sum([x["observed"] for x in groups],axis=0)
    exp=[sum((Fraction(x["expected"][k]) for x in groups),Fraction()) for k in range(8)]
    sim=sum((np.array(x["draws"]) for x in groups))
    if opp==0:
        return dict(status="INSUFFICIENT_SUPPORT")
    supported=sum(x["pairs"]>0 for x in groups)>=20 and sum(x["rows"] for x in groups)>=200
    stable=obs[7]
    # First answer whether more than half of eligible pairs *in each native reading*
    # have the same relation in both other readings. Then contrast placement.
    subsets=[[m for m in range(8) if (m>>k)&1] for k in range(3)]
    supported=supported and all(sum(obs[m] for m in which)>=25 for which in subsets)
    def rates(o,e,n):
        fractions=[Fraction(int(o[7]),sum(int(o[k]) for k in which)) if sum(int(o[k]) for k in which) else Fraction(0) for which in subsets]
        return fractions,Fraction(1000)*(int(o[7])-e[7])/n
    shares,excess=rates(obs,exp,opp)
    cases=[(shares,excess)]
    for g in groups:
        if g["pairs"]<opp:
            cases.append(rates(obs-np.array(g["observed"]),[v-Fraction(w) for v,w in zip(exp,g["expected"])],opp-g["pairs"]))
    lows=[min(row[0][v] for row in cases) for v in range(3)]
    high=[max(row[0][v] for row in cases) for v in range(3)]
    floor=min(r[1] for r in cases)
    p=(1+int(np.sum(sim[:,7]>=stable)))/(len(sim)+1)
    if not supported:
        status="INSUFFICIENT_SUPPORT"
    elif all(x>Fraction(1,2) for x in lows):
        status="SHARED_MAJORITY_AND_PLACEMENT" if floor>1 and p<=.025 else "SHARED_MAJORITY_PLACEMENT_UNRESOLVED"
    elif all(x<Fraction(1,2) for x in high):
        status="NO_READING_HAS_SHARED_MAJORITY"
    else:
        status="READING_OR_OMISSION_DEPENDENT"
    return dict(status=status,groups=len(groups),rows=sum(x["rows"] for x in groups),pairs=opp,
                mobile=sum(x["mobile"] for x in groups),slots=sum(x["slots"] for x in groups),observed=obs.tolist(),
                expected=[str(x) for x in exp],shares=list(map(float,shares)),min_shares=list(map(float,lows)),max_shares=list(map(float,high)),
                excess_per_thousand=float(excess),excess_range=[float(floor),float(max(r[1] for r in cases))],
                simulated_shared_range=[int(sim[:,7].min()),int(sim[:,7].max())],one_sided_p=p)
