"""Certified line-error floors for stationary, possibly erasing transcription codes."""
from collections import Counter, defaultdict
from functools import reduce
from operator import xor
import random
import string

SOURCE = string.ascii_letters + string.digits
TARGET = string.ascii_lowercase
PANELS = ("ALL", "EQUAL", "UNEQUAL")


def parity(words, alphabet, audit=False):
    if audit:
        counts = Counter("".join(words))
        return sum(1 << i for i, c in enumerate(alphabet) if counts[c] % 2)
    return reduce(xor, (1 << alphabet.index(c) for w in words for c in w), 0)


def rank(rows):
    pivots = {}
    for value in rows:
        while value:
            bit = value.bit_length()
            if bit not in pivots:
                pivots[bit] = value
                break
            value ^= pivots[bit]
    return len(pivots)


def column_rank(rows):
    # Pivot on row indices after explicit transpose, eliminating lowest bit first.
    cols = [sum(((row >> j) & 1) << i for i, row in enumerate(rows))
            for j in range(max((v.bit_length() for v in rows), default=0))]
    n = 0
    while cols:
        pivot = cols.pop()
        if not pivot:
            continue
        low = pivot & -pivot
        cols = [c ^ pivot if c & low else c for c in cols]
        n += 1
    return n


def packet(rows, audit):
    x = [r[1] for r in rows]
    xy = [(r[1] << len(TARGET)) | r[2] for r in rows]
    rank_x, rank_xy = rank(x), rank(xy)
    if audit:
        assert (rank_x, rank_xy) == (column_rank(x), column_rank(xy))
    return [rank_x, rank_xy, [r[0] for r in rows]]


def bound(rows, audit):
    # All candidate sums certify true lower bounds. Maximization selects a witness.
    if not rows:
        return {"n": 0, "floor": 0, "packets": []}
    winner = None
    for order in range(3):
        ordered = sorted(rows)
        if order:
            random.Random(228900 + order).shuffle(ordered)
        for width in sorted({min(len(rows), n) for n in (24, 40, 64, 96, len(rows))}):
            packets = [packet(ordered[i:i+width], False) for i in range(0, len(rows), width)]
            floor = sum(aug - plain for plain, aug, ids in packets)
            if winner is None or floor > winner["floor"]:
                winner = dict(n=len(rows), floor=floor, packets=packets)
    if audit:
        lookup = {r[0]: r for r in rows}
        assert sorted(k for _, _, ids in winner["packets"] for k in ids) == sorted(lookup)
        for rx, rxy, ids in winner["packets"]:
            assert packet([lookup[k] for k in ids], True) == [rx, rxy, ids]
    return winner


def evaluate(books, view, audit):
    fsg, eva = books["FG_FSG"], books[view]
    rows = defaultdict(list)
    for key in sorted(fsg.keys() & eva.keys()):
        group, page, locus = key
        words, target = fsg[key], eva[key]
        source_bits = (parity(words, SOURCE, audit) << 1) | 1
        row = ((group, page, locus), source_bits, parity(target, TARGET, audit))
        rows[group, "ALL"].append(row)
        rows[group, "EQUAL" if len(words) == len(target) else "UNEQUAL"].append(row)
    summary, evidence = {}, {}
    for panel in PANELS:
        cohort = {g: values for (g, p), values in rows.items() if p == panel}
        groups = {g: bound(values, audit) for g, values in cohort.items()}
        all_rows = [r for values in cohort.values() for r in values]
        pooled = bound(all_rows, audit)
        n = len(all_rows)
        floor = sum(d["floor"] for d in groups.values())
        affected = sum(d["floor"] > 0 for d in groups.values())
        omissions = {g: (floor-d["floor"])/(n-d["n"]) for g,d in groups.items() if n>d["n"]}
        minimum = min(omissions.values(), default=0)
        passed = n >= 100 and affected >= 8 and minimum > .05 and floor/n > .05
        summary[panel] = dict(lines=n, groups=len(groups), affected=affected, local_floor=floor,
                              local_fraction=floor/n if n else None, minimum_leave_group=minimum,
                              pooled_floor=max(pooled["floor"],floor), decision="LOCAL_FLOOR" if passed else "UNRESOLVED")
        evidence[panel] = dict(local=groups, pooled=pooled, omissions=omissions)
    return summary, evidence
