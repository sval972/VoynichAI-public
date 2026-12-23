"""No inputs. Two artificial complete-word laws and exact level-1/20 envelopes."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb, prod

BITS = (0, 1)
ALPHA = F(1, 20)
# (TRAIN lines, TRAIN words, additional lines, additional words, maximum width)
SIZES = {"ZL": (23, 191, 23, 124, 13), "IT": (88, 683, 75, 471, 14),
         "common ZL": (22, 180, 22, 118, 13), "common IT": (22, 181, 22, 122, 14),
         "1/A/H ZL": (10, 58, 19, 91, 11), "1/A/H IT": (41, 210, 56, 292, 12)}
P = (F(1, 2), F(83, 150))  # A then W


def word(q, o, e):
    return "q"*q + "ao"[o] + "by"[e]


def bern(bit, p):
    return p if bit else 1 - p


def tables():
    words = {word(q, o, e): (q, o, e) for q, o, e in product(BITS, repeat=3)}
    assert len(words) == 8
    r = (F(1, 20), F(9, 20))
    ref = {w: bern(q, r[o])/4 for w, (q, o, e) in words.items()}
    assert sum(ref.values()) == 1
    A, W = {}, {}
    for y, a in enumerate((F(3, 20), F(7, 20))):
        for w, (q, o, e) in words.items():
            mass = sum(ref[v] for v in words if words[v][0] == q)
            W[y, w] = bern(q, a) * ref[w] / mass
        for o in BITS:
            marked = sum(W[y, w] for w in words if words[w][:2] == (1, o))
            overall = sum(W[y, w] for w in words if words[w][1] == o)
            t = 2 * marked / overall - r[o]
            assert 0 <= t <= 1
            print("Y O, W opening, W marked given opening, channel", y, o, overall, marked/overall, t)
            for q, e in product(BITS, repeat=2):
                w = word(q, o, e)
                A[y, w] = (ref[w] + bern(q, t)/4)/2
                assert A[y, w] == W[y, w]/(2*overall)
                assert W[y, w] / A[y, w] == 2*bern(y == o, P[1])
        for law, p in zip((A, W), P):
            assert sum(law[y, w] for w in words) == 1
            assert sum(law[y, w] for w in words if words[w][1] == y) == p
    return words, (A, W)


def envelope(n, reverse):
    # Common denominator per law. Sort by number of matches for W, mismatches for A.
    p, q = P if not reverse else tuple(1-x for x in reversed(P))
    assert p < q
    def masses(r):
        a, b = r.numerator, r.denominator-r.numerator
        m = a**n
        for k in range(n, -1, -1):
            yield m
            m, rem = divmod(m*k*b, (n-k+1)*a)
            assert rem == 0
    d, e = p.denominator**n, q.denominator**n
    u = v = 0
    for k, (x, z) in enumerate(zip(masses(p), masses(q))):
        if 20*(u+x) > d:
            gamma = F(d-20*u, 20*x)
            assert 0 <= gamma < 1
            cut = k-1 if reverse else n-k+1
            return cut, F(u,d), F(v,e), gamma, (v+gamma*z)/e
        u += x
        v += z
    raise AssertionError


def short_lines():
    words, laws = tables()
    cases = 0
    for n in (1, 2, 3):
        # None means continue. A bit is a supplied (possibly reset) initial ending.
        for first, later in product(BITS, product((None, 0, 1), repeat=n-1)):
            resets = (first,) + later
            hist = [Counter(), Counter()]
            rows = []
            for seq in product(words, repeat=n):
                ys = tuple(seq[i-1].endswith('y') if r is None else r
                           for i, r in enumerate(resets))
                hits = tuple(w.removeprefix('q').startswith('o') == y for y, w in zip(ys, seq))
                row = tuple(prod(law[y,w] for y,w in zip(ys, seq)) for law in laws)
                assert row[1]/row[0] == F(83,75)**sum(hits)*F(67,75)**(n-sum(hits))
                for h, prob in zip(hist, row):
                    h[hits] += prob
                rows.append(row)
                cases += 1
            for h, p in zip(hist, P):
                assert sum(h.values()) == 1 and len(h) == 2**n
                assert all(h[s] == prod(bern(x,p) for x in s) for s in h)
            for rev in BITS:
                # Independent greedy fill on individual texts, no binomial grouping.
                rem, power = ALPHA, F()
                for row in sorted(rows, key=lambda r: r[1-rev]/r[rev], reverse=True):
                    take = min(rem, row[rev])
                    power += take*row[1-rev]/row[rev]
                    rem -= take
                    if rem == 0:
                        break
                assert power == envelope(n, rev)[-1]
    print("short sequence checks", cases)


def audit(n, rev):
    cut, size, ordinary, gamma, optimal = envelope(n, rev)
    # Recompute success-count tails directly by binomial coefficients.
    for p, goal, rand in zip(P[::1-2*rev], (size, ordinary), (ALPHA, optimal)):
        a, d = p.as_integer_ratio()
        lo, hi, edge = (0,cut,cut+1) if rev else (cut,n,cut-1)
        def weight(j):
            return comb(n,j)*a**j*(d-a)**(n-j)
        s = sum(weight(j) for j in range(lo,hi+1))
        assert goal*d**n == s and rand*d**n == s+gamma*weight(edge)
    print(n, "W null" if rev else "A null", cut,
          *(f"{float(x):.9f}" for x in (size,ordinary,gamma,optimal)), optimal >= F(4,5))


def main():
    short_lines()
    for rev in BITS:
        lo, hi = 0, 1024
        assert envelope(lo, rev)[-1] < F(4,5) <= envelope(hi, rev)[-1]
        while hi-lo > 1:
            mid = (hi+lo)//2
            if envelope(mid, rev)[-1] >= F(4,5):
                hi = mid
            else:
                lo = mid
        print("threshold bracket")
        audit(lo, rev)
        audit(hi, rev)
    for pooled in BITS:
        for name, (l,w,x,z,_) in SIZES.items():
            print("development" if pooled else "TRAIN", name)
            for rev in BITS:
                audit(w-l+pooled*(z-x), rev)


if __name__ == "__main__":
    main()
