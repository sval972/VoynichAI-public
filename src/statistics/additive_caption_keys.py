"""Necessary and constructive bounds for additive readings on panels with unknown label order."""
from collections import Counter, defaultdict
from itertools import combinations, product
import random

import numpy as np


def make_rows(pages):
    return [(page, locus, words[0]) for page, rows in sorted(pages.items())
            for locus, words in rows if len(words) == 1]


def recode(rows, seed):
    alphabet = sorted({c for _, _, word in rows for c in word})
    rng = random.Random(seed)
    maps = {}
    for page in sorted({p for p, _, _ in rows}):
        shuffled = alphabet.copy()
        rng.shuffle(shuffled)
        maps[page] = dict(zip(alphabet, shuffled))
    return [(p, loc, "".join(maps[p][c] for c in word)) for p, loc, word in rows]


def matrix(rows):
    alphabet = sorted({c for _, _, word in rows for c in word})
    counter = [Counter(word) for _, _, word in rows]
    counts = np.array([[bag[c] for c in alphabet] for bag in counter], dtype=np.int32)
    pages = {}
    for p, _, _ in rows:
        if p not in pages:
            pages[p] = np.array([i for i, row in enumerate(rows) if row[0] == p])
    return alphabet, counts, pages


def count_distinct(scores, limit):
    ordered = np.sort(scores, axis=-1)
    valid = (ordered >= 1) & (ordered <= limit)
    valid[..., 1:] &= ordered[..., 1:] != ordered[..., :-1]
    return valid.sum(axis=-1)


def best_keys(rows, limit, seed, starts=12, sweeps=4):
    alphabet, counts, pages = matrix(rows)
    rng = np.random.default_rng(seed)
    keys = rng.integers(0, min(limit, 9) + 1, size=(starts, len(alphabet)))
    trials = np.arange(limit+1)
    scores = keys @ counts.T
    for _ in range(sweeps):
        for c in rng.permutation(len(alphabet)):
            partial = scores - keys[:, c, None] * counts[:, c]
            candidate = partial[:, None, :] + trials[None, :, None] * counts[:, c]
            retained = sum(count_distinct(candidate[:, :, ix], limit) for ix in pages.values())
            # Random tie-breaking is seeded, deliberately exploring different compatible keys.
            picked = (retained + rng.random(retained.shape)*0.49).argmax(axis=1)
            keys[:, c] = picked
            scores = partial + picked[:, None] * counts[:, c]
    results = []
    for key, vals in zip(keys, scores):
        mapping = {c:int(v) for c,v in zip(alphabet, key)}
        witnessed = [sum(mapping[c] for c in word) for _, _, word in rows]
        assert witnessed == vals.tolist()
        by_page = {p:len(ix)-len({witnessed[i] for i in ix if 1 <= witnessed[i] <= limit})
                   for p, ix in pages.items()}
        results.append(dict(key=mapping, values=witnessed, misses=sum(by_page.values()), by_page=by_page))
    return sorted(results, key=lambda r:(r["misses"],r["values"]))


def classes(rows, chosen):
    classes = defaultdict(list)
    for page, _, word in rows:
        inside = tuple(word.count(c) for c in chosen)
        outside = "".join(sorted(c for c in word if c not in chosen))
        classes[page,outside].append(inside)
    return classes


def lower_bound(rows, limit, audit, nsets=4):
    alphabet = sorted({c for _, _, w in rows for c in w})
    size = min(len(alphabet), 3)
    ranked = []
    for chosen in combinations(alphabet, size):
        groups = classes(rows, chosen)
        support = sum(len(lst) if not outside else len(lst)-1 for (_,outside),lst in groups.items())
        ranked.append((-support, chosen))
    panels = sorted({p for p, _, _ in rows})
    leaves = sorted({p[:3] for p in panels})
    strata = {"all":panels, **{g:[p for p in panels if p.startswith(g)] for g in leaves}}
    floors = {g:0 for g in strata}
    evidence = []
    assignments = np.array(list(product(range(limit+1),repeat=size)), dtype=np.int32)
    for _, chosen in sorted(ranked)[:nsets]:
        penalties = {p:np.zeros(len(assignments), dtype=np.int32) for p in panels}
        for (p,outside), inner in classes(rows, chosen).items():
            scores = assignments @ np.array(inner, dtype=np.int32).T
            # Equal inner totals in the same class must remain equal at every outside value.
            # Any unknown contribution is nonnegative. Outside-empty zero is always illegal.
            valid_min = 0 if outside else 1
            if audit:
                retained = np.zeros(len(assignments), dtype=np.int32)
                for j, val in enumerate(scores.T):
                    fresh = np.all(scores[:,:j] != val[:,None],axis=1)
                    retained += fresh & (val >= valid_min) & (val <= limit)
            else:
                retained = count_distinct(scores+1-valid_min, limit+1-valid_min)
            penalties[p] += len(inner)-retained
        bounds = {g:int(sum(penalties[p] for p in selected).min()) for g,selected in strata.items()}
        for g,v in bounds.items():
            floors[g] = max(floors[g],v)
        evidence.append(dict(symbols=chosen, lower=bounds))
    return floors, evidence


def assess(rows, audit, calibrate):
    limit = 30
    floors, evidence = lower_bound(rows, limit, audit)
    witnesses = best_keys(rows, limit, 2339)
    optimal = [w for w in witnesses if w["misses"] == witnesses[0]["misses"]]
    best = optimal[0]
    alternate = max(optimal,key=lambda w:sum(x!=y for x,y in zip(w["values"],best["values"])))
    assert best["misses"] >= floors["all"]
    result = dict(n=len(rows), ids=[(p,loc) for p,loc,_ in rows], floors=floors, evidence=evidence,
                  best=best, alternate=alternate, changed=sum(x!=y for x,y in zip(best["values"],alternate["values"])))
    if calibrate:
        foils = []
        for seed in range(8):
            permuted = recode(rows, 9800+seed)
            f, _ = lower_bound(permuted, limit, audit)
            upper = best_keys(permuted, limit, 2339)[0]["misses"]
            assert upper >= f["all"]
            foils.append([f["all"],upper])
        result["foil_bounds"] = foils
    return result
