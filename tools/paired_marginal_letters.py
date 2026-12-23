"""Read only a supplied prefix bank. All executable examples are invented."""

from collections import Counter, defaultdict
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from itertools import permutations, product


def mass_bounds(histogram, common_max, precision):
    """Bound a sum of scaled exponentials; the common softmax divisor cancels."""
    with localcontext() as ctx:
        ctx.prec = precision
        lo = hi = Decimal(0)
        for score, count in histogram:
            x = Decimal(score - common_max).scaleb(-6)
            weight = x.exp()  # correctly rounded at ctx.prec
            ctx.rounding = ROUND_FLOOR
            lo += max(Decimal(0), weight.next_minus()) * count
            ctx.rounding = ROUND_CEILING
            hi += weight.next_plus() * count
        return lo, hi


def unique_mode(images, scores):
    buckets = defaultdict(Counter)
    for letter, score in zip(images, scores, strict=True):
        buckets[letter][score] += 1
    classes = defaultdict(list)
    for letter, hist in buckets.items():
        classes[tuple(sorted(hist.items()))].append(letter)
    precision = max(32, len(str(max(scores) - min(scores))) + 8)
    while len(classes) > 1:
        intervals = {h: mass_bounds(h, max(scores), precision) for h in classes}
        best_lower = max(lo for lo, hi in intervals.values())
        classes = {h: letters for h, letters in classes.items()
                   if intervals[h][1] >= best_lower}
        precision *= 2
    winners = next(iter(classes.values()))
    return winners[0] if len(winners) == 1 else None


def read_ordered(raw_handles, seen_order, bank, admitted):
    """Caller supplies exactly the selected language's unchanged prefix bank."""
    if not admitted:
        return [None for _ in raw_handles]
    keys, scores = bank["keys"], bank["scores"]
    if (not keys or len(keys) != len(scores) or any(type(s) is not int for s in scores)
            or len(set(seen_order)) != len(seen_order)
            or any(len(k) != len(seen_order) or len(set(k)) != len(k) for k in keys)
            or len(set(map(tuple, keys))) != len(keys)):
        raise ValueError("invalid prefix bank")
    calls = {handle: unique_mode([k[i] for k in keys], scores)
             for i, handle in enumerate(seen_order)}
    return [calls.get(handle) for handle in raw_handles]


def fixture():
    starts = [(0, 1), (0, 2), (1, 0), (3, 0), (2, 3)]
    bank = {"keys": [list(p) + sorted(set(range(4)) - set(p)) for p in starts],
            "scores": [-500000] * 5}
    assert read_ordered("abax", "abcd", bank, True) == [0, 0, 0, None]
    assert read_ordered([17, 2, 17, 11], [17, 2, 8, 19], bank, True) == [0, 0, 0, None]
    assert read_ordered("abax", "abcd", bank, False) == [None] * 4
    equal = {"keys": [[1, 0], [0, 1]], "scores": [7, 7]}
    assert read_ordered("aba", "ab", equal, True) == [None] * 3
    equal["scores"][0] += 1
    assert read_ordered("bab", "ab", equal, True) == [0, 1, 0]
    # Independent direct weighted vote at higher precision, all small banks.
    with localcontext() as ctx:
        ctx.prec = 80
        keys = list(permutations(range(3)))
        for scores in product((0, 1000000), repeat=len(keys)):
            for i in range(3):
                col = [k[i] for k in keys]
                # Count equal weights before summation so exact ties stay ties.
                masses = []
                for a in range(3):
                    high = sum(l == a and s > 0 for l, s in zip(col, scores))
                    masses.append(Decimal(col.count(a) - high) + Decimal(1).exp() * high)
                top = [a for a, v in enumerate(masses) if v == max(masses)]
                assert unique_mode(col, scores) == (top[0] if len(top) == 1 else None)
    print("invented marginal checks passed: 192 exhaustive handle cases, ties, order, refusal, unseen, naming, noninjectivity")


if __name__ == "__main__":
    fixture()
