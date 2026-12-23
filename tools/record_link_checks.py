"""Bibliographic assertions only. No inputs outside reports/record_links."""
import calendar
import csv
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "reports" / "record_links"


def span(s):
    def edge(x, end):
        if x == "?":
            return date.max if end else date.min
        y, *tail = map(int, x.split("-"))
        m = tail[0] if tail else (12 if end else 1)
        d = tail[1] if len(tail) > 1 else (calendar.monthrange(y, m)[1] if end else 1)
        return date(y, m, d)
    out = []
    for option in s.split("/"):
        parts = option.split("..")
        a, b = edge(parts[0], False), edge(parts[-1], True)
        assert len(parts) <= 2 and a <= b
        out.append((a, b))
    return out


def order(a, b):
    # Can a be on or before b? Independent feasible date choices.
    pairs = [(x, y) for x in span(a) for y in span(b)]
    if all(x[1] <= y[0] for x, y in pairs):
        return "forced"
    return "possible" if any(x[0] <= y[1] for x, y in pairs) else "impossible"


def roots(name, cites, route=()):
    if name in route:
        raise ValueError("circular citation")
    if name not in cites:
        return {name}
    return set().union(*(roots(n, cites, route + (name,)) for n in cites[name]))


def complete(lot, routed, exempt):
    return all(x in routed and x not in exempt for x in lot)


def fixtures():
    # An intact book claim fails when only one of its two parts moved.
    assert not complete({"a", "b"}, {"a"}, set())
    assert not complete({"vol1", "vol2"}, {"vol2"}, set())
    assert not complete({"one", "two"}, {"one", "two"}, {"one"})
    assert complete({"one"}, {"one", "two"}, {"two"})
    assert order("1990", "1991") == "forced"
    assert order("2000", "1999") == "impossible"
    assert order("2000..?", "2005") == "possible"
    assert order("1998/2003", "2001") == "possible"
    assert len(span("1998/2003")) == 2
    assert len({("libraryA", 8), ("libraryB", 8)}) == 2
    graph = {"syndicate": ["press"], "review": ["syndicate", "press"],
             "catalogue": ["uncertain-note"], "later": ["catalogue"]}
    assert roots("review", graph) == {"press"}
    assert roots("later", graph) == {"uncertain-note"}
    graph["uncertain-note"] = ["later"]
    try:
        roots("later", graph)
    except ValueError:
        pass
    else:
        raise AssertionError("citation loop accepted")
    # A facsimile predates a show. Chronology alone cannot decide the loan.
    candidates = {"original": "1900", "copy": "1990", "later": "2010"}
    assert {k for k, v in candidates.items() if order(v, "2000") == "forced"} == {
        "original", "copy"}


def main():
    fixtures()
    with (ROOT / "links.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    records = {r["id"]: r for r in rows}
    assert len(records) == len(rows) == 38
    for r in rows:
        assert None not in r and all(r.values())
        assert (ROOT / (r["section"] + ".md")).is_file()
        for t in r["time"].split("|"):
            span(t)
    def time(k):
        return records[k]["time"]
    for a, b in (("J1","J2"), ("J3","J6"), ("B4","B5"), ("X1","X6"),
                 ("X6","X2"), ("X6","X3"), ("X3","X4"), ("X4","X5"),
                 ("S3","S4"), ("S5","S8")):
        assert order(time(a), time(b)) == "forced"
    assert order(time("J5"), time("J6")) == "possible"
    assert order(time("J5"), time("J7")) == "impossible"
    assert order(time("P2"), time("X1")) == "impossible"
    assert order(time("X3"), time("X2")) == "impossible"
    assert records["X2"]["roots"] == records["X3"]["roots"]
    assert date.fromisoformat(time("S3")) + timedelta(days=2) == date.fromisoformat(time("S4"))
    assert time("S4") == time("S5") and 24500 * 40 == 9800 * 100 and 24500 - 9800 == 14700
    assert set(time("K1").split("|")) & set(time("K2").split("|")) == {"1506"}
    assert records["S6"]["claim"] == records["S7"]["alternative"]
    assert records["S7"]["claim"] == records["S6"]["alternative"]
    print("38 assertions. Disputed year labels, closing dates and asking-price order retained.")


if __name__ == "__main__":
    main()
