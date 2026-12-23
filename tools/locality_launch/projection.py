"""Bound version of locality_guard.reduce_private for a positive metadata roster."""
from collections import Counter
from locality_guard import (VIEWS, READ, Row, require, masks, number, permit,
                            windows, agreed, possible)


def compute(db, packets, seal, pages):
    require(tuple((k, *v) for k, v in pages.items()) == seal.scope)
    early = Counter()
    require(type(seal.prior) is frozenset and all(
        p in pages and type(i) is int and i > 0 for p, i in seal.prior))
    keys, blocks = masks(pages, packets, seal)
    fixed = blocks | seal.prior
    for bank in keys:
        for key in bank:
            p = key.partition(".")[0]
            fixed.add((p, number(p, key)))
    db.set_authorizer(permit)
    ordinary, strict = Counter(), Counter()
    hits = [[0]*5 for _ in VIEWS]
    unchecked = set.union(*keys)
    out = {(w, k): [0, set()] for w in VIEWS for k in ("eligible", "physical")}
    for p, (g, split, sheet) in pages.items():
        rows = []
        for v, w in enumerate(VIEWS):
            args = (w, p+".", p+"/", p, g, split)
            plan = list(db.execute("EXPLAIN QUERY PLAN " + READ, args))
            require(len(plan) == 1 and plan[0][-1] ==
                    "SEARCH main.loci USING INDEX sqlite_autoindex_loci_1 (source_id=? AND locus_id>? AND locus_id<?)")
            for key, t, ok, i, start, end, eligible in db.execute(READ, args):
                require(type(i) is int and number(p, key) == i)
                require(type(t) is str and len(t) == 2 and "A" <= t[0] <= "Z"
                        and t[1] in "abcdefghijklmnopqrstuvwxyz0123456789")
                require(type(ok) is int and ok in (0, 1)
                        and all(x in ("true", "false") for x in (start, end, eligible))
                        and ok == (eligible == "true"))
                normal = t in ("P0", "P1")
                require(normal or not ok)
                rows.append(Row(v, i, t if normal else "other", start == "true", end == "true", 3*ok))
                if normal:
                    ordinary[w] += 1
                    early[w] += (p == "f1r" and 1 <= i <= 6)
                    strict[w] += ok
                    unchecked.discard(key)
                    for j, bank in enumerate(keys):
                        hits[v][j] += key in bank
                    hits[v][-1] += (p, i) in blocks
        denied = windows(rows) | frozenset(i for side, i in fixed if side == p)
        # No supplier veto deletes an original marker or creates adjacency.
        panels = agreed(rows, denied, complete=True)
        for (w, f), cell in out.items():
            if possible(panels[VIEWS.index(w)], f == "physical"):
                cell[0] += 1
                cell[1].add(sheet)
    require(not unchecked and tuple(early[w] for w in VIEWS) == (5, 5))
    require(tuple(map(tuple, hits)) == seal.hits)
    for counts, expected in ((ordinary, seal.ordinary), (strict, seal.strict)):
        require(tuple(counts[w] for w in VIEWS) == expected)
    require(all(out[w, "eligible"] == out[w, "physical"] for w in VIEWS))
    return {w: {f: (out[w, f][0], len(out[w, f][1])) for f in ("eligible", "physical")}
            for w in VIEWS}
