"""Projection identities and counterexamples, no external inputs."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import prod

bits = (0,1)
m = F(7,50)
a = (F(3,40), F(41,200))
channel = tuple(2*p-m for p in a)
assert channel == (F(1,100), F(27,100))
vocab = ("ab","ay","ac")  # All openings the same. Only ay carries the ending flag.


def bern(j,p):
    return p if j else 1-p


def law(g,y,fs):
    """Build the full (base,mark) law by the specified two-stage draw."""
    out = Counter()
    for j,q in product(bits,repeat=2):
        if g == "W":
            mass = bern(j,a[y])*(j == q)
        else:
            mass = bern(j,m)*((j == q)+bern(q,channel[y]))/2
        for s,b in zip(vocab,fs[j]):
            out[s,q] += mass*b
    assert sum(out.values()) == 1 and min(out.values()) >= 0
    assert sum(out[s,1] for s in vocab) == a[y]
    return out


def sequence():
    # Overlap, missing class-specific forms, role variation and ending feedback.
    roles = (((2,1,0),(0,1,2)), ((1,2,1),(1,1,2)), ((0,1,0),(0,0,1)))
    rows = [tuple(tuple(F(x,sum(w)) for x in w) for w in pair) for pair in roles]
    count = 0
    for g in "AW":
        full = [[law(g,y,pair) for y in bits] for pair in rows]
        for first,reset in product(bits,(None,0,1)):
            total = 0
            for bases in product(vocab,repeat=3):
                ys = [first,int(bases[0].endswith("y")),int(bases[1].endswith("y"))]
                if reset is not None:
                    ys[2] = reset
                # Sum every mark vector vs simulating bases from observed classes.
                observed = sum(prod(row[y][s,q] for row,y,s,q in zip(full,ys,bases,marks))
                               for marks in product(bits,repeat=3))
                simulated = sum(prod(bern(j,m if g=="A" else a[y])*row[j][vocab.index(s)]
                                     for row,y,s,j in zip(rows,ys,bases,classes))
                                for classes in product(bits,repeat=3))
                assert observed == simulated
                total += observed
                count += 1
            assert total == 1
    print("sequence probabilities checked",count)


def projections():
    # External direction delta_ay - delta_ab. Check orthogonal, reversed, aligned.
    d = (-1,1,0)
    fs = (((F(1,2),F(1,2),0),(0,0,1)), ((0,1,0),(1,0,0)), ((1,0,0),(0,1,0)))
    for pair,want in zip(fs,(0,-F(13,50),F(13,50))):
        for g in "AW":
            rows = [law(g,y,pair) for y in bits]
            delta = [sum(rows[1][s,q]-rows[0][s,q] for q in bits) for s in vocab]
            assert any(delta) == (g=="W")
            assert len({s[0] for s in vocab}) == 1 and sum(delta)==0
            got = sum(x*z for x,z in zip(d,delta))
            assert got == (want if g=="W" else 0)
    # If estimating two means requires both groups to occur, the first outcome
    # can be selected by the next Y. Two transitions with first Y=0.
    dist = (F(1,2), F(1,2), 0)
    total = take = 0
    for i,j in product(bits,repeat=2):
        if vocab[i].endswith("y"):
            take += dist[i]*dist[j]
            total += (d[j]-d[i])*dist[i]*dist[j]
    assert take == F(1,2) and total/take == -1


def dedup(y,n,mode):
    # Distinct independent lines with the same supplied predecessor in this Y cell.
    # Projection onto the ay indicator. Include the random denominator inside E.
    row = {k:p for k,p in law("A",y,((1,0,0),(0,1,0))).items() if p}
    ans = F()
    for draw in product(row,repeat=n):
        if mode=="full":
            kept = [s for s,q in set(draw)]
        elif mode=="bare":
            kept = {s for s,q in draw}
        else:
            kept = [s for s,q in draw]
        ans += prod(row[w] for w in draw)*F(sum(s=="ay" for s in kept),len(kept))
    return ans


def repeats():
    for y in bits:
        assert dedup(y,3,"occ") == dedup(y,1,"bare") == m
        assert dedup(y,2,"full")==m
    for mode in ("full","bare"):
        x,z = (dedup(y,3,mode) for y in bits)
        print(mode,"three draws",x,z,"change",z-x,"signed projection",2*(z-x))
        assert (x==z) == (mode=="bare")
    assert dedup(0,3,"bare")== (1-(1-m)**3+m**3)/2
    assert dedup(1,3,"bare") != dedup(0,1,"bare")


if __name__ == "__main__":
    assert __debug__
    sequence()
    projections()
    repeats()
