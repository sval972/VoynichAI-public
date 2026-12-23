"""Source-free finite oracle for cell-preserving latent template identity laws.

This is a finite qualification implementation, not a native-corpus adapter.
"""
from collections import defaultdict
from itertools import combinations, product
from math import fsum

import numpy as np


def fit_templates(word_weights):
    """Discover two-internal-site families from witnessed one-edit wedges.

    Avoid enumerating every pair of positions of an isolated long word.
    Each fitting word divides its prior contribution across retained families.
    Position marginals retain the supplied positive fitting weights.
    """
    assert word_weights and all(w and mass > 0 for w, mass in word_weights.items())
    signatures = defaultdict(list)
    for word in sorted(word_weights):
        for position in range(1, len(word)-1):
            signatures[(len(word), position, word[:position], word[position+1:])].append(word)
    sites = defaultdict(set)
    for (_, position, _, _), words in signatures.items():
        if len(words) >= 2:
            for word in words:
                sites[word].add(position)
    candidates = set()
    for word, positions in sites.items():
        for i, j in combinations(sorted(positions), 2):
            candidates.add((len(word), i, j, word[:i], word[i+1:j], word[j+1:]))
    families, membership = [], defaultdict(list)
    for width, i, j, head, middle, tail in sorted(candidates):
        words = [w for w in word_weights if len(w) == width and
                 (w[:i], w[i+1:j], w[j+1:]) == (head, middle, tail)]
        rows, columns = defaultdict(set), defaultdict(set)
        for w in words:
            rows[w[i]].add(w[j]); columns[w[j]].add(w[i])
        assert any(len(rows[w[i]]) >= 2 and len(columns[w[j]]) >= 2 for w in words)
        left, right = defaultdict(float), defaultdict(float)
        for w in words:
            left[w[i]] += float(word_weights[w]); right[w[j]] += float(word_weights[w])
        total = fsum(word_weights[w] for w in words)
        law = {head+a+middle+b+tail: left[a]*right[b]/total**2
               for a, b in product(sorted(left), sorted(right))}
        assert abs(fsum(law.values())-1.) < 1e-12
        index = len(families)
        families.append(dict(width=width, positions=(i, j), law=law, fitting_words=sorted(words)))
        for w in words:
            membership[w].append(index)
    weights = np.zeros(len(families))
    for w, indices in membership.items():
        for index in indices:
            weights[index] += float(word_weights[w])/len(indices)
    if len(weights):
        weights /= weights.sum()
    return families, weights


def expert_densities(baseline, families, cell, alpha):
    """Every expert pays the same baseline cell mass, with empty-cell fallback."""
    assert 0 < alpha < 1 and baseline
    words = tuple(sorted(baseline))
    assert all(baseline[w] > 0 for w in words) and abs(fsum(baseline.values())-1.) < 1e-12
    assert families and all(set(f) <= set(words) and abs(fsum(f.values())-1.) < 1e-12 for f in families)
    cells = {w: cell(w) for w in words}
    baseline_cells = defaultdict(float)
    for w in words:
        baseline_cells[cells[w]] += baseline[w]
    matrix = np.empty((len(families), len(words)))
    for fi, family in enumerate(families):
        family_cells = defaultdict(float)
        for w, probability in family.items():
            family_cells[cells[w]] += probability
        for wi, w in enumerate(words):
            c = cells[w]
            if family_cells[c]:
                matrix[fi, wi] = ((1-alpha)*baseline[w] +
                    alpha*baseline_cells[c]*family.get(w, 0.)/family_cells[c])
            else:
                matrix[fi, wi] = baseline[w]
    assert np.max(abs(matrix.sum(axis=1)-1.)) < 1e-12
    return words, matrix


class TemplateState:
    def __init__(self, weights):
        prior = np.asarray(weights, dtype=float)
        assert prior.ndim == 1 and len(prior) and np.all(prior > 0)
        self.prior = prior/prior.sum()
        self.weights = self.prior.copy()

    def reset(self):
        self.weights = self.prior.copy()

    def predict(self, matrix):
        probabilities = self.weights @ matrix
        assert np.all(probabilities > 0) and abs(probabilities.sum()-1.) < 1e-12
        return probabilities

    def observe(self, matrix, index):
        updated = self.weights*matrix[:, index]
        assert updated.sum() > 0
        self.weights = updated/updated.sum()


def draw_preserving_cell(baseline, families, state, cell, alpha, rng):
    """Select the cell by a baseline draw; replace only its conditional identity."""
    words = sorted(baseline)
    provisional = rng.choices(words, weights=[baseline[w] for w in words], k=1)[0]
    family = families[rng.choices(range(len(families)), weights=state.weights, k=1)[0]]
    choices = [w for w in family if cell(w) == cell(provisional)]
    if choices and rng.random() < alpha:
        return rng.choices(sorted(choices), weights=[family[w] for w in sorted(choices)], k=1)[0]
    return provisional
