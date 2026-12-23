"""Finite artificial layouts. Distinct integer bases, odd endings supply the cue."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product


def role(i,n):
    assert n>=3 and 0<i<n
    return 'S' if i==1 else 'L' if i==n-1 else 'I'


def footprint(lines,word,start_allowed=True):
    l=len(word)
    assert l and all(len(line)>=3 for line in lines)
    inside=set()
    for r,line in enumerate(lines):
        for j in range(int(not start_allowed),len(line)-l+1):
            if tuple(line[j:j+l])==word:
                inside.update((r,i) for i in range(max(1,j),j+l))
    cues=defaultdict(dict)
    for r,i in inside:
        cues[lines[r][i],role(i,len(lines[r]))][r,i]=lines[r][i-1]%2
    return cues


def limits(lines,word,starts):
    f=footprint(lines,word,starts)
    varied={v for v,c in f.items() if len(set(c.values()))==2}
    n=len(word)
    if n==1:
        assert len(varied)<=len(f)<=3
    else:
        assert len(f)<=n+2+int(starts)
        assert all(role!='L' for _,role in varied)
        assert len(varied)<=2+(n-1)//2
        if len(set(word))==n:
            assert varied<={(word[0],'S'),(word[0],'I')}
    return varied,set(f)


def brute(lines,word,starts):
    # Determine membership separately, asking which offsets can cover a slot.
    slots=[]
    for j,line in enumerate(lines):
        for pos in range(2,len(line)+1):
            inside=any(pos-h>=(1 if starts else 2) and pos-h+len(word)-1<=len(line)
                       and all(line[pos-h-1+k]==v for k,v in enumerate(word))
                       for h in range(len(word)))
            cell=(line[pos-1],'L' if pos==len(line) else 'S' if pos==2 else 'I')
            if inside:
                slots.append((cell,line[pos-2]%2))
    # Outside flags could stay fixed at any values. Only totals inside matter.
    alternatives=defaultdict(set)
    cells=sorted(set(c for c,_ in slots))
    for bits in product((0,1),repeat=len(slots)):
        marks=tuple(sum(b for b,(v,_) in zip(bits,slots) if v==c) for c in cells)
        scores=tuple(sum(b*y for b,(v,y) in zip(bits,slots) if v==c) for c in cells)
        alternatives[marks].add(scores)
    changed={c for i,c in enumerate(cells) for vectors in alternatives.values()
             if len({row[i] for row in vectors})>1}
    return changed,set(cells)


def layouts():
    cases=0
    for lengths in ((3,),(4,),(5,),(6,),(7,),(3,3),(3,4)):
        for lines in product(*(product((0,1),repeat=n) for n in lengths)):
            for n in range(1,5):
                for word in product((0,1),repeat=n):
                    for starts in (False,True):
                        assert limits(lines,word,starts)==brute(lines,word,starts)
                        cases+=1
    assert len(footprint([(0,)*6],(0,0))[(0,'I')])==3
    print('short layout comparisons',cases)


def witnesses():
    # Each retained cell with both cues can simultaneously move one mark.
    for n in range(1,14):
        distinct=tuple(range(n))
        repeated=(0,)+tuple(1+j//2 for j in range(n-1))
        for word in (distinct,repeated):
            lines=[prefix+word+tail for prefix in ((),(50,),(51,),(50,51),(51,50))
                   for tail in ((),(54,),(54,55)) if len(prefix+word+tail)>=3]
            for starts in (False,True):
                active,touched=limits(lines,word,starts)
                if n==1:
                    assert len(active)==len(touched)==3
                elif word==distinct:
                    assert len(active)==2 and len(touched)==n+2+starts
                else:
                    assert len(active)==2+(n-1)//2
                # Give each touched cell opposite-cue slots elsewhere, without
                # creating any new occurrence of the nonsingleton template.
                if n>=2:
                    outside=[]
                    for v,r in touched:
                        for y in (0,1):
                            prefix=(100+y,) if r=='S' else (200,100+y)
                            suffix=() if r=='L' else (300,)
                            outside.append(prefix+(v,)+suffix)
                    assert not footprint(outside,word,starts)
                    for (base,r),c in footprint(lines,word,starts).items():
                        incoming={line[i-1]%2 for line in outside for i in range(1,len(line))
                                  if line[i]==base and role(i,len(line))==r}
                        assert incoming=={0,1} and c
    # Genuine link. Vary only the first member's mark in four occurrences.
    page=[(21,2,4),(20,2,4),(22,21,2,4),(22,20,2,4)]
    v=footprint(page,(2,4))
    assert limits(page,(2,4),False)[0]=={(2,'S'),(2,'I')}
    outcomes=Counter()
    for choice,weight in [(1,2),(0,1)]:
        row=[]
        for j in ('S','I'):
            c=list(v[2,j].values())
            assert sorted(c)==[0,1]
            q=[int(y==choice) for y in c]
            assert sum(q)==1
            row.append(sum(a*b for a,b in zip(c,q)))
        outcomes[tuple(row)]+=weight
    assert outcomes=={(1,1):2,(0,0):1}
    print('coupled two-stratum masses',dict(outcomes))


def cycle(n):
    # Two occurrences of each template. The initial draws are independent.
    # In the conditioned model each X_i has weights (1,8,4).
    roots=[2*i for i in range(n)]
    lines=[(101+4*i,103+4*i,roots[i],roots[(i+1)%n],200)
           for i in range(n) for _ in range(2)]
    influence=[]
    for i in range(n):
        word=(roots[i],roots[(i+1)%n])
        v=footprint(lines,word)
        assert sum(map(len,v.values()))==4 and len(v)==2
        influence.append(set(v))
        assert limits(lines,word,True)[0]==set()
    assert all(sum((x,'I') in v for v in influence)==2 for x in roots)
    kept=Counter()
    for draw in product(range(3),repeat=n):
        # The first draw has weights (1,8,4). All others have unit weights.
        totals=Counter()
        match=Counter()
        for i,line in enumerate(lines):
            a,b=line[2:4]
            first=int(i%2<draw[i//2])
            totals[a]+=first
            totals[b]+=1-first
            match[a]+=first*(line[1]%2)
            match[b]+=(1-first)*(a%2)
        if set(totals.values())=={2}:
            assert len(set(draw))==1
            kept[sum(match.values())]+=(1,8,4)[draw[0]]
    assert kept=={0:1,n:8,2*n:4}
    # Exact failure of read-two moment bound at the upper endpoint.
    assert F(4,13)**2>F(4,13)**n
    # For 12 strata even the width-penalized read-two bound would be below 1%.
    assert 25*F(4,13)**12<F(1,100)**2
    print('conditional cycle',n,dict(kept))


def rivals():
    # Two independent pairs of linked whole words, roles and classes identical.
    counts=Counter()
    for a,b in product((0,1),repeat=2):
        if 2*a+2*b==2:
            counts[2*a]+=1
    assert F(counts[2],counts.total())==F(1,2)>F(4,13)
    # Marginalizing uniform page memory over a retained five-word sequence.
    # Interior root has two alternatives, with equal small fresh probabilities.
    eta=F(1,10)
    p=F(1,1000)
    def probability(early):
        history=[]
        weight=F(1)
        for w in (1,early,2,1-early,3):
            memory=eta if history else 0
            fresh=p if w<2 else F(1,2)-p
            weight*=(1-memory)*fresh+memory*F(history.count(w),len(history) or 1)
            history.append(w)
        return weight
    a,b=map(probability,(1,0))
    assert a/b==((1-eta)*p+eta)/((1-eta)*p+eta/3)>2
    # A cue tilting two different bin probabilities by two need not give
    # the same ratio for an exact pair occupying different bins.
    def adjust(x):
        return 2*x/(1+x)
    x,y=F(1,5),F(4,5)
    assert adjust(x)/x*(1-y)/(1-adjust(y))==3
    # Uniform three-word marginals, centered identity-only coupling.
    def factor(a,b):
        return 1+F(1,2)*(3*(a==b)-1)
    assert all(sum(factor(x,y) for y in range(3))==3 for x in range(3))
    # Earlier words 1 (cue) and 2 (noncue), possible last words 1 and 0.
    assert factor(1,1)*factor(2,0)/(factor(1,0)*factor(2,1))==4
    # Three linked templates could also violate k=2 via a context selector.
    # Each fixed context changes two components. Globally the union has three.
    altered=[{0,1},{0,2}]
    assert max(map(len,altered))==2 and len(set.union(*altered))==3
    print('memory odds',a/b)


if __name__=='__main__':
    assert __debug__
    layouts()
    witnesses()
    cycle(6)
    rivals()
