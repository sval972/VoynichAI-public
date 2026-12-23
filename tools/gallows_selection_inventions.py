"""Artificial numbers only. Test a collider, translation, and partial identification."""
from fractions import Fraction as F
from itertools import product, combinations

def mean(x):
    return F(sum(x), len(x))


def fits(r,h):
    # Only the horizontal test is copied. No original locations.
    lo, left = 0, 8
    hi = {10:20,14:24}[r]
    w = {9:4,11:5}[h]
    right = left+w
    return lo<=left<right<=hi and (left-2*w>=lo or right+2*w<=hi)


def stats(pairs):
    # first occurrence has room 10 and second 14, translated contrast t.
    dh = [b-a for a,b,t in pairs]
    return len(pairs),mean(dh),mean([4*x for x in dh]),mean([(b-a)*t for a,b,t in pairs])


def artifacts():
    # The two heights are independent of one another and room. All sites
    # have the same written word/offset. Translation is balanced on each row type.
    sample = list(product((9,11),(9,11),(-4,4)))
    contact = [(a,b,t) for a,b,t in sample if a<10 and b<14]
    geometry = [(a,b,t) for a,b,t in sample if fits(10,a) and fits(14,b)]
    assert geometry==contact
    assert stats(sample)==(8,0,0,0) and stats(contact)==(4,1,4,0)
    # Selecting on R alone in this balanced null cannot separate heights.
    assert mean([a for a,b,t in sample]) == mean([b for a,b,t in sample])
    # Wrong ordinal when cramped and tall. A neighboring low mark is always read.
    wrong = [(9 if a==11 else a,b,t) for a,b,t in sample]
    assert stats(wrong)==(8,1,4,0)
    # Same true heights. Baseline error at target, independent at shift.
    # Bounded examples with R=10, H=6 before local error, e in {0,1}.
    diff = [(f-e,f-e,t) for e,f,t in product((0,1),(0,1),(-1,1))]
    assert mean([r*h for r,h,t in diff])==F(1,2)
    assert mean([h*t for r,h,t in diff])==0
    # A genuinely shared translated error cancels instead.
    assert all((r-r)*h==0 for r,h,t in diff)
    print('n, height difference, actual product, translated product')
    for s in (sample,contact,geometry,wrong):
        print(tuple(map(int,stats(s))))


def lower(observed, missing, wrong):
    # Sharp for arbitrary missing values and substitutions of at most wrong
    # observed scores. Score domain [-1,1]. Drop the largest corrections first.
    return sum(observed)-missing-sum(1+x for x in sorted(observed,reverse=True)[:wrong])


def adverse():
    grid=(-1,0,1)
    for k in range(5):
        for obs in product(grid,repeat=k):
            for m in (0,1,2):
                for e in range(k+1):
                    bound = lower(obs,m,e)
                    attainable = [sum(truth) for truth in product(grid,repeat=k+m)
                                  if sum(x!=y for x,y in zip(truth,obs))<=e]
                    assert min(attainable)==bound>=sum(obs)-m-2*e
                    assert max(attainable)==-lower([-x for x in obs],m,e)
    # In a balanced +/-1 null, hiding m negatives and reversing e of the
    # remaining negatives realizes m+2e on the surviving score sum.
    for n in (10,190):
        for m in range(n//2+1):
            for e in range(n//2-m+1):
                pos=n//2+e
                neg=n//2-e-m
                assert pos-neg==m+2*e
    # Maximal positive spurious score from precisely 19 arbitrary deletions
    # allowing one tie in 209, conditional on the same score even existing.
    assert lower([1]*104+[-1]*85+[0],19,0)==0
    # Stage-level bound uses 15 lost sets and <=21 changed survivors.
    assert F(15+2*21,190)==F(3,10)
    assert 95*2==190
    print('small exhaustive score bounds passed')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError
    artifacts()
    adverse()
