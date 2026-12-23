"""Synthetic checks only. No files, study readers or observed-overlap input."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import comb


def base(w):
    assert w
    return w[1:] if w.startswith("q") else w


def geometry(lines):
    # Supplied complete page on an invented alphabet. First words fixed.
    out = []
    for r, line in enumerate(lines):
        assert len(line) >= 3
        for i in range(1, len(line)):
            a,b = line[i-1:i+1]
            if not base(b):
                raise ValueError("premise failed")
            role = "S" if i==1 else "L" if i==len(line)-1 else "I"
            out.append(((r,i),(base(a),base(b)),role,a.endswith("y")))
    return out


def selected(lines):
    g=geometry(lines)
    size=Counter(pair for _,pair,_,_ in g)
    return [(pos,pair,role,y) for pos,pair,role,y in g if size[pair]==1]


def margins(lines, retained=True):
    grouped=defaultdict(list)
    for (r,i),(_,b),role,y in (selected if retained else geometry)(lines):
        grouped[b,role].append((y,lines[r][i].startswith('q')))
    return sorted((len(v),sum(a for a,b in v),sum(b for a,b in v))
                  for v in grouped.values())


def kernel(cells):
    # No realized within-cell match count. Shift out deterministic minima.
    g=[1]
    width=lo=0
    for n,y,m in cells:
        assert n>0 and 0<=min(y,m)<=max(y,m)<=n
        a=max(0,m+y-n)
        lo+=a
        w=min(m,y,n-m,n-y)
        width+=w
        if w:
            b=[comb(y,j)*comb(n-y,m-j) for j in range(a,a+w+1)]
            assert sum(b)==comb(n,m)
            row=[0]*(len(g)+w)
            for i,x in enumerate(g):
                for j,z in enumerate(b):
                    row[i+j]+=x*z
            g=row
    assert len(g)==width+1 and min(g)>0
    return lo,g


def feasibility(cells, den=100):
    _,g=kernel(cells)
    q=[a*2**j for j,a in enumerate(g)]
    alt=[a*4**j for j,a in enumerate(g)]
    x=z=0
    for a,b in zip(reversed(q),reversed(alt)):
        if den*(x+a)>sum(q):
            break
        x+=a
        z+=b
    return F(x,sum(q)),F(z,sum(alt))


def direct(cells):
    # Independent labeled allocations, retaining actual offsets throughout.
    choices=[]
    for n,y,m in cells:
        choices.append([sum(j<y for j in s) for s in combinations(range(n),m)])
    hist=Counter(sum(v) for v in product(*choices))
    lo,g=kernel(cells)
    assert min(hist)==lo and len(hist)==len(g)
    assert all(hist[j+lo]*g[0]==hist[lo]*w for j,w in enumerate(g))
    a,b=({s:v*r**s for s,v in hist.items()} for r in (2,4))
    for d in (100,10000):
        region=[s for s in hist if d*sum(v for j,v in a.items() if j>=s)<=sum(a.values())]
        assert feasibility(cells,d)==tuple(F(sum(row[j] for j in region),sum(row.values()))
                                           for row in (a,b))
        assert feasibility(cells,d)[0]<=F(1,d)


def checks():
    direct([])
    tiny=[(n,y,m) for n in range(1,6) for y in range(n+1) for m in range(n+1)]
    for c in tiny:
        for d in tiny:
            direct([c,d])
    direct([(4,4,3),(3,1,1)]*5+[(2,1,1)])
    direct([(3,1,1)]*9)
    assert feasibility([(3,1,1)]*7)==(F(1,128),F(2,3)**7)
    assert feasibility([(3,1,1)]*6)==(0,0)
    assert feasibility([(1,1,1)])==(0,0)
    # With 18 fair tilted factors and cutoff 17, the independent tail
    # qualifies at .0001 but even the best s>=1 fails the moment test.
    assert F(19,2**18)<F(1,10000)<F(9**18,17**17)
    for hits,parts in [(46,[4,3,1,1,1,1]),(220,[5,2]+[1]*15)]:
        n=sum(parts)
        assert comb(n-1,2)<hits==comb(n,2)-sum(comb(j,2) for j in parts)
    print("independent pairs of cells",len(tiny)**2)
    # Position and eligibility under every legal reallocation by right base+role.
    examples=[
        [('qa','qb','c'),('a','b','d')],       # both endpoints
        [('a','b','a','qb')],                  # same line across S,L
        [('a','a','a')],                       # overlap and identical members
        [('q','a','b'),('qq','qa','qb')],      # empty left, repeated opening
        [('a','qqa','qa','b'),('ay','a','c','b')],
        [('ay','qa','d','qz'),('b','a','d','z')],
    ]
    assert all(len(selected(page))==k for page,k in zip(examples,[2,1,0,2,6,2]))
    assert selected(examples[1])[0][0]==(0,2)
    assert geometry(examples[3])[0][1][0]=='' and geometry(examples[3])[2][1][0]=='q'
    # A single suppressed line changes uniqueness even on intact lines.
    assert len(selected(examples[0][:1]))==2
    assert [i for (r,i),*rest in selected(examples[0]) if r==0]==[2]
    try:
        selected([('x','q','b')])
    except ValueError:
        pass
    else:
        raise AssertionError
    for page in examples:
        g=geometry(page)
        for view in (g,selected(page)):
            for bits in product((False,True),repeat=len(view)):
                candidate=[list(r) for r in page]
                balance=Counter()
                for ((r,i),(_,b),role,_),bit in zip(view,bits):
                    balance[b,role]+=bit-page[r][i].startswith('q')
                    candidate[r][i]='q'*bit+b
                if any(balance.values()):
                    continue
                assert geometry(candidate)==g and selected(candidate)==selected(page)
                assert margins(candidate,view!=g)==margins(page,view!=g)


def unknowable():
    # Two layouts. The multiset of first words remains fixed, along with
    # EVERY noninitial word, cue, role and absolute position on the page.
    def page(repeated):
        out=[]
        for i in range(100):
            for j in range(3):
                p=i if repeated or j!=2 else (i+1)%100
                out.append((str(p)+('y' if not j else 'x'),
                            'q'*(j==0)+'a'+str(i),'z'+str(3*i+j)))
        return out
    a,b=page(True),page(False)
    assert Counter(r[0] for r in a)==Counter(r[0] for r in b)
    assert all(x[1:]==y[1:] and x[0][-1]==y[0][-1] for x,y in zip(a,b))
    assert margins(a,False)==margins(b,False)
    assert len({r[1:] for r in a})==len(a)
    assert feasibility(margins(a))==(0,0)
    assert feasibility(margins(b))[1]>F(4,5)
    print("same summaries: widths",*[len(kernel(margins(p))[1])-1 for p in (a,b)],
          "second power",float(feasibility(margins(b))[1]))


def thin():
    # A single six-slot S cell. Each line ends in its own private filler.
    left=('dy','dy','x','x','ey','z')
    y=tuple(int(w.endswith('y')) for w in left)
    page=[(a,'a','z'+str(i)) for i,a in enumerate(left)]
    unique=tuple(i for (i,j),*rest in selected(page) if j==1)
    assert unique==(4,5)
    allsix=tuple(range(6))
    arm={'whole':[allsix], 'one':[(a,b,4,5) for a in (0,1) for b in (2,3)],
         'random4':list(combinations(allsix,4)), 'unique':[unique],
         'random2':list(combinations(allsix,2))}
    for odds in (2,4):
        # Exact closure for every subset and its own conditioned count.
        for take in arm.values():
            for keep in take:
                masses=Counter()
                for ones in combinations(allsix,3):
                    z=tuple(int(i in ones) for i in keep)
                    masses[z]+=odds**sum(y[i] for i in ones)
                ratios=defaultdict(set)
                for z,g in masses.items():
                    ratios[sum(z)].add(F(g,odds**sum(y[i]*a for i,a in zip(keep,z))))
                assert all(len(r)==1 for r in ratios.values())
    # Independent fresh slot choices conditioned on three marks, and a
    # copying rule on the two repeated keys with fresh singleton choices.
    fresh={s:16**len(set(s)&{0,1}) for s in combinations(allsix,3)}
    copied={((0,1) if i else (2,3))+((4,) if j else (5,)):4**(i+j)
            for i,j in product(range(2),repeat=2)}
    for title,law in (('fresh',fresh),('copy',copied)):
        for key,subsets in arm.items():
            contrast=possible=F(0)
            for keep in subsets:
                pos=sum(y[i] for i in keep)
                neg=len(keep)-pos
                for draw,v in law.items():
                    p=F(v,len(subsets)*sum(law.values()))
                    marks=len(set(draw)&set(keep))
                    possible+=p*min(marks,len(keep)-marks,pos,neg)
                    if pos and neg:
                        hits=sum(i in draw and y[i] for i in keep)
                        contrast+=p*(F(hits,pos)-F(marks-hits,neg))
            # Report expected contrast conditional on both cue classes present.
            eligible=F(sum(0<sum(y[i] for i in t)<len(t) for t in subsets),len(subsets))
            print(title,key,eligible,contrast/eligible,possible)
    # Match one slot in each cue class and even the retained mark count.
    # Both overlaps possible, unless also matching the class-specific marks.
    fixed={0,1,5}
    swaps=[(i,j) for i,j in product(range(6),repeat=2)
           if y[i] and not y[j] and len({i,j}&fixed)==1]
    assert {int(i in fixed) for i,j in swaps}=={0,1}
    assert {int(i in fixed) for i,j in swaps if (j in fixed)==(5 in fixed)}=={0}
    # Full one-mark overlap dominated. Requiring one retained forces a hit.
    positions=(4,2)
    assert F(sum(y[i] for i in positions),2)<F(2,3)
    assert [y[i] for i in positions if i in unique]==[1]
    # Two six-slot cells, original counts C=1 or 2 jointly, equiprobable.
    # One retained mark per cell, optionally one extra noncue outside.
    # Independent given C, with full and retained marginal domination.
    r=[F(1,3),F(2,3)]
    for c,p in enumerate(r,1):
        _,g=kernel([(6,3,c)])
        assert p<=1-F(g[0],sum(v*2**i for i,v in enumerate(g)))
    assert sum(z*z for z in r)/2==F(5,18)>(sum(r)/2)**2


if __name__=='__main__':
    assert __debug__
    checks()
    unknowable()
    thin()
