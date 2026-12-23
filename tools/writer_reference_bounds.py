"""Documentary arithmetic and inventions only. Run with python -I -B -S."""
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F
from itertools import product


def counts(n, tenths):
    # Nearest tenth of a percent, half up, as a conditional check only.
    return [c for c in range(n+1) if (2*tenths-1)*n <= 2000*c < (2*tenths+1)*n]


def check():
    for t in (822, 966):
        for n in range(1, 128):
            direct = [c for c in range(n+1)
                      if (Decimal(100)*c/n).quantize(Decimal(".1"), rounding=ROUND_HALF_UP)
                      == Decimal(t)/10]
            assert direct == counts(n, t)
        assert counts(127, t) == []
        print(t, "largest compatible n<=127", max((n, c) for n in range(1,128) for c in counts(n,t)))
    assert 74+53 == 127 and 720*5 == 3600
    # Invented evaluations. Books A and B are the only decided ones.
    repeats = [(0, 1)]*8 + [(1, 0)]
    pooled = F(sum(y for _, y in repeats), len(repeats))
    macro = sum(F(sum(y for b,y in repeats if b == a),
                  sum(b == a for b,y in repeats)) for a in (0, 1))/2
    assert (pooled, macro) == (F(8,9), F(1,2))
    # C mixed omitted, D tied, E outsider forced to known class (always wrong).
    possible = {F(1+c+d,5) for c,d in product([0,1], repeat=2)}
    assert (min(possible),max(possible)) == (F(1,5),F(3,5))
    # Mixed book with two credited roles. A solo assertion and an inclusive
    # membership query have different truth even for an otherwise correct name.
    assert "A" in {"A","B"} and {"A"} != {"A","B"}
    # Unlinked margins among six books, 4 correct vs 3 verified labels.
    intersections = {sum(z[:4]) for z in product((0,1), repeat=6) if sum(z)==3}
    assert intersections == set(range(max(0,4+3-6),min(4,3)+1))
    print("invented pooled, macro, bounds, overlap", pooled, macro, sorted(possible), sorted(intersections))


if __name__ == "__main__":
    check()
