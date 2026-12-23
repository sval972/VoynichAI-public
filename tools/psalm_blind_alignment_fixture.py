"""Invented slots only. No file access, no real adapter, no answer branch."""
from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class Verse:
    number: int
    closed_by: int
    ids: tuple


@dataclass(frozen=True)
class Witness:
    identity: int
    verses: tuple
    read_written: object


def roster(witness, n):
    vv = witness.verses
    numbers = [v.number for v in vv]
    if n is None or numbers.count(n) != 1:
        return None
    v = vv[numbers.index(n)]
    if v.closed_by != n + 1:
        return None
    ids = [key for record in vv for key in record.ids]
    if None in ids or len(ids) != len(set(ids)):
        return None
    return v.ids


def context(words, center):
    return tuple(words[center+j] for j in (-2,-1,1,2))


def unique_flanks(words, k):
    if not 2 <= k < len(words)-2 or words[k] is not None:
        return None
    wanted = context(words,k)
    if None in wanted:
        return None
    for other in range(2,len(words)-2):
        if other == k:
            continue
        # Missing words AND the focal slot never disprove a competing placement.
        if all(u is None or u == v for u,v in zip(context(words,other),wanted,strict=True)):
            return None
    return wanted


def admissible(left, right, verse, ordinal):
    if left.identity == right.identity:
        return False
    a,b = roster(left,verse),roster(right,verse)
    k = ordinal-1
    if a is None or b is None or len(a) != len(b) or not 2 <= k < len(a)-2:
        return False
    def flanks(w, ids):
        return unique_flanks(tuple(None if j==k else w.read_written(ref)
                                   for j,ref in enumerate(ids)),k)
    x,y = flanks(left,a),flanks(right,b)
    return x is not None and x == y


def fixture(values, identity, k, n=1, end=2, also=(), ids=None):
    def read(ref):
        if ref == k:
            raise AssertionError("center requested")
        return values[ref]
    if ids is None:
        ids = tuple(range(len(values)))
    return Witness(identity, (Verse(n,end,ids),)+also, read)


def pair(a,b,k):
    return admissible(fixture(a,1,k),fixture(b,2,k),1,k+1)


def brute(words, k):
    """Accept only if every completion of erased slots gives a single match."""
    wanted = words[k-2:k]+words[k+1:k+3]
    if None in wanted:
        return None
    holes = [i for i,x in enumerate(words) if x is None]
    for fill in product((0,1), repeat=len(holes)):
        actual = list(words)
        for i,x in zip(holes,fill,strict=True):
            actual[i] = x
        windows = [tuple(actual[j:j+2]+actual[j+3:j+5]) for j in range(len(words)-4)]
        if windows.count(wanted) != 1:
            return None
    return wanted


def test():
    a=(1,2,3,4,5,6,7)
    k=3
    w=fixture(a,1,k)
    for hidden in (4,99,None,object()):
        assert pair(a,a[:k]+(hidden,)+a[k+1:],k)
    assert not admissible(w,w,1,4)
    assert not admissible(w,fixture(a,2,k,n=2),1,4)
    assert not admissible(w,fixture(a,2,k,end=3),1,4)
    assert not admissible(w,fixture(a,2,k,also=(Verse(1,2,(10,11)),)),1,4)
    assert not admissible(w,fixture(a,2,k,ids=(0,1,2,3,3,5,6)),1,4)
    assert not admissible(w,fixture(a,2,k,also=(Verse(2,3,(6,7)),)),1,4)
    assert not pair(a,a[1:],k)
    assert not pair(a,(1,2,8,3,4,6,7),k)  # inserted before and deleted after
    assert not pair(a,(1,2,None,4,5,6,7),k)
    repeated=(1,2,3,4,5,1,2,6,4,5)
    assert not pair(repeated,repeated,2)
    # At center 2 the hidden slot could complete a rival centered at 3.
    assert not pair((1,1,2,3,3,3),(1,1,2,3,3,3),2)
    for i in (0,1,5,6):
        assert not pair(a,a,i)
    # A deletion of the actual focal word, compensated by an earlier insertion.
    # The surviving third token now occupies the fourth slot. This is a false link.
    before=(1,1,1,2,3,4)
    after=(9,)+before[:3]+before[4:]
    assert pair(before,after,3)
    assert pair(after,before,3)
    checked=0
    for size in range(5,10):
        for i in range(2,size-2):
            for shown in product((0,1,None),repeat=size-1):
                masked = shown[:i]+(None,)+shown[i:]
                assert unique_flanks(masked,i)==brute(masked,i)
                checked+=1
    print("Invented checks passed, masked windows",checked,
          "including an accepted false alignment after compensating edits")


if __name__ == "__main__":
    assert __debug__
    test()
