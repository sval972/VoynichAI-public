"""Offline reference. All ledger entries are invented. No external input or output files."""
from dataclasses import dataclass, replace
from datetime import date
from itertools import product


@dataclass(frozen=True)
class Event:
    key: str
    kind: str
    obj: str
    lo: int | None = None
    hi: int | None = None
    source: str | None = None
    sender: str | None = None
    recipient: str | None = None
    about: str | None = None


class Ledger:
    """Inclusive integer days 1..end. Links are (left, operator, right)."""
    def __init__(self, items, end, links=()):
        if type(end) is not int or end < 1:
            raise ValueError("bad horizon")
        self.events, self.bounds = {}, {}
        for x in items:
            if not x.key or x.key in self.events:
                raise ValueError("missing or repeated key")
            lo, hi = 1 if x.lo is None else x.lo, end if x.hi is None else x.hi
            if type(lo) is not int or type(hi) is not int or not 1 <= lo <= hi <= end:
                raise ValueError("bad interval")
            self.events[x.key], self.bounds[x.key] = x, (lo, hi)
        for x in self.events.values():
            if x.about is not None and x.about not in self.events:
                raise ValueError("unknown subject")
        self.links = tuple(links)
        self.edges = self.compile(self.links)

    def compile(self, links):
        edges = []
        for a, op, b in links:
            if a not in self.events or b not in self.events or op not in ("<", "<=", "="):
                raise ValueError("unknown endpoint or relation")
            edges.append((a, int(op == "<"), b))
            if op == "=":
                edges.append((b, 0, a))
        return edges

    def witness(self, extra=()):
        # Minimal days satisfying t[b] >= t[a]+delta. A positive cycle is impossible.
        edges = self.edges + self.compile(extra)
        day = {k: v[0] for k, v in self.bounds.items()}
        for _ in range(len(day)):
            changed = False
            for a, delta, b in edges:
                if day[b] < day[a] + delta:
                    day[b] = day[a] + delta
                    if day[b] > self.bounds[b][1]:
                        return None
                    changed = True
            if not changed:
                return day
        return None if day else {}

    def possibilities(self, a, b):
        # A witness is a schedule of reported events, never proof of their occurrence.
        return {symbol: w for symbol, link in (
            ("<", (a, "<", b)), ("=", (a, "=", b)), (">", (b, "<", a)))
            if (w := self.witness([link])) is not None}

    def classify(self, a, op, b):
        if op not in ("<", "=", ">", "<=", ">="):
            raise ValueError("bad question")
        cases = set(self.possibilities(a, b))
        if not cases:
            return "inconsistent premises"
        if cases <= set(op):
            return "forced"
        return "possible" if cases.intersection(op) else "contradicted"

    def physical_chain(self, keys, obj, parties):
        # Sufficient direct evidence only. Explicit object, named endpoints, forced order.
        if not keys or not obj or len(parties) != len(keys)+1 or not all(parties):
            return False
        if self.witness() is None:
            return False
        for i, key in enumerate(keys):
            x = self.events[key]
            if (x.kind not in ("handover", "approval_delivery", "physical_receipt")
                    or (x.obj, x.sender, x.recipient) != (obj, parties[i], parties[i+1])):
                return False
            if i and self.classify(keys[i-1], "<", key) != "forced":
                return False
        return True


def exhaustive():
    # Independent enumeration. No edge conversion, relaxation or shared date comparisons.
    keys = "abc"
    intervals = [(l, h) for l in range(1, 4) for h in range(l, 4)]
    checked = 0
    for spans in product(intervals, repeat=3):
        entries = [Event(k, "note", "X", *span) for k, span in zip(keys, spans)]
        dates = list(product(*(range(l, h+1) for l, h in spans)))
        for ops in product((None, "<", "<=", "="), repeat=3):
            links = [(keys[i], op, keys[(i+1) % 3]) for i, op in enumerate(ops) if op]
            L = Ledger(entries, 3, links)
            feasible = set()
            for d in dates:
                for i, op in enumerate(ops):
                    x, y = d[i], d[(i+1) % 3]
                    if (op == "<" and x >= y or op == "<=" and x > y or op == "=" and x != y):
                        break
                else:
                    feasible.add(d)
            expected = {"<" if a < c else ">" if a > c else "=" for a, b, c in feasible}
            got = L.possibilities("a", "c")
            assert set(got) == expected
            for s, w in got.items():
                assert tuple(w[k] for k in keys) in feasible
                assert s == ("<" if w["a"] < w["c"] else ">" if w["a"] > w["c"] else "=")
            checked += 1
    assert checked == 13824
    return checked


def rejected(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError("did not reject bad input")


def checks():
    a = Event("a", "approval_delivery", "book", 10, 10, "R", "A")
    b = Event("b", "sale", "book", 12, 12, "R", "A", "B")
    x = Event("x", "document", "papers", 19, 19, "R", about="b")
    t = Event("t", "title_transfer", "book", source="unknown")
    f = Event("f", "offer", "book", 2, 3)
    g = Event("g", "letter", "papers", 7, 8, about="f")
    L = Ledger([a, b, x, t, f, g], 20)
    assert L.classify("a", "<", "b") == "forced"
    assert L.classify("b", "<", "x") == "forced"
    assert L.classify("b", "=", "x") == "contradicted"
    assert set(L.possibilities("b", "t")) == {"<", "=", ">"}
    assert L.classify("b", "<", "t") == "possible"
    assert L.witness([("f", "=", "g")]) is None
    assert not L.physical_chain(["a"], "book", ["A", "B"])
    assert not L.physical_chain(["b"], "book", ["A", "B"])
    assert len({e.source for e in (a, b, x)}) == 1
    # Two reports of one closing day conflict only under a same-day constraint.
    claims = [Event("r", "reported_close", "show", 5, 5),
              Event("s", "reported_close", "show", 6, 6)]
    assert Ledger(claims, 9).classify("r", "=", "s") == "contradicted"
    assert Ledger(claims, 9, [("r", "=", "s")]).classify("r", "<", "s") == "inconsistent premises"
    assert Ledger([f, g], 10, [("g", "<", "f")]).witness() is None
    open_dates = [replace(t, key=k) for k in "ij"]
    assert Ledger(open_dates, 3, [("i", "<", "j"), ("j", "<=", "i")]).witness() is None
    assert Ledger(open_dates, 3, [("i", "<=", "j"), ("j", "<=", "i")]).classify("i", "=", "j") == "forced"
    assert Ledger([replace(f, lo=None), replace(g, hi=None)], 9).classify("f", "<", "g") == "forced"
    rejected(lambda: Ledger([a, a], 20))
    for bad in (replace(a, lo=11), replace(a, hi=21), replace(a, lo=0), x):
        rejected(lambda: Ledger([bad], 20))
    rejected(lambda: L.witness([("a", "<", "absent")]))
    rejected(lambda: L.classify("a", "=", "absent"))
    first = replace(a, recipient="B")
    next_move = Event("c", "physical_receipt", "book", 13, 14, "S", "B", "C")
    def chain(one, two):
        return Ledger([one, two], 20).physical_chain(["a", "c"], "book", ["A", "B", "C"])
    assert chain(first, next_move)
    for bad in (replace(next_move, recipient=None), replace(next_move, sender="D"),
                replace(next_move, kind="title_transfer"), replace(next_move, lo=9),
                replace(next_move, obj="papers"), replace(next_move, obj="volume")):
        assert not chain(first, bad)
    # If membership in the travelling bundle is unknown both histories survive.
    assert {("book" in contents) for contents in ({"other"}, {"book", "other"})} == {True, False}


def displays():
    # Assumed actual three public days. One slot per day, O original, F copy, - absent.
    worlds = {"".join(v) for v in product("OF-", repeat=3)}
    first = {w for w in worlds if w[0] == "O"}
    last = {w for w in worlds if w[-1] == "O"}
    assert "OFF" in first and "OOO" in first and len(first) == 9
    assert first & last == {"OOO", "OFO", "O-O"}
    assert {w for w in worlds if all(x == "O" for x in w)} == {"OOO"}
    assert {w for w in worlds if w[-1] == "O" and "O" not in w[:-1]} == {"FFO", "F-O", "-FO", "--O"}
    assert len(last) == 9
    # Same title alone leaves buyer's object unresolved. A unique persistent ID resolves it.
    lots = [("alpha", "T"), ("beta", "T")]
    assert {k for k, title in lots if title == "T"} == {"alpha", "beta"}
    assert {k for k, title in lots if k == "alpha" and title == "T"} == {"alpha"}
    for closing, distance in [(2, 26), (3, 27)]:
        days = (date(1915, 11, closing) - date(1915, 10, 7)).days
        assert days == distance == 31-7+closing
        assert days+1 == (31-7+1)+closing
    return len(worlds)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run without optimization")
    checks()
    print(exhaustive(), "interval ledgers and", displays(), "display histories verified")
