"""In-memory artificial schedules only. No historical identifiers, adapters or launcher."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb, prod


def need(ok):
    if not ok:
        raise ValueError


def roles(n, gaps, left, right):
    need(type(n) is int and n>=1 and type(gaps) is str and
         len(gaps)==n-1 and set(gaps)<=set('CU'))
    need(all(type(b) is str and b in ('intact','unknown','broken') for b in (left,right)))
    for j in range(2,n+1,2):  # original one-based right word
        if n<3 or 'U' in gaps[max(0,j-3):j]:
            continue
        if j==2 and left!='intact' or j==n and right!='intact':
            continue
        yield 'SECOND' if j==2 else 'LAST' if j==n else 'INTERIOR'


def count(rows, expected, attested):
    # Illustrative post-veto suppliers, already on the approved side list.
    # An inseparable hold must have denied the entire row upstream.
    need(attested is True and type(expected) is frozenset)
    seen=set()
    cells=Counter()
    for page,line,allowed,n,gaps,left,right in rows:
        need(type(page) is type(line) is int and page>0 and line>1)
        k=page,line
        need(k in expected and k not in seen and allowed is True)
        seen.add(k)
        cells.update((page,r) for r in roles(n,gaps,left,right))
    need(seen==expected)
    return dict(N=sum(cells.values()),
                endpoints=sum(v for (p,r),v in cells.items() if r!='INTERIOR'),
                U=sum(v//2 for v in cells.values()),
                reaches20=prod(comb(v,v//2) for v in cells.values())>=20)


def both(batches):
    need(type(batches) is dict and set(batches)=={'IT','ZL'})
    # No output or side effects until both return.
    return {w:count(*batches[w]) for w in ('IT','ZL')}


def check_layouts():
    comparisons=0
    for n in range(1,12):
        for gaps in map(''.join,product('CU',repeat=n-1)):
            for l,r in product(('intact','unknown','broken'),repeat=2):
                # Check intervals directly on a fence indexed by count of words to left.
                clear={k for k,z in enumerate(gaps,1) if z=='C'}
                if l=='intact': clear.add(0)
                if r=='intact': clear.add(n)
                ans=[]
                for a in range(1,n):
                    if n>=3 and a%2 and {a-1,a,a+1}<=clear:
                        ans.append({2:'SECOND',n:'LAST'}.get(a+1,'INTERIOR'))
                assert list(roles(n,gaps,l,r))==ans
                comparisons+=1
    yes='intact'
    assert list(roles(3,'CC',yes,'unknown'))==['SECOND']
    assert list(roles(4,'CCC',yes,yes))==['SECOND','LAST']
    assert list(roles(4,'CUC',yes,yes))==[]
    assert list(roles(6,'CUCCC',yes,yes))==['LAST']
    assert list(roles(6,'CCCCC','broken','unknown'))==['INTERIOR']
    good=(1,2,True,3,'CC',yes,yes)
    expected=frozenset({(1,2)})
    ok=([good],expected,True)
    assert both(dict(IT=ok,ZL=([],frozenset(),True)))=={
        'IT':dict(N=1,endpoints=1,U=0,reaches20=False),
        'ZL':dict(N=0,endpoints=0,U=0,reaches20=False)}
    for rows,gate in [([],True),([good,good],True),([good],False),([good],1)]+[
            ([good[:i]+(x,)+good[i+1:]],True) for i,x in
            enumerate((2,1,False,4,'XC',None,('intact','broken')))]:
        try:
            both(dict(IT=ok,ZL=(rows,expected,gate)))
        except ValueError:
            continue
        raise AssertionError
    for size in (0,1,5,6):
        for pages in (1,2):
            rows=[(j%pages+1,j+2,*good[2:]) for j in range(size)]
            ans=count(rows,frozenset(x[:2] for x in rows),True)
            a=[sum(x[0]==p for x in rows) for p in range(1,pages+1)]
            assert ans==dict(N=size,endpoints=size,U=sum(v//2 for v in a),
                             reaches20=size==6 and pages==1)
    return comparisons


def patterns(n):
    # Canonical set partitions of retained positions. -1 is deletion.
    if not n:
        yield ()
        return
    for row in patterns(n-1):
        for x in range(-1,max(row,default=-1)+2):
            yield row+(x,)


def checks():
    cases=0
    for n in range(6):
        for p in patterns(n):
            retained=[i for i,j in enumerate(p) if j>=0]
            flags=list(product((0,1),repeat=len(retained)))
            allocations={}
            for bits in flags:
                marks=tuple(sum(b for i,b in zip(retained,bits) if p[i]==v)
                            for v in sorted(set(p)-{-1}))
                allocations.setdefault(marks,[]).append(bits)
            for choices in allocations.values():
                assert len(choices)<=comb(n,n//2)
                for cues in flags:
                    overlap=[sum(x*y for x,y in zip(a,cues)) for a in choices]
                    assert max(overlap)-min(overlap)<=n//2
                    cases+=1
    return cases


def witness(conflict,pad):
    # Bits 0..2 shared. Left center 0..5, right center 0..2 and 6..8.
    # Right leaf 3 is marked. The final edge 9 has no movable flag.
    def bank(indices, fixed):
        return [sum(1<<i for i in list(a)+fixed) for a in combinations(indices,3)]
    left=bank(range(6),[6,7] if conflict else [6,9])
    right=bank([0,1,2,6,7,8],[3,9])
    constant=sum(1<<i for i in range(10,10+pad,2))
    score=[[((a|constant)&(b|constant)).bit_count() for b in right] for a in left]
    assert {a.bit_count() for a in left+right}=={5}
    freq=Counter()
    joint=total=0
    for row in score:
        for j,s in enumerate(row):
            l=sum(col[j]>=s for col in score)==1
            r=sum(t>=s for t in row)==1
            freq[l,r]+=1
            total+=2**s
            joint+=(l and r)*2**s
    return freq,Fraction(joint,total)


def selection():
    # Distinct, nonempty, nonforcing artificial roots. Always round-trip.
    for y,q in product((0,1),repeat=2):
        left='c'+'y'*y
        right='q'*q+'d'
        assert (left.removesuffix('y'),right.removeprefix('q'))==('c','d')
        assert list(roles(3,'CC','intact','intact'))==['SECOND']
        # One mark can change the recorded row if a join rule sees both edges.
        assert len(list(roles(3,'UC' if y*q else 'CC','intact','intact')))==1-y*q
        assert (min(len(left),len(right))>1)==bool(y*q)
    # With three Q marks among six slots the quality filter Q=Y everywhere
    # accepts precisely one assignment. Nominal hypergeometric p=1/20 there.
    fixed=set(range(3))
    assignments=list(map(set,combinations(range(6),3)))
    assert sum(a==fixed for a in assignments)==1 and len(assignments)==20
    # Fixed odd tail and length. Retokenizing an initial segment flips later roles.
    assert list(roles(5,'CCCC','intact','intact'))==['SECOND','INTERIOR']
    assert list(roles(4,'CCC','intact','intact'))==['SECOND','LAST']
    # Removing an entire pair after detecting an empty root leaves the
    # already labeled successors in place. Re-pairing would not.
    assert list(roles(6,'CCCCC','intact','intact'))[1:] != list(roles(4,'CCC','intact','intact'))
    # Optional flag removal at a second y would change its own root.
    assert 'cyy'.removesuffix('y')=='cy' and 'cy'.removesuffix('y')!='cy'


if __name__=='__main__':
    assert __debug__
    print('layout and assignment cases',check_layouts(),checks())
    selection()
    for conflict in (True,False):
        v,p=witness(conflict,0)
        assert (v,p)==witness(conflict,94)
        assert v[True,False] and v[False,True] and bool(v[True,True])!=conflict
        assert (p>0)!=conflict
        print('incompatible' if conflict else 'compatible',v,p)
