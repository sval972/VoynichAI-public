"""Lengths and invented words only. No edition adapter."""
from fractions import Fraction
from itertools import combinations, product
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from psalm_blind_alignment_fixture import unique_flanks


def mask(n):
    """One-based, tied to verse length only. Apply unchanged in every witness."""
    return tuple(range(3,n-1,5))


def locate(n,readers):
    """After independent verse, identity, equal length and slot checks. No mask retry."""
    hidden=mask(n)
    data=[]
    for read in readers:
        data.append(tuple(None if j in hidden else read(j) for j in range(1,n+1)))
    assert len(data)>=2
    found=[]
    for j in hidden:
        contexts=[unique_flanks(words,j-1) for words in data]
        if None not in contexts and len(set(contexts))==1:
            found.append(j)
    return tuple(found)


def exhaustive(n):
    best=0
    positions=range(3,n-1)
    for k in range(len(positions)+1):
        for centers in combinations(positions,k):
            occupied={j+d for j in centers for d in range(-2,3)}
            if len(occupied)==5*k:
                best=max(best,k)
    return best


def tail(n,k):
    return Fraction(sum(comb(n,i) for i in range(k,n+1)),2**n)


def main():
    for n in range(19):
        hidden=mask(n)
        assert len(hidden)==exhaustive(n)==n//5
        def read(j):
            assert j not in hidden
            return j
        assert locate(n,[read,read,read])==hidden
    assert mask(10)==(3,8)
    assert not locate(10,[lambda j:1,lambda j:1])
    assert locate(10,[lambda j:j,lambda j:None if j==1 else j])==(8,)
    # A possible competing placement uses the other masked focal slot.
    # Flanks at 3 and 7 can coincide if slot 8 is allowed to match slot 4.
    seq=[1,2,9,2,1,2,8,9,1,7]
    assert 3 not in locate(10,[lambda j:seq[j-1]]*2)
    assert unique_flanks(tuple(None if i==3 else x for i,x in enumerate(seq,1)),2)
    for n in range(1,11):
        counts=[sum(bits) for bits in product((0,1), repeat=n)]
        for k in range(n+1):
            assert tail(n,k)==Fraction(sum(c>=k for c in counts),len(counts))
    assert min(n for n in range(1,11) if tail(n,n)<=Fraction(1,20))==5
    assert tail(4,4)==Fraction(1,16) and tail(5,5)==Fraction(1,32)
    assert tail(8,7)==Fraction(9,256) and tail(7,6)==Fraction(8,128)
    print("OK: lengths 0..18, common simultaneous masks, wildcard competition, exact tails n=1..10")


if __name__=="__main__":
    assert __debug__
    main()
