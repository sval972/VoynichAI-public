"""Artificial layouts only. No I/O adapters, source records or observation reader."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product, combinations, permutations
from math import prod

DELTA=F(169,1250)
MODES=("eligible","word","rank","coarse")


def role(i,n):
    return "only" if n==1 else "first" if i==0 else "last" if i==n-1 else "inner"


def mock(lines,mode="eligible",family=None):
    """One synthetic side. Entries are (paragraph, two flags, template list with empty slots)."""
    assert mode in MODES
    rows=[]
    by=defaultdict(set)
    for line,(p,flags,slots) in enumerate(lines):
        assert len(flags)==2 and all(v in (0,1) for v in flags)
        active=[i for i,k in enumerate(slots) if k is not None]
        for j,i in enumerate(active):
            t=slots[i]
            k={"eligible":role(j,len(active)), "word":role(i,len(slots)),
               "rank":i, "coarse":None}[mode]
            f=t if family is None else family[t]
            rows.append((p,line,f,(t,flags,k)))
            by[p].add(f)
    admitted={p for p in by if len(by[p])>=2}
    return [r for r in rows if r[0] in admitted] if len(admitted)>=2 else []


def census(rows):
    """Local counts only. A row holds just four anonymous equivalence classes."""
    paragraphs=defaultdict(Counter)
    lines=defaultdict(Counter)
    linefamilies=defaultdict(set)
    owner={}
    family={}
    for p,l,f,c in rows:
        assert None not in (p,l,f,c)
        assert owner.setdefault(l,p)==p and family.setdefault(c,f)==f
        paragraphs[c][p]+=1
        lines[c][l]+=1
        linefamilies[l].add(f)
    within=across=0
    agree_local=agree_far=F(0)
    for c,d in combinations(family,2):
        if family[c]==family[d]:
            continue
        pairs=paragraphs[c].total()*paragraphs[d].total()
        same=sum(n*paragraphs[d][p] for p,n in paragraphs[c].items())
        shared=sum(n*lines[d][l] for l,n in lines[c].items())
        within+=same-shared
        across+=pairs-same
        agree_local+=(same-shared)*F(same,pairs)
        agree_far+=(pairs-same)*F(same,pairs)
    if not within or not across:
        return None
    mixed=any(len(x)>1 for x in paragraphs.values())
    movable=mixed or any(len(loc)>1 and any(len(linefamilies[l])>1 for l in loc)
                         for loc in lines.values())
    gain=DELTA*(1-agree_local/within+agree_far/across)
    assert (gain>0)==mixed
    return within,across,movable,mixed,gain


def aggregate(sheets):
    """No observed labels. Each list in sheets contains the sides in one anonymous sheet."""
    scores=[]
    totals=Counter()
    for sides in sheets:
        keep=[]
        for rows in sides:
            result=census(rows)
            if result is None:
                totals["incomplete"]+=1
            else:
                w,b,move,mix,gain=result
                totals.update(sides=1,within=w,across=b,movable_sides=int(move),mixed_sides=int(mix))
                keep.append(result)
        if keep:
            totals.update(sheets=1,movable_sheets=int(any(r[2] for r in keep)),
                          mixed_sheets=int(any(r[3] for r in keep)))
            scores.append(sum(r[-1] for r in keep)/len(keep))
    # Internal on inventions. No individual sides, cells, keys or pair lists emitted.
    return dict(totals), sum(scores)/len(scores) if scores else None


def oracle(rows):
    """Independent edge graph, signs, all bit assignments and permutations for tiny sides."""
    assert len(rows)<=7
    local=[]
    away=[]
    n=len(rows)
    for i,j in combinations(range(n),2):
        p,l,f,_=rows[i]
        q,h,g,_=rows[j]
        if f!=g and l!=h:
            (local if p==q else away).append((i,j))
    counted=census(rows)
    if not local or not away:
        assert counted is None
        return
    weights=[[F(0)]*n for _ in rows]
    for edges,sign in ((local,1),(away,-1)):
        for i,j in edges:
            weights[i][j]=weights[j][i]=F(sign,len(edges))
    groups=defaultdict(list)
    for i,r in enumerate(rows):
        groups[r[-1]].append(i)
    changed=any(weights[i][k]!=weights[j][k] for g in groups.values()
                for i,j in combinations(g,2) for k in range(n) if k not in (i,j))
    assert counted[:3]==(len(local),len(away),changed)
    arrangements=[]
    for perm in product(*(permutations(g) for g in groups.values())):
        mapping=list(range(n))
        for g,image in zip(groups.values(),perm):
            for i,j in zip(g,image):
                mapping[i]=j
        arrangements.append(mapping)
    def mean(bits,edges):
        return F(sum(bits[i]==bits[j] for i,j in edges),len(edges))
    scores={b:mean(b,local)-mean(b,away) for b in product((0,1),repeat=n)}
    paragraphs={p for p,*_ in rows}
    averaged={}
    varied=False
    for b,val in scores.items():
        values=[scores[tuple(b[k] for k in mapping)] for mapping in arrangements]
        varied|=min(values)!=max(values)
        averaged[b]=sum(values)/len(values)
    assert varied==changed
    # Full mixture of independent paragraph rates. Shared sites are sampled only once.
    excess=F(0)
    mass=F(0)
    for rates in product((4,17),repeat=len(paragraphs)):
        lookup=dict(zip(sorted(paragraphs),rates))
        for b,val in scores.items():
            weight=F(prod(lookup[r[0]] if v else 25-lookup[r[0]] for r,v in zip(rows,b)),
                     25**n*2**len(paragraphs))
            excess+=weight*(val-averaged[b])
            mass+=weight
    assert mass==1 and excess==counted[-1]
    return {b:val-averaged[b] for b,val in scores.items()}


def body(*blocks):
    return [(p,(0,0),line) for p,lines in enumerate(blocks) for line in lines]


def tests():
    # X and Y in different lines of each paragraph. Same masked classes across paragraphs.
    xy=body([("X",),("Y",)],[("X",),("Y",)])
    full=mock(xy)
    gains=oracle(full)
    assert census(full)==(2,2,True,True,DELTA)
    assert gains[0,0,1,1]==1 and gains[0,1,1,0]==-1 and gains[1,1,1,1]==0
    # The same four sites in a fixed two-line phrase cycle. Pure slot repetition
    # yields zero excess if it assigns a constant value to each swap class.
    assert gains[0,1,0,1]==0
    assert all(gains[tuple(((i+phase)//2)%2 for i in range(4))]==1 for phase in (0,2))
    drift=(F(1,5),F(2,5),F(3,5),F(4,5))
    assert sum(g*prod(q if v else 1-q for q,v in zip(drift,b)) for b,g in gains.items())==F(4,25)
    pure=mock(body([("X","Y"),("X","Z")],[("A",),("B",)]))
    assert census(pure)[2:]==(True,False,0)
    oracle(pure)
    # Pure, repeated template without different-family co-occupants.
    flat=mock(body([("X",),("X",),("Y",)],[("A",),("B",)]))
    assert census(flat)[2:]==(False,False,0)
    oracle(flat)
    singleton=mock(body([("I",),("J",)],[("A",),("B",)]))
    assert census(singleton)[2:]==(False,False,0)
    oracle(singleton)
    # Same family even with different exact templates, and two eligible sites in one row.
    for n in MODES:
        merged=mock(body([("X","x"),("Y",)],[("x",),("Y",)]),n,{"X":1,"x":1,"Y":2})
        oracle(merged)
    empty=mock(body([("X","Y")],[("A","B")]))
    oracle(empty)
    counts,v=aggregate([[full,flat,empty],[pure]])
    assert v==DELTA/4 and counts["sides"]==3 and counts["incomplete"]==1
    assert aggregate([[empty]])[1] is None
    # Swap classes must retain both flags, including (1,1) for a single-row paragraph.
    for flags in ((1,0),(0,1),(1,1)):
        lines=body([("X",),("Y",)],[("X","Z")])
        lines[-1]=(1,flags,("X","Z"))
        assert not census(mock(lines,"coarse"))[2]
    # A triple can survive the old donor filter but lose its only possible swap.
    example=body([("T",None,None),("A",None,None)],[(None,"C","A")])
    assert census(mock(example,"coarse"))[3]
    for mode in ("eligible","word","rank"):
        assert census(mock(example,mode))[2:]==(False,False,0)
    for t in (1,2,7,21):
        first,second=[],[]
        for i in range(t):
            first.extend([("T"+str(i),None,None),("A"+str(i),None,None)])
            second.append((None,"C"+str(i),"A"+str(i)))
        bag=body(first,second)
        for mode in ("eligible","word","rank"):
            assert census(mock(bag,mode))[2:]==(False,False,0)
        assert census(mock(bag,"coarse"))[3]
    # Eligible-only versus all-word edge classes can give opposite opportunity decisions.
    a=body([("X",None,None),("Y",None,None)],[(None,"X",None),(None,"Y",None)])
    b=body([("X",None,None),("Y",None,None)],[("X","Y",None)])
    assert census(mock(a))[3] and not census(mock(a,"word"))[3]
    assert not census(mock(b))[3] and census(mock(b,"word"))[3]
    # Enumerate two paragraphs of three occurrences each. Try each of the line partitions.
    patterns=[(0,0,1),(0,1,1),(0,1,2)]
    k=0
    for u,v in product(patterns,repeat=2):
        for x,y in product(("XXY","XYX","YXX","XYZ"),repeat=2):
            blocks=[[[t for i,t in zip(pattern,s) if i==j] for j in sorted(set(pattern))]
                    for pattern,s in ((u,x),(v,y))]
            oracle(mock(body(*blocks)))
            k+=1
    print(k,"tiny six-site layouts plus special cases passed")


def bounds():
    # Triple skeletons use one target family and two occurrences from a second family.
    # Check every two-triple placement into four paragraphs with three available families.
    choices=[((p,x),(p,y),(q,y)) for p,q in permutations(range(4),2)
             for x,y in permutations(range(3),2)]
    assert min(sum(p!=r and f!=g for p,f in a for r,g in b) for a,b in product(choices,repeat=2))==2
    for name,N,pairs,single,side in (("ZL",128,246,11,40),("IT",472,2773,10,64)):
        print(name,"within at least",N,"across at least",N+2*pairs+single,
              "sides at least",side)


if __name__=="__main__":
    tests()
    bounds()
