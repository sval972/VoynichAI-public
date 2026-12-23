"""Invented paragraph indices only, no data inputs. Witness to failure of exogeneity."""
from fractions import Fraction as F
from itertools import product


def retained(width):
    # Two lines totaling 12 slots. Omit each initial, retain original word numbers.
    return set(range(1,13)) - {1,width+1}


def check():
    widths = (4,6)
    # Endogenous layout. A latent heading length equally often 4 or 6 determines
    # the first break. A heading rule and a line rule then agree at every index.
    rows = [(h,h) for h in widths]
    for h,w in rows:
        assert all((j<=h)==(j<=w) for j in retained(w))
    overlap = (retained(4) & retained(6)) & set(range(5,7))
    assert overlap=={6}
    # A common fixed index-only classifier cannot fit both outcomes for index 6.
    assert min(sum((6<=w)!=guess for h,w in rows) for guess in (False,True))==1
    # Even with fixed script and matched word number, unequal apparent rates can
    # persist when the heading only sometimes determines the line break.
    # Semantics alone generates the response. W agrees with H in 3 of 4 cases.
    model = [(h,w,F(3 if w==h else 1,8)) for h,w in product(widths,repeat=2)]
    assert sum(m for _,_,m in model)==1
    rate = [sum(m for h,w,m in model if w==v and h>=6)/sum(m for _,w,m in model if w==v)
            for v in widths]
    assert rate == [F(1,4),F(3,4)]
    # Fix content length first. Force an independent break or allow continuation.
    # Word 6 is retained both ways. It switches lines, not its content status.
    for h in widths:
        assert [6<=w for w in widths]==[False,True]
        assert len({6<=h for _ in widths})==1
        assert sum((6<=h)!=(6<=w) for w in widths)==1
    print("invented matched-index checks passed")


if __name__ == "__main__":
    check()
