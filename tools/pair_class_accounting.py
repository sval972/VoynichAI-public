"""Exact pair counts and bounded familiarity-mixture standardization."""
from collections import Counter
from itertools import combinations
from math import comb, fsum
from random import Random

import numpy as np

MODELS = ("BASE", "HURDLE_FRESH", "HURDLE_SUBSTITUTION_IDENTITY")
VIEWS = ("ZL_EVA", "IT_EVA")
MARGIN, GUARD = .002, 1e-9


def cell_key(width, unfamiliar):
    return str(width)+"_"+str(unfamiliar)


def pair_counts(texts, stock, audit=False):
    cells = {}
    records = words = unfamiliar = all_pairs = 0
    for text in texts:
        tokens = text.split(" ")
        assert tokens and all(tokens)
        records += 1
        words += len(tokens)
        unfamiliar += sum(word not in stock for word in tokens)
        all_pairs += comb(len(tokens), 2)
        if audit:
            for left, right in combinations(tokens, 2):
                if len(left) == len(right):
                    key = cell_key(len(left), int(left not in stock)+int(right not in stock))
                    cell = cells.setdefault(key, [0, 0])
                    cell[0] += 1
                    cell[1] += sum(a != b for a, b in zip(left, right, strict=True)) == 1
        else:
            counts = Counter(tokens)
            by_width = {}
            for word, count in counts.items():
                row = by_width.setdefault(len(word), [0, 0])
                row[int(word not in stock)] += count
            for width, (known, novel) in by_width.items():
                for kind, count in enumerate((comb(known, 2), known*novel, comb(novel, 2))):
                    if count:
                        cell = cells.setdefault(cell_key(width, kind), [0, 0])
                        cell[0] += count
            types = sorted(counts)
            for i, left in enumerate(types):
                for right in types[:i]:
                    if len(left) == len(right) and sum(a != b for a, b in zip(left, right, strict=True)) == 1:
                        key = cell_key(len(left), int(left not in stock)+int(right not in stock))
                        cells[key][1] += counts[left]*counts[right]
    cells = {key:value for key,value in sorted(cells.items()) if value[0]}
    assert all(0 <= y <= n for n, y in cells.values())
    return dict(records=records, words=words, unfamiliar=unfamiliar, all_pairs=all_pairs,
                same_width_pairs=sum(value[0] for value in cells.values()),
                near_pairs=sum(value[1] for value in cells.values()), cells=cells)


def arrays(book, model):
    groups = sorted(book)
    cells = sorted({key for group in groups for counts in
                    [book[group]["observed"]]+book[group]["generation"][model]
                    for key in counts["cells"]},
                   key=lambda key:tuple(map(int, key.split("_"))))
    values = np.zeros((len(groups), 4, len(cells)))
    for gi, group in enumerate(groups):
        row = book[group]
        observed = row["observed"]
        denominator = observed["all_pairs"]
        assert denominator > 0 and len(row["generation"][model]) == 19
        for ci, cell in enumerate(cells):
            n, y = observed["cells"].get(cell, [0, 0])
            values[gi, 0, ci], values[gi, 1, ci] = n/denominator, y/denominator
            generated = row["generation"][model]
            assert all(counts["all_pairs"] == denominator for counts in generated)
            values[gi, 2, ci] = fsum(counts["cells"].get(cell, [0, 0])[0] for counts in generated)/19/denominator
            values[gi, 3, ci] = fsum(counts["cells"].get(cell, [0, 0])[1] for counts in generated)/19/denominator
        assert abs(values[gi, 0].sum()-values[gi, 2].sum()) < 1e-12
        for width in {key.split("_")[0] for key in cells}:
            keep = [ci for ci, key in enumerate(cells) if key.split("_")[0] == width]
            assert abs(values[gi, 0, keep].sum()-values[gi, 2, keep].sum()) < 1e-12
    return groups, cells, values


def components(values, indices, audit=False, detailed=False, cells=None):
    if audit:
        totals = np.array([[fsum(float(values[i, channel, c]) for i in indices)/len(indices)
                            for c in range(values.shape[2])] for channel in range(4)])
    else:
        totals = np.mean(values[indices], axis=0)
    observed_n, observed_y, generated_n, generated_y = totals
    assert np.min(totals,initial=0.) >= 0 and np.max(observed_y-observed_n,initial=0.) < 1e-12
    assert np.max(generated_y-generated_n,initial=0.) < 1e-12
    supported = generated_n > 0
    rate = np.divide(generated_y, generated_n, out=np.zeros_like(generated_y), where=supported)
    low = fsum(observed_n*rate)
    missing = fsum(observed_n[~supported])
    high = low+missing
    observed, generated = fsum(observed_y), fsum(generated_y)
    result = dict(observed=observed, generated=generated, raw_gap=observed-generated,
                  counterfactual=[low, high], residual=[observed-high, observed-low],
                  mixture=[low-generated, high-generated], unidentified_mass=missing)
    assert abs(result["residual"][0]+result["mixture"][1]-result["raw_gap"]) < 1e-12
    assert abs(result["residual"][1]+result["mixture"][0]-result["raw_gap"]) < 1e-12
    if detailed:
        assert len(cells) == len(rate)
        result["cells"] = {key:dict(observed_opportunity=float(observed_n[c]),
            observed_near=float(observed_y[c]), generated_opportunity=float(generated_n[c]),
            generated_near=float(generated_y[c]), generated_conditional_rate=float(rate[c]) if supported[c] else None,
            counterfactual=[float(observed_n[c]*rate[c]),
                            float(observed_n[c]*rate[c]+(observed_n[c] if not supported[c] else 0.))])
            for c,key in enumerate(cells)}
    return result


def draw_indices(n, seed):
    rng = Random(seed)
    return [rng.choices(range(n), k=n) for _ in range(2000)]


def quantile(values, fraction):
    ordered = sorted(values)
    position = (len(ordered)-1)*fraction
    lower = int(position)
    upper = min(lower+1, len(ordered)-1)
    return ordered[lower]+(position-lower)*(ordered[upper]-ordered[lower])


def decision(point, deletions, interval):
    low, high = point["residual"]
    deletion_low = min(row["residual"][0] for row in deletions.values())
    deletion_high = max(row["residual"][1] for row in deletions.values())
    if min(low, deletion_low) > MARGIN+GUARD and interval[0] > GUARD:
        return "POSITIVE"
    if max(high, deletion_high) < -MARGIN-GUARD and interval[1] < -GUARD:
        return "NEGATIVE"
    if min(low, deletion_low, interval[0]) > -MARGIN+GUARD and max(high, deletion_high, interval[1]) < MARGIN-GUARD:
        return "EQUIVALENT"
    return "OPEN"


def infer(book, model, indices, audit=False, budget=lambda:None):
    groups, cells, values = arrays(book, model)
    support = dict(groups=len(groups), records=sum(row["observed"]["records"] for row in book.values()),
                   words=sum(row["observed"]["words"] for row in book.values()),
                   pairs=sum(row["observed"]["all_pairs"] for row in book.values()),
                   same_width_groups=sum(row["observed"]["same_width_pairs"] > 0 for row in book.values()),
                   observed_near_pairs=sum(row["observed"]["near_pairs"] for row in book.values()))
    support["passes"] = (support["groups"] >= 20 and support["records"] >= 200 and
                         support["same_width_groups"] >= 20 and support["observed_near_pairs"] >= 50)
    if not support["passes"]:
        return dict(status="UNASSESSABLE", support=support)
    point = components(values, list(range(len(groups))), audit, True, cells)
    deletions = {group:components(values, [i for i in range(len(groups)) if i != gi], audit)
                 for gi, group in enumerate(groups)}
    assert len(indices) == 2000 and all(len(row) == len(groups) and
                                       min(row) >= 0 and max(row) < len(groups) for row in indices)
    samples = []
    for draw, sampled in enumerate(indices):
        samples.append(components(values, sampled, audit)["residual"])
        if draw % 100 == 0:
            budget()
    if audit:
        interval = [quantile([row[0] for row in samples], .025),
                    quantile([row[1] for row in samples], .975)]
    else:
        interval = [float(np.quantile(np.array(samples)[:,0], .025)),
                    float(np.quantile(np.array(samples)[:,1], .975))]
    return dict(status=decision(point,deletions,interval), support=support, point=point,
                deletions=deletions, range=interval, group_order=groups, cells=cells,
                residual_samples=samples, margin=MARGIN, guard=GUARD)


def verdict(views):
    panels = [view["assessment"]["HURDLE_FRESH"]["status"] for view in views.values()]
    if len(panels) != 2 or "UNASSESSABLE" in panels:
        return "UNASSESSABLE_PAIR_COMPOSITION"
    if all(status == "POSITIVE" for status in panels):
        return "CLASS_WIDTH_COMPOSITION_INSUFFICIENT"
    if all(status == "EQUIVALENT" for status in panels):
        return "RESIDUAL_WITHIN_PRACTICAL_BAND"
    if all(status == "NEGATIVE" for status in panels):
        return "CLASS_WIDTH_COMPOSITION_OVERCORRECTS"
    return "OPEN_OR_MIXED_CLASS_WIDTH_STANDARDIZATION"
