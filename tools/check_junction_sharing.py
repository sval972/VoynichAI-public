"""Independent arithmetic and exact invented choices only, no external inputs."""
from collections import Counter, defaultdict
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from itertools import combinations, product
from math import prod


def independently():
    # High precision cross-check. The separate rational script supplies the proof.
    getcontext().prec=64
    l=D(2).ln()
    r=D(3).ln()-l
    err=D('0.000002')
    for d,b,m,a,c,cap in [
        ('42.840705','33.943611',210,'1.586','.005312','0.039280957862'),
        ('132.778870','102.495824',799,'1.627','.004171','0.000281206100'),
        ('132.778870','102.495824',460,'1.32','.015411','0.000073350154')]:
        d,b,a,c,cap=map(D,(d,b,a,c,cap))
        s=a*l-r
        roots=[(2*a-3*s+sign*((3*s-2*a)**2-8*s*(1-a+s)).sqrt())/(4*s)
               for sign in (-1,1)]
        z=max((1+2*x).ln()-(1+a)*(1+x).ln()+s*x for x in roots if 0<x<1)
        assert 0<z<c<z+D('0.000001')
        exp2=((d-b+2*err)*l*a+m*c-(d-err)*r)/2
        assert cap-D('1e-12') < exp2.exp() <= cap
        assert ((2*exp2/3).exp()<D('.01'))==(m!=210)
    assert (D('4.845')*l).exp()>D('28.73')
    assert (D('8.678')*l).exp()>409
    for n,share,want in [(420,2262,95),(1598,1508,241)]:
        assert [v for v in range(n+1) if abs(10000*v-share*n)<=n]==[want]


def compare(space,k,marginal,colors=None):
    # Ternary or 13-ary equiprobable sources. Marginal is doubled reference.
    dist=Counter(tuple(x) for x in space)
    mass=sum(dist.values())
    n=len(next(iter(dist)))
    total=sum(marginal)
    for j in range(n):
        for a in range(len(marginal)+1):
            assert total*sum(w for x,w in dist.items() if x[j]>=a)<=mass*sum(marginal[a:])
    if colors is not None:
        for c in set(colors):
            group=[i for i,z in enumerate(colors) if c==z]
            sub=Counter()
            for x,w in dist.items():
                sub[tuple(x[i] for i in group)]+=w
            assert all(sub[t]*mass**(len(group)-1)==prod(
                sum(v for u,v in sub.items() if u[i]==bit) for i,bit in enumerate(t))
                for t in product(range(len(marginal)),repeat=len(group)))
    moment=sum(w*F(3,2)**i for i,w in enumerate(marginal))/total
    # Direct moment test at a rational argument with no radicals.
    assert (sum(w*F(3,2)**sum(x) for x,w in dist.items())/mass)**k <= (
        sum(w*F(3,2)**(k*i) for i,w in enumerate(marginal))/total)**n
    for h in range(n*(len(marginal)-1)+1):
        tail=F(sum(w for x,w in dist.items() if sum(x)>=h),mass)
        cap=moment**n*F(2,3)**h
        assert tail**k<=cap
    return tail,cap  # actual tail and kth power of bound at maximum


def examples():
    for k in (1,2,3,6):
        blocks=([int(x[j//k]>0) for j in range(6)] for x in product(range(3),repeat=6//k))
        p,u=compare(blocks,k,[1,2],[i%k for i in range(6)])
        assert p==F(2,3)**(6//k) and u==F(8,9)**6
        print('blocks',k,p,u)
    chain=([int(a+b<=2) for a,b in zip(x,x[1:])] for x in product(range(3),repeat=7))
    print('chain',compare(chain,2,[1,2],[0,1]*3))
    triangle=([int(a+b<=2) for a,b in zip(x,x[1:]+x[:1])] for x in product(range(3),repeat=3))
    print('triangle',compare(triangle,2,[1,2]))
    # A 4-slot stratum with 2 cues, 2 marks has weights 1:8:4 after doubling.
    def level(u):
        return int(u>=1)+int(u>=9)
    full=([level(x[0]),level((x[0]+x[1])%13),level(x[1])]
          for x in product(range(13),repeat=2))
    print('variable overlaps',compare(full,2,[1,8,4]))
    # Slot odds ratio one by symmetry, upper tail larger than the doubled reference.
    assert F(1,2)>F(4,13)
    # 255 nonzero binary linear functionals. Rank two for every two different rows.
    mask=range(1,256)
    totals=Counter(sum((i&s).bit_count()%2==0 for i in mask) for s in range(256))
    assert totals=={255:1,127:255}
    assert F(1,256)**3>F(8,9)**255
    # Conditioning on fixed counts in every stratum.
    valid=[x for x in product((0,1),repeat=12)
           if all(i+1-j==1 for i,j in zip(x,x[1:]+x[:1]))]
    assert valid==[(0,)*12,(1,)*12] and F(1,2)**2>F(8,9)**12


def line_tables():
    cases=0
    for edges in [list(product(range(2),range(2))),list(product(range(2),range(3))),
                  [(0,0),(0,0),(1,0),(1,1),(0,1)],
                  [(i,j) for i in range(3) for j in (i,(i+1)%3)]]:
        choices=list(product((0,1),repeat=len(edges)))
        margins=defaultdict(list)
        for bits in choices:
            key=tuple(sum(y for y,e in zip(bits,edges) if e[b]==v)
                      for b in (0,1) for v in sorted({e[b] for e in edges}))
            margins[key].append(bits)
        for row in margins.values():
            for cues in choices:
                counts=Counter(sum(x*y for x,y in zip(bits,cues)) for bits in row)
                norm=sum(n*2**x for x,n in counts.items())
                for s in counts:
                    ratio=F(2**s*len(row),norm)
                    uniform=F(sum(n for x,n in counts.items() if x>=s),len(row))
                    doubled=F(sum(n*2**x for x,n in counts.items() if x>=s),norm)
                    assert doubled>=uniform*ratio
                    assert (doubled==uniform*ratio)==(s==max(counts))
                    cases+=1
    cycle=margins[(1,)*6]
    assert Counter(sum(b[::2]) for b in cycle)=={0:1,3:1}
    # Four inputs. Compare step-down Holm to closed Bonferroni including ties.
    for p in product(map(F,('0','.001','.09','.30','1')),repeat=4):
        order=sorted(range(4),key=p.__getitem__)
        for i in range(4):
            a=min(1,max((4-j)*p[t] for j,t in enumerate(order) if j<=order.index(i)))
            b=min(1,max(n*min(p[t] for t in s) for n in range(1,5)
                        for s in combinations(range(4),n) if i in s))
            assert a==b and p[i]<=a<=4*p[i]
    return cases


def physical():
    # Word = (artificial root, ending cue, initial flag).
    # Four separate movable targets with distinct nonrepeating separators.
    def make(bits):
        return [[word for j,x in enumerate(bits) for word in
                 ((100+10*r+j,r,0),(j,0,x if r else 1-x))] for r in (0,1)]
    def slots(rows):
        result=defaultdict(list)
        for line,words in enumerate(rows):
            for i,(root,end,initial) in enumerate(words[1:],1):
                role='second' if i==1 else 'last' if i==len(words)-1 else 'interior'
                result[root,end,role].append((line,words[i-1][1],initial))
        return {key:row for key,row in result.items()
                if all(len({x[j] for x in row})>1 for j in (1,2))}
    def pairs(words):
        return set(zip(words,words[1:]))
    for bits in product((0,1),repeat=4):
        a,b=make(bits)
        assert pairs(a).isdisjoint(pairs(b))
        moving=slots([a,b])
        assert len(moving)==4 and all({r[0] for r in v}=={0,1} for v in moving.values())
        assert sum(y*q for v in moving.values() for _,y,q in v)==sum(bits)
        # Concatenate the blocks inside one line. With flanking tokens every
        # target is interior. A single bit can now drive all four allocations
        # without sharing the bit across lines or changing any margin.
        line=[(500,0,0)]+a+b+[(501,0,0)]
        mobile=slots([line])
        assert len(mobile)==4 and len(pairs(line))==len(line)-1
        assert sum(y*q for v in mobile.values() for _,y,q in v)==sum(bits)
    # Repeat one full sequence on a second line. Same four variable cells, twice
    # as many slots. Repeating the exact vector is possible even independently.
    a,b=make([1]*4)
    assert len(slots([a,b,a,b]))==4
    assert len(pairs(a))==7
    # Same internal pair in positions 2-3 and 3-4 of two four-word rows.
    # Grouping both initials permits four distinct target strata, with the
    # margins held by separate unmatched alternatives on three other rows.
    def phrase(flag):
        u=(1,1,flag)
        v=(2,0,flag)
        alt=(1,1,1-flag)
        other=(2,0,1-flag)
        filler=lambda i,y=0:(10+i,y,0)
        return [[filler(1,1),u,v,filler(2)],
                [filler(3),filler(4,1),u,v],
                [filler(5),alt,filler(6),other],
                [filler(7),filler(8),alt,filler(9)],
                [filler(10),filler(11),other,filler(12)]]
    for flag in (0,1):
        rows=phrase(flag)
        movable=slots(rows)
        assert len(movable)==4 and len(pairs(rows[0]) & pairs(rows[1]))==1
        assert all(len(v)==2 and sum(y*q for _,y,q in v)==flag for v in movable.values())
        assert len([key for key in movable if key[0]==2])==2


if __name__=='__main__':
    assert __debug__
    independently()
    examples()
    print('line score cutoffs',line_tables())
    physical()
