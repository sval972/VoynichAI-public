"""Exact post-hoc bound on the two original, exposed E2385 genuine-list matrices."""
import json
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path

from fullform_correspondence import align, learn
from historical_word_replay import edit_cost, exhaustive


def cardinalities(matrix):
    """Enumerate every partial injection, retaining all marginal choices at each minimum."""
    n = len(matrix)
    summary = []
    for k in range(n + 1):
        best, ties, examined = None, 0, 0
        for rows in combinations(range(n), k):
            for cols in permutations(range(n), k):
                examined += 1
                edges = list(zip(rows, cols))
                loss = sum(matrix[i][j] for i, j in edges)
                if best is None or loss < best:
                    best, ties, choices = loss, 0, [set() for _ in matrix]
                if loss == best:
                    ties += 1
                    assigned = dict(edges)
                    for i in range(n):
                        choices[i].add(assigned.get(i, -1))
        summary.append((best, choices, ties, examined))
    return summary


def optimum(summary, t):
    n = len(summary) - 1
    costs = [value + (n-k)*t for k, (value, *_) in enumerate(summary)]
    selected = [k for k, v in enumerate(costs) if v == min(costs)]
    choices = [set().union(*(summary[k][1][i] for k in selected)) for i in range(n)]
    return min(costs), choices, selected


def replay(matrix, t):
    """Independent subset recurrence; trace every edge that can begin an optimal suffix."""
    n = len(matrix)
    def moves(i, mask):
        yield -1, mask, t.numerator
        for j, cost in enumerate(matrix[i]):
            if not mask & (1 << j):
                yield j, mask | (1 << j), cost * t.denominator

    @lru_cache(None)
    def cost(i, mask):
        if i == n:
            return 0
        return min(edge + cost(i+1, after) for _, after, edge in moves(i, mask))

    masks = {0}
    choices = []
    for i in range(n):
        optimal = {(j, after) for mask in masks for j, after, edge in moves(i, mask)
                   if edge + cost(i+1, after) == cost(i, mask)}
        choices.append({j for j, _ in optimal})
        masks = {after for _, after in optimal}
    return Fraction(cost(0, 0), t.denominator), choices


def count(choices, truth, rows):
    counts = dict(correct=0, wrong=0, unmatched=0, ambiguous=0)
    for i in rows:
        if len(choices[i]) > 1:
            counts["ambiguous"] += 1
        elif choices[i] == {-1}:
            counts["unmatched"] += 1
        elif choices[i] == {truth[i]}:
            counts["correct"] += 1
        else:
            counts["wrong"] += 1
    return counts


def bound(matrix, truth):
    summary = cardinalities(matrix)
    crossings = {Fraction(v[0]-u[0], j-i)
                 for (i,u),(j,v) in combinations(enumerate(summary),2)}
    knots = sorted({Fraction(0)} | {t for t in crossings if t >= 0 and len(optimum(summary,t)[2]) > 1})
    regions = []
    for index, low in enumerate(knots):
        high = knots[index+1] if index+1 < len(knots) else None
        for point, t in [(True,low),(False,(low+high)/2 if high is not None else low+1)]:
            loss, choices, selected = optimum(summary, t)
            assert replay(matrix,t) == (loss, choices)
            missing = [i for i, col in enumerate(truth) if col is None]
            label = str(low) if point else f"({low},{high if high is not None else 'inf'})"
            regions.append(dict(t=label, cardinalities=selected, total=count(choices,truth,range(len(truth))),
                                present=count(choices,truth,[i for i in range(len(truth)) if i not in missing]),
                                missing=count(choices,truth,missing), choices=[sorted(s) for s in choices]))
    return dict(costs=matrix, truth=truth, cardinalities=[
        dict(k=k,min_cost=row[0],ties=row[2],examined=row[3]) for k,row in enumerate(summary)],regions=regions)


def authenticated(path, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest
    return json.loads(raw)


def main():
    # Small hand-solvable controls cover missing, a boundary tie and competing equal edges.
    toy = [[2,9],[9,6]]
    assert replay(toy,Fraction(2))[1] == [{-1,0},{-1}]
    assert bound(toy,[0,None])["regions"][3]["choices"] == [[0],[-1]]
    assert bound([[1,1],[1,1]],[0,1])["regions"][-1]["choices"] == [[0,1],[0,1]]
    custody = Path("tmp/fresh_words_20261130_custody")
    root = Path("results/E2385")
    seal = json.loads((root/"score_provenance.json").read_bytes())
    manifest = authenticated(root/"custody_manifest.json", seal["manifest_sha256"])
    masked = authenticated(custody/"masked.json", manifest["masked_sha256"])
    keys = authenticated(custody/"grade_key.json", manifest["grade_key_sha256"])
    predictions = authenticated(root/"predictions.json", seal["predictions_sha256"])
    out = {}
    for panel, key in keys.items():
        role = key["roles"]["relative"]
        q = masked[panel]["lists"][masked[panel]["query"]]
        r = masked[panel]["lists"][role]
        mapping = learn(list(q["fit"].values()),list(r["fit"].values()))
        left, right = q["held"], r["held"]
        matrix = [[align(a,b,mapping) for b in right.values()] for a in left.values()]
        assert matrix == [[edit_cost(a,b,mapping) for b in right.values()] for a in left.values()]
        assert exhaustive(matrix,list(left),list(right),10**6) == predictions[panel][role]["full"]
        matches = [key["answers"][i]["relative"] for i in left]
        assert sorted(map(len,matches)) == [0,0,1,1,1,1,1]
        truth = [list(right).index(m[0]) if m else None for m in matches]
        out[key["block"]] = bound(matrix,truth)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
