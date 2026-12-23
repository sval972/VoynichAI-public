"""Exact finite signatures for invented transition tables only."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
from math import log2, prod


def signature(lines):
    pairs = Counter((a,b) for line in lines for a,b in zip(line,line[1:]))
    totals = Counter()
    for (a,_), n in pairs.items():
        totals[a] += n
    events = sum(totals.values())
    if events == 0:
        raise ValueError("entropy requires at least one observed transition")
    mass = Fraction(prod(n**n for n in totals.values()), prod(n**n for n in pairs.values()))
    return events, mass  # exact 2**(events * entropy_in_bits)


def bits(lines):
    n, mass = signature(lines)
    return log2(mass)/n


def main():
    segments = ["ababa","acaca"]
    assert signature(segments) == (8,16)
    for perm in permutations("abc"):
        key = str.maketrans("abc","".join(perm))
        assert signature([s.translate(key) for s in segments]) == (8,16)
    switched = [segments[0],segments[1].translate(str.maketrans("bc","cb"))]
    assert signature(switched) == (8,1)
    assert all(signature([s]) == (4,1) for s in segments + switched)
    conflated = [s.replace("c","b") for s in segments]
    assert signature(conflated) == (8,1)
    noisy = "abaxbaba"
    assert bits([noisy]) > bits([noisy.replace("x","")]) == 0
    assert bits(["".join(segments)]) > bits(["".join(switched)])
    print("pooled before/after", bits(segments),bits(switched),
          "concatenated",bits(["".join(segments)]),bits(["".join(switched)]))
    print("erasure", signature([noisy]), bits([noisy]), signature([noisy.replace("x","")]))
    # Even knowing exactly one of the two letters splits, the correct merge is unidentified.
    tape = "uvw"*21
    for first,second in (("uv","w"),("u","vw")):
        assert (first+second)*21 == tape
    assert all(Fraction(sum(p==x and q==y for p,q in zip(tape,tape[1:])),tape.count(x)) >= Fraction(95,100)
               for x,y in ("uv","vw","wu"))
    print("overlapping 95% candidates: uv 21/21, vw 21/21, wu 20/21")


if __name__ == "__main__":
    main()
