"""Small independent checks. No historical data access."""
from itertools import product, permutations
from pathlib import Path
from random import Random
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from h003_fit_frames import capacity, eligibility, project, relations, routes


def naive(x, y):
    out = []
    if len(x) < 2:
        return out
    for i, c in enumerate(x):
        for n in (2, 3, 4):
            s = y[i:i+n]
            if len(s) == n and x[:i]+s+x[i+1:] == y:
                out.append((i, (c, s), (x[:i], x[i+1:])))
    return out


def brute(rows, omit):
    count = 0
    for g, x, y in rows:
        if g == omit or len(naive(x, y)) != 1:
            continue
        others = [(a,b) for h, a, b in rows if h != g and h != omit]
        if (y, y) not in others:
            continue
        _, rule, frame = naive(x, y)[0]
        evidence = set()
        for a, _ in others:
            for b, _ in others:
                paths = naive(a, b)
                if len(paths) == 1 and paths[0][1] == rule and paths[0][2] != frame:
                    evidence.add(paths[0][2])
        count += len(evidence) >= 2
    return count


def project_check():
    fit, skip = "a"*20, "b"*20
    def fixture(values):
        runs = [{"group":skip, "words":["poison"]}, {"group":fit, "words":[values]},
                {"group":skip, "words":["poison"]}]
        return {"runs":runs}
    data = json.dumps({"id":"fixture","sides":[fixture([2, 1, 4]),fixture([2, 3])]},
                      separators=(",", ":")).encode() + b"\n"
    # Invalid JSON in skipped arrays would prevent any all-document decode.
    data = data.replace(b'["poison"]', b'invalid')
    assert project(data, "fixture", {fit.encode():0}, 0) == (1, [(0, (2,3), (2,1,4))])
    try:
        project(data, "fixture", {skip.encode():0}, 0)
    except json.JSONDecodeError:
        pass
    else:
        raise AssertionError


def invented_only_options(forms, query):
    # No answer, site, supplied pair or mark. Refuse multiple explanations.
    by_rule = {}
    for x, y, paths in relations(forms):
        if len(paths) == 1:
            _, rule, frame = paths[0]
            by_rule.setdefault(rule,set()).add(frame)
    out = set()
    for i, a in enumerate(query):
        l, r = query[:i], query[i+1:]
        for (src, s), frames in by_rule.items():
            if src == a and l+r and len(frames-{(l,r)}) >= 2:
                w = l+s+r
                if w in forms and len(naive(query,w)) == 1:
                    out.add((i, w))
    return out


def tests():
    project_check()
    words = [p for k in range(1,7) for p in product(range(2),repeat=k)]
    observed = {(x,y):list(p) for x,y,p in relations(words)}
    for x, y in product(words,repeat=2):
        assert observed.get((x, y), []) == list(routes(x,y)) == naive(x,y)
    assert len(tuple(routes((1,1),(1,1,1)))) == 2
    assert not list(routes((1,),(2,3)))
    assert not list(relations([(1,2),(1,3),(4,)]))  # no token joins
    # Worlds differ only in cause. The long query spelling is elsewhere in both.
    written = [(1,0),(1,2,3),(4,0),(4,2,3),(5,2,3)]
    query = (5,0)
    assert invented_only_options(written, query) == {(1, (5,2,3))}
    assert not invented_only_options(written[:2]*15 + written[-1:],query)
    assert not invented_only_options(written,(4,1))
    assert not invented_only_options(written[:-1],query)
    assert len(invented_only_options(written+[(1,3,2),(4,3,2),(5,3,2)],query)) == 2
    for perm in permutations(range(6)):
        def relabel(w):
            return tuple(perm[k] for k in w)
        assert invented_only_options(list(map(relabel, written)), relabel(query)) == {
            (1, relabel((5,2,3)))}
    fixture = [(0,query,written[-1]),(1,written[0],written[1]),(1,written[1],written[1]),
               (2,written[2],written[3]),(3,written[3],written[3]),(2,written[4],written[4])]
    r = Random(841105)
    for i in range(61):
        data = fixture[:] if i == 0 else r.choices(fixture,k=11)+[
            (r.randrange(4), r.choice(words), r.choice(words)) for _ in range(5)]
        idx, unchanged = eligibility(data)
        for omit in [None,0,1,2,3]:
            totals, _ = capacity(data,idx,unchanged,omit)
            assert totals["supported"] == brute(data,omit)
            if i == 0 and omit is None:
                assert totals["supported"] == 1
    print("OK: excluded-row trap, 15876 word pairs, 720 permutations, 305 deletion checks")


if __name__ == "__main__":
    tests()
