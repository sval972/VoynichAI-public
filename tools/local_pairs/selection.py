"""No file inputs. Inventions illustrating the limits of a structural census."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
HERE=Path(__file__).absolute().parent
sys.path.extend(map(str,(HERE,HERE.parent)))
from pair_counter import opportunities


def example(selective):
    # 8 independent lines per preceding ending. One fixed focal pair per line.
    # The first two qualify strictly, two more locally, four lack a certain flank.
    shapes=["CCC"]*2+["CCC?"]*2+["C?C?"]*4
    agree=[1,0,1,1,0,0,1,0] if selective else [1,0]*4
    totals=Counter()
    aligned=Counter()
    denom=Counter()
    for y in (0,1):
        for i,shape in enumerate(shapes):
            q=y if agree[i] else 1-y
            edges,disjoint=opportunities(["certain" if b=="C" else "uncertain" for b in shape])
            assert edges==disjoint==int(i<4)
            for arm,take in (("all",1),("local",edges),("strict",edges and "?" not in shape)):
                if take:
                    totals[arm,y,q]+=1
                    aligned[arm]+=int(y==q)
                    denom[arm]+=1
    assert all(totals["all",y,q]==4 for y,q in product((0,1),repeat=2))
    return denom,{arm:F(aligned[arm],n) for arm,n in denom.items()}


def adjacency():
    # Identical 4 segments and certain categories may describe different true pairs.
    recorded=("a","bc","d","e")
    correct=recorded
    missing=("a","b","c","d","e")
    inserted=("a","bcd","e")
    assert len({"".join(w) for w in (correct,missing,inserted)})==1
    assert opportunities(["certain"]*3)==(1,1)
    def matches(words):
        return recorded[1:3] in tuple(zip(words,words[1:]))
    assert matches(correct) and not matches(missing) and not matches(inserted)


def leakage():
    # Separate thought experiment. 124 independent offers after a supplied ending 1.
    # An outside uncertainty flag happens to expose actual mark != latent class.
    m=F(7,50)
    t=2*F(41,200)-m
    mismatch=(m*(1-t)+(1-m)*t)/2
    assert mismatch==F(209,1250)
    all_kept=(1-mismatch)**124
    assert all_kept < F(1,20) and 1-all_kept>F(4,5)
    print("addition all kept",float(all_kept))


if __name__=="__main__":
    assert __debug__
    denom,a=example(False)
    other,b=example(True)
    assert denom==other=={"all":16,"strict":4,"local":8}
    assert set(a.values())=={F(1,2)}
    assert b==dict(a,local=F(3,4))
    adjacency()
    leakage()
    print("same counts, distinct selection and spacing examples passed")
