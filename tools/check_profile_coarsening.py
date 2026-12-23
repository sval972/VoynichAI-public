"""Independent histogram convolution and invented small-table tests."""
from itertools import product, combinations
from collections import Counter,defaultdict
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import profile_coarsening as m


def artificial(sizes,labels):
    # Artificial members only. Exhaust all three-label placements and collect
    # distinct objectives separately for every possible split margin.
    slots=[(i,s) for i,row in enumerate(sizes) for s,n in enumerate(row) for _ in range(n)]
    points=defaultdict(set)
    for vals in product(labels,repeat=len(slots)):
        margins=tuple(tuple(sum(l==a and s==j for l,(_,j) in zip(vals,slots)) for a in labels)
                      for s in range(2))
        summary=[]
        for f in (0,1,2,slice(None)):
            u=Counter()
            for i,j in combinations(range(len(vals)),2):
                if slots[i][0]==slots[j][0] and vals[i][f]!=vals[j][f]:
                    u[slots[i][0]]+=1
            summary.extend((len(u),sum(u.values())))
        points[margins].add(tuple(summary))
    for c,expected in points.items():
        caps=Counter(sizes)
        assert m.possibilities(labels,c,caps)==expected
        assert m.possibilities(labels,c,Counter(reversed(sizes)))==expected
        assert expected<=m.possibilities(labels,*m.loose(c,caps))
    return len(points)


def indivisible(groups,capacity):
    # Two equal invented slots, whole groups only.
    outcomes=set()
    for tags in product((0,1),repeat=len(groups)):
        if any(sum(n for (_,n),j in zip(groups,tags) if j==s)!=capacity for s in (0,1)):
            continue
        outcomes.add(sum(len({x for (x,_),j in zip(groups,tags) if j==s})>1 for s in (0,1)))
    return outcomes


def check_tiny():
    labels=('1AH','1AP','2BH')
    cases=sum(artificial(s,labels) for s in (
        [],[(0,1)],[(0,1),(1,0)],[(1,1),(1,1)],[(2,0),(0,2),(1,1)],
        [(0,0),(0,1),(1,0),(1,1)],[(2,0),(2,0),(2,0)]))
    assert indivisible([('A',2),('B',2)],2)=={0}
    assert indivisible([('A',1),('A',1),('B',1),('B',1)],2)=={0,2}
    assert indivisible([('A',3),('B',1)],2)==set()
    try:
        m.possibilities(labels,((1,0,0),),Counter({(2,):1}))
    except ValueError:
        pass
    else:
        raise AssertionError('margins')
    print(cases,'tiny margins and inherited-group checks passed')


def polynomial(levels,totals,hist):
    # Independent forward multiplication. Exponents record used totals
    # by split and category and two objectives. No individual terms retained.
    dim=len(levels)
    target=tuple(y for row in totals for y in row)
    poly={((0,)*len(target),0,0)}
    for cap in hist.elements():
        choices=[]
        for n,row in zip(cap,totals):
            choices.append([a for a in product(*(range(min(n,z)+1) for z in row)) if sum(a)==n])
        terms=set()
        for rows in product(*choices):
            v=list(map(sum,zip(*rows)))
            k=sum(v[i]*v[j] for i,j in combinations(range(dim),2))
            terms.add((tuple(y for row in rows for y in row),int(k!=0),k))
        nxt=set()
        for prior,a,b in poly:
            for inc,x,y in terms:
                v=tuple(r+s for r,s in zip(prior,inc))
                if all(r<=s for r,s in zip(v,target)):
                    nxt.add((v,a+x,b+y))
        poly=nxt
    return {(a,b) for v,a,b in poly if v==target}


def independent(labels,c,hist,points):
    for i,j in enumerate((0,1,2,slice(None))):
        levels=sorted({p[j] for p in labels})
        totals=tuple(tuple(sum(n for p,n in zip(labels,row) if p[j]==l) for l in levels) for row in c)
        # Aggregate categories freely refine into profiles within each split:
        # there is no finer constraint on a profile in these hypothetical margins.
        assert polynomial(levels,totals,hist)=={p[2*i:2*i+2] for p in points}


def verify():
    pair=[]
    for labels,counts,caps in m.margins():
        plain=m.loose(counts,caps)
        a=m.possibilities(labels,*plain)
        b=m.possibilities(labels,counts,caps)
        independent(labels,*plain,a)
        independent(labels,counts,caps,b)
        assert b<=a
        pair.append((a,b))
    for blocks in zip(*pair):
        low,high,lower,upper=m.combine(blocks)
        assert lower and low==(0,0,0,0,2,4,2,4) and not upper
        corners=[]
        for i in (0,1):
            chosen=[max(s,key=lambda v:(sum(v[i::2]),sum(v[1-i::2]))) for s in blocks]
            point=tuple(map(sum,zip(*chosen)))
            assert point[i::2]==high[i::2]
            corners.append(point)
        print('joint minima',low,'mixed-first / discordant-first',corners)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('checks required')
    check_tiny()
    if sys.argv[1:]==['published']:
        verify()
