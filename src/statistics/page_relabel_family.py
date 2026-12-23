"""Conditional one-edit evidence with exact page repetition geometry fixed."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb

from src.statistics.edit_seed_components import edges


def roles(words):
    return ('FIRST', *('BODY' for _ in words[1:-1]), 'LAST')


def shape(word, units):
    return len(word), len(units), word.startswith('q'), word.endswith('y')


def prepare(tails, units, audit, budget):
    vocabulary = sorted({word for words in tails for word in words})
    names = {word: i for i, word in enumerate(vocabulary)}
    role_counts = defaultdict(Counter)
    frequencies = [Counter(), Counter()]
    totals = [0, 0]
    for words in tails:
        for word, role in zip(words, roles(words), strict=True):
            role_counts[word][role] += 1
        indices = [names[w] for w in words]
        pairs = ((i, j) for j in range(1, len(words)) for i in range(j)) if audit else combinations(range(len(words)), 2)
        for i, j in pairs:
            adjacent = int(j == i + 1)
            totals[adjacent] += 1
            a, b = sorted((indices[i], indices[j]))
            if a != b:
                frequencies[adjacent][a, b] += 1
    buckets = defaultdict(list)
    for w in vocabulary:
        key = shape(w, units[w]) + tuple(role_counts[w][r] for r in ('FIRST', 'BODY', 'LAST'))
        buckets[key].append(names[w])
    cells = [tuple(buckets[key]) for key in sorted(buckets)]
    cell_of = {w: i for i, cell in enumerate(cells) for w in cell}

    literal = {w: tuple(w) for w in vocabulary}
    grouped = {w: units[w] for w in vocabulary}
    near = {(names[a], names[b]) for a,b in edges(literal, audit, budget) & edges(grouped, audit, budget)
            if grouped[a] != grouped[b]}
    edge_counts = Counter(tuple(sorted((cell_of[a], cell_of[b]))) for a,b in near)
    means, movable, original = [], [], []
    for table in frequencies:
        support = 0
        expectation = Fraction()
        actual = sum(n for pair,n in table.items() if pair in near)
        for (a,b), n in table.items():
            x,y = sorted((cell_of[a], cell_of[b]))
            universe = comb(len(cells[x]), 2) if x == y else len(cells[x])*len(cells[y])
            matched = edge_counts[x,y]
            assert 0 <= matched <= universe
            expectation += Fraction(n*matched, universe)
            if 0 < matched < universe:
                support += n
        means.append(expectation)
        movable.append(support)
        original.append(actual)
    return dict(vocabulary=vocabulary, cells=cells, near=near, frequencies=frequencies, totals=totals,
                means=means, movable=movable, original=original)


def draw(page, rng, audit=False):
    mapping = list(range(len(page['vocabulary'])))
    for cell in page['cells']:
        if len(cell) > 1:
            replacement = list(cell)
            rng.shuffle(replacement)
            for source, target in zip(cell, replacement, strict=True):
                mapping[source] = target
    return mapping, assigned_counts(page, mapping, audit)


def assigned_counts(page, mapping, audit=False):
    near = page['near']
    scores = []
    for table in page['frequencies']:
        if audit:
            score = 0
            for (a,b), n in table.items():
                x,y = mapping[a], mapping[b]
                if (min(x,y), max(x,y)) in near:
                    score += n
        else:
            score = sum(n for (a,b), n in table.items()
                        if tuple(sorted((mapping[a], mapping[b]))) in near)
        scores.append(score)
    return scores
