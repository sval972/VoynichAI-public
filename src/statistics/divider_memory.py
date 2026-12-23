"""Finite trace certificates for deterministic readers of text without spaces."""
from collections import Counter, defaultdict
from itertools import combinations, groupby, pairwise

from src.statistics import unanchored_reading_code as reading
from src.statistics.corroborated_clock_intervals import word_positions

LOOKAHEAD = 2
HORIZON = 8


def corroborated(books, folds, audit):
    fg = books["FG_FSG"]
    codes = {}
    placements = {}
    for view in reading.VIEWS:
        other = books[view]
        shared = sorted(fg.keys() & other.keys())
        for fold in range(5):
            aligned = defaultdict(Counter)
            for key in shared:
                if folds[key[0]] != fold and len(fg[key]) == len(other[key]):
                    for word, target in zip(fg[key], other[key]):
                        aligned[word][target] += 1
            weights, _ = reading.candidates(aligned, audit)
            code = {s: reading.best(table) for s, table in weights.items()}
            codes[view, fold] = code
            for key in shared:
                if folds[key[0]] == fold:
                    placements[view, key] = word_positions(fg[key], other[key], code, audit)

    spans = {}
    for key in sorted(set(fg).intersection(*(books[v] for v in reading.VIEWS))):
        positions = [placements[v, key] for v in reading.VIEWS]
        mappings = [codes[v, folds[key[0]]] for v in reading.VIEWS]
        ranks = [i for i, word in enumerate(fg[key])
                 if all(i in p for p in positions) and all(m[c] for m in mappings for c in word)]
        for _, indices in groupby(enumerate(ranks), lambda item: item[1] - item[0]):
            run = [i for _, i in indices]
            for v, p, mapping in zip(reading.VIEWS, positions, mappings):
                assert all(p[b] == p[a] + 1 for a, b in pairwise(run))
                assert all("".join(mapping[c] for c in fg[key][i]) == books[v][key][p[i]]
                           for i in run)
            spans[(*key, run[0])] = [[(c, *(m[c] for m in mappings)) for c in fg[key][i]]
                                      for i in run]
    return spans


def trace_table(spans, reverse):
    traces = []
    for location, words in sorted(spans.items()):
        symbols = [c for w in words for c in w]
        cuts = [int(i == len(w) - 1) for w in words for i in range(len(w))][:-1]
        if reverse:
            symbols.reverse()
            cuts.reverse()
        observations = [tuple(symbols[i:i + LOOKAHEAD + 1]) for i in range(len(symbols) - LOOKAHEAD)]
        traces.append((location, observations, cuts[:len(observations)]))
    return traces


def certificate(table, starts, depth=0):
    """Different next observations can coexist in one state. Opposite outputs cannot."""
    if not starts:
        return []
    branches = defaultdict(lambda: defaultdict(list))
    if depth < HORIZON and len(starts) > 1:
        for row, start in starts:
            _, observations, cuts = table[row]
            index = start + depth
            if index < len(observations):
                branches[observations[index]][cuts[index]].append((row, start))
    winner = [starts[0]]
    for replies in branches.values():
        chosen = [point for items in replies.values()
                  for point in certificate(table, items, depth + 1)]
        if len(chosen) > len(winner):
            winner = chosen
    return winner


def incompatible(table, a, b):
    _, sa, ba = table[a[0]]
    _, sb, bb = table[b[0]]
    for k in range(min(HORIZON, len(sa) - a[1], len(sb) - b[1])):
        if sa[a[1]+k] != sb[b[1]+k]:
            return False
        if ba[a[1]+k] != bb[b[1]+k]:
            return True
    return False


def measure(table, starts, audit):
    points = certificate(table, starts)
    if audit:
        assert all(incompatible(table, a, b) for a, b in combinations(points, 2))
    counts = defaultdict(lambda: [0, 0])
    for row, start in starts:
        _, observations, cuts = table[row]
        counts[observations[start]][cuts[start]] += 1
    return dict(states=len(points), sites=len(starts), cuts=sum(v[1] for v in counts.values()),
                errors=sum(min(v) for v in counts.values()),
                witnesses=[[table[r][0], i, table[r][1][i:i+HORIZON], table[r][2][i:i+HORIZON]]
                           for r, i in points])


def evaluate(spans, reverse, audit):
    table = trace_table(spans, reverse)
    grouped = defaultdict(list)
    for row, (location, observations, _) in enumerate(table):
        grouped[location[0]].extend((row, i) for i in range(len(observations)))
    groups = {g: measure(table, points, audit) for g, points in grouped.items()}
    pooled = measure(table, [p for points in grouped.values() for p in points], audit)
    return dict(groups=groups, pooled=pooled)
