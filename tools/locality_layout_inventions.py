"""Structural ceilings on anonymous invented layouts only. No file or database adapter."""
from collections import defaultdict
from dataclasses import dataclass
from itertools import product, combinations


@dataclass(frozen=True)
class Row:
    # Witness 0/1 represents IT/ZL. slots=0 means structurally present but no supply.
    view: int
    number: int
    kind: str
    start: bool
    end: bool
    slots: int


def require(value):
    if not value:
        raise ValueError("invalid or incomplete layout")


def index(rows, denied, complete):
    # Complete union including structural-only records. A true absent number is a gap.
    require(complete is True and type(denied) is frozenset)
    require(all(type(i) is int and i > 0 for i in denied))
    by = defaultdict(dict)
    for r in rows:
        require(type(r) is Row and type(r.view) is int and r.view in (0, 1)
                and type(r.number) is int and r.number > 0
                and r.kind in ("P0", "P1", "other")
                and type(r.start) is type(r.end) is bool
                and type(r.slots) is int and r.slots >= 0
                and (not r.slots or r.kind != "other"))
        require(r.view not in by[r.number])
        by[r.number][r.view] = r
    return by


def agreed(rows, denied, *, complete):
    """Retain original paragraphs, then withhold entire lines from both roles."""
    table = index(rows, denied, complete)
    supply = (defaultdict(list), defaultdict(list))
    active = previous = None
    for i, both in sorted(table.items()):
        if previous != i - 1:
            active = None
        previous = i
        if len(both) != 2 or any(r.kind == "other" for r in both.values()):
            active = None
            continue
        a, b = both[0], both[1]
        role = a.start, a.end
        if role != (b.start, b.end):
            active = None
            continue
        if a.start:
            active = i
        if active is not None and i not in denied:
            for r in (a, b):
                if r.slots:
                    supply[r.view][active].append((i, role, r.slots))
        if a.end:
            active = None
    return supply


def projected(rows, denied, *, complete):
    """Simulate two lossy summaries FROM INVENTIONS. Never infer adjacency."""
    table = index(rows, denied, complete)
    starts, ends, strict = set(), set(), []
    for i, pair in table.items():
        ordinary = [r for r in pair.values() if r.kind != "other"]
        if ordinary:
            preferred = max(ordinary, key=lambda r: r.view)
            if preferred.start:
                starts.add(i)
            if preferred.end:
                ends.add(i)
        strict.extend(r for r in ordinary if r.slots)
    # Only the strict rows and preferred flag sets survive this point.
    supply = (defaultdict(list), defaultdict(list))
    for r in strict:
        i = r.number
        if i in denied or (r.start, r.end) != (i in starts, i in ends):
            continue
        p = max((j for j in starts if j <= i), default=None)
        if p is not None and not any(p <= j < i for j in ends):
            supply[r.view][p].append((i, (r.start, r.end), r.slots))
    return supply


def possible(blocks, physical):
    """Is there room for a within edge AND a class in two paragraphs?"""
    can_span = can_compare = False
    seen = set()
    for lines in blocks.values():
        if sum(n for _, _, n in lines) < 2:
            continue
        can_compare |= len(lines) >= 2
        keys = set()
        for _, role, n in lines:
            # An eligible singleton needs a second supplying line in its paragraph.
            if (n == 1 if physical else len(lines) >= 2):
                keys.add((role, "only"))
            if n >= 2:
                keys.update(((role, "first"), (role, "last")))
            if n >= 3:
                keys.add((role, "interior"))
        can_span |= bool(keys & seen)
        seen.update(keys)
    return can_span and can_compare


def totals(pages, *, complete, relaxed=False):
    """Only counts of sides and distinct sheets by view and position convention."""
    seen = set()
    cells = {(w, f): [0, set()] for w in (0, 1) for f in ("eligible", "physical")}
    for side, sheet, rows, denied in pages:
        require(type(side) is type(sheet) is int and side not in seen)
        seen.add(side)
        blocks = (projected if relaxed else agreed)(rows, denied, complete=complete)
        for (w, f), cell in cells.items():
            if possible(blocks[w], f == "physical"):
                cell[0] += 1
                cell[1].add(sheet)
    return {k: (count, len(sheets)) for k, (count, sheets) in cells.items()}


def brute(blocks):
    # Independently label every slot absent or one of two unrelated templates.
    # Read individual sites back, drop ineligible paragraphs, then enumerate edges.
    layout = [(p, i, role, j, width) for p, lines in blocks.items()
              for i, role, width in lines for j in range(width)]
    def label(first, last):
        return first, last
    answers = set()
    for colors in product(range(3), repeat=len(layout)):
        sites = [(*slot, v) for slot, v in zip(layout, colors) if v]
        good = {p for p in blocks if len({z[-1] for z in sites if z[0] == p}) >= 2}
        if len(good) < 2:
            continue
        chosen = []
        for p, i, role, j, width, v in sites:
            if p in good:
                pos = [z[3] for z in sites if z[1] == i]
                chosen.append((p, i, v, role, label(j == min(pos), j == max(pos)),
                               label(j == 0, j == width - 1)))
        edges = [(a, b) for a, b in combinations(chosen, 2) if a[1] != b[1] and a[2] != b[2]]
        if {a[0] == b[0] for a, b in edges} != {True, False}:
            continue
        for a, b in combinations(chosen, 2):
            if a[0] != b[0] and a[2:4] == b[2:4]:
                answers.update(k for k in (0, 1) if a[4+k] == b[4+k])
    return answers


def backwards(rows, denied):
    """Independent per-supplier check for a continuous path to an explicit start."""
    out = (defaultdict(list), defaultdict(list))
    for r in rows:
        if r.number in denied or not r.slots:
            continue
        for i in range(r.number, 0, -1):
            pair = [s for s in rows if s.number == i and s.kind in ("P0", "P1")]
            flags = {(s.start, s.end) for s in pair}
            if {s.view for s in pair} != {0, 1} or len(flags) != 1:
                break
            start, end = flags.pop()
            if i < r.number and end:
                break
            if start:
                out[r.view][i].append((r.number, (r.start, r.end), r.slots))
                break
    return out


def test():
    # Tiny words with 1-2 slots are more general than the strict historical gate.
    cases = 0
    for sizes in ((2, 1), (2, 2), (1, 2, 1)):
        n = sum(sizes)
        for widths in product((1, 2), repeat=n):
            for flags in product((False, True), repeat=n):
                lines = [(j, (flags[j], False), widths[j]) for j in range(n)]
                blocks = {k: lines[sum(sizes[:k]):sum(sizes[:k+1])] for k in range(len(sizes))}
                assert brute(blocks) == {j for j in (0, 1) if possible(blocks, bool(j))}
                cases += 1
    # Full four roles, unequal widths, eligibility-only possible singleton,
    # and a third paragraph that supplies the only within edge.
    for x, y in ((1, 3), (3, 3)):
        blocks = {0: [(1, (True, False), x), (2, (False, True), 1)],
                  1: [(3, (True, False), y), (4, (False, False), 1)]}
        assert brute(blocks) == ({0} if x == 1 else {0, 1})
        assert possible(blocks, False) and possible(blocks, True) == (x > 1)
    def pair(i, start=False, end=False, width=3):
        return [Row(w, i, ("P0", "P1")[w], start, end, width) for w in (0, 1)]
    empty = frozenset()
    def compare(rows, deny=empty):
        x, y = [f(rows, deny, complete=True) for f in (agreed, projected)]
        assert x == backwards(rows, deny)
        for w in (0, 1):
            assert all(set(lines) <= set(y[w][p]) for p, lines in x[w].items())
            for mode in (True, False):
                assert not possible(x[w], mode) or possible(y[w], mode)
            for panel in (x[w], y[w]):
                # Whole-line denial, >=3 slots per strict supply.
                compact = [set(role for _, role, _ in block) for block in panel.values()]
                quick = (any(len(b) >= 2 for b in panel.values()) and
                         any(a & b for a, b in combinations(compact, 2)))
                assert possible(panel, True) == possible(panel, False) == quick
        return possible(x[0], False), possible(y[0], False)
    base = pair(1, True) + pair(2) + pair(3, end=True) + pair(4, True) + pair(5, end=True)
    assert compare(base, frozenset({1, 4})) == (True, True)
    assert compare(base, frozenset({2, 3, 5})) == (False, False)
    assert compare(pair(1) + pair(2) + pair(3)) == (False, False)
    assert compare(pair(1, True) + pair(3) + pair(4, True)) == (False, True)
    assert compare(pair(1, True) + pair(2, width=0) + pair(3) + pair(4, True)) == (True, True)
    # An undisclosed IT end contradicts the ZL non-end. Neither row is strict.
    before = pair(1, True) + pair(2, width=0) + pair(3) + pair(4, True)
    after = before.copy()
    after[2] = Row(0, 2, "P0", False, True, 0)
    assert compare(after) == (False, True)
    assert projected(before, empty, complete=True) == projected(after, empty, complete=True)
    # A withheld intervening line still defines the paragraph in both directions.
    assert compare(before, frozenset({2})) == (True, True)
    assert compare(after, frozenset({2})) == (False, True)
    assert compare(pair(1, True) + pair(2) + pair(3, True, True)) == (False, False)
    assert compare(pair(1, True, True) + pair(2, True, True)
                   + pair(3, True) + pair(4)) == (True, True)
    # Complete input vs lossy summaries for all combinations on two intervening rows.
    options = [None, ("other", False, False, 0)] + [
        ("P0", a, b, k) for a, b, k in product((False, True), (False, True), (0, 3))]
    traces = 0
    for variants in product(options, repeat=4):
        rows = pair(1, True) + [Row(j%2, 2+j//2, *r) for j, r in enumerate(variants) if r] + pair(4, True)
        for deny in (empty, frozenset({1, 2})):
            compare(rows, deny)
            traces += 1
    single = [Row(r.view, r.number, r.kind, r.start, r.end, 0 if r.view else 3) for r in base]
    counts = totals([(1, 9, base, empty), (2, 9, base, empty), (3, 8, single, empty)], complete=True)
    for f in ("eligible", "physical"):
        assert counts[0, f] == (3, 2) and counts[1, f] == (2, 1)
    try:
        totals([(1, 9, base, empty)] * 2, complete=True)
    except ValueError:
        pass
    else:
        raise AssertionError("duplicated side")
    for rows, deny, complete in ((base+base[:1], empty, True), (base, None, True),
            (base, empty, False), ([Row(0, 1, "P0", None, False, 3)], empty, True),
            ([Row(0, 1, "unknown", True, False, 0)], empty, True), ([object()], empty, True)):
        try:
            agreed(rows, deny, complete=complete)
        except ValueError:
            continue
        raise AssertionError("missing refusal")
    print("OK", cases, "slot layouts plus targeted cases,", traces, "paired traces")


if __name__ == "__main__":
    test()
