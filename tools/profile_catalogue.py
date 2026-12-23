"""Overlap from published counts only. No actual keys."""
from itertools import product, combinations
from math import comb


def joint(n,p,d,m,stable):
    # old positives within: later uniform doubles, mixed doubles, others.
    u=d-m
    if not (0<=m<=d<=n and 0<=p<=n):
        raise ValueError('margins')
    return {(a,b,c) for a,b,c in product(range(u+1),range(1 if stable else m+1),range(n-d+1))
            if a+b+c==p}


def count_overlap(n,k,r):
    return max(0,k+r-n),min(k,r)


def cross():
    # Number of missing TT doubles x, whether combined survives j and
    # whether both eligible leaves in that group still contribute l.
    return {(24+2-x+j,24+l) for x,j,l in product(range(3),range(2),range(2)) if l<=j}


def controls():
    for n in range(6):
        # Synthetic finite populations only. Compare direct intersection.
        for d in range(n+1):
            for m in range(d+1):
                for p in range(n+1):
                    for stable in (False,True):
                        possible=set()
                        for mask in combinations(range(n),p):
                            a=sum(k<d-m for k in mask)
                            b=sum(d-m<=k<d for k in mask)
                            if not stable or not b:
                                possible.add((a,b,p-a-b))
                        assert joint(n,p,d,m,stable)==possible
                        if not stable:
                            assert count_overlap(n,p,d-m)==(min(a for a,b,c in possible),
                                                            max(a for a,b,c in possible))
    assert joint(3,2,3,1,True)=={(2,0,0)}
    assert joint(3,2,3,1,False)=={(2,0,0),(1,1,0)}
    assert not joint(3,2,3,2,True)
    # Different filters, identical counts. No value changes.
    lab=('A','A','B')
    assert len(lab[:2])==len(lab[1:]) and len(set(lab[:2]))!=len(set(lab[1:]))
    split=('T','T','V')
    assert len(set(split[:2]))!=len(set(split[1:]))
    for m in (1,2):
        a=joint(27,22,24,m,False)
        b=joint(27,22,24,m,True)
        assert b<a
        assert {i+j for i,j,k in a}=={19,20,21,22}
        assert {i for i,j,k in a}==set(range(19-m,23))
        assert {i for i,j,k in b}==set(range(19,23))
        print(m,sorted(a),sorted(b))
    print(sorted(cross()))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('checks required')
    controls()
