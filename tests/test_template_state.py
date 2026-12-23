"""Exact finite controls for template persistence and preserved event cells."""
from fractions import Fraction as F
from itertools import product
from random import Random

import numpy as np

from src.statistics.template_state import expert_densities, fit_templates, TemplateState, draw_preserving_cell


def rational_oracle(baseline, family, cell, alpha):
    # Enumerate the actual baseline-cell draw, family replacement and fallback.
    out = {w: F(0) for w in baseline}
    for provisional, probability in baseline.items():
        choices = {w: p for w, p in family.items() if cell(w) == cell(provisional)}
        total = sum(choices.values(), F(0))
        if not total:
            out[provisional] += probability
        else:
            out[provisional] += probability*(1-alpha)
            for w, p in choices.items():
                out[w] += probability*alpha*p/total
    return out


def test_internal_wedges_and_unseen_combinations():
    families, weights = fit_templates({'xaaaz': 2, 'xabaz': 1, 'xbaaz': 3, 'xaabz': 1})
    assert len(families) == 3 and abs(weights.sum()-1.) < 1e-12
    assert any('xbbaz' in f['law'] for f in families)
    assert sum('xaaaz' in f['law'] for f in families) == 3
    assert all(min(f['positions']) > 0 and max(f['positions']) < f['width']-1 for f in families)
    assert fit_templates({'x'+'a'*510+'z': 1})[0] == []


def test_exact_cells_classes_returns_edges_and_empty_family_cells():
    words = [''.join(t) for t in product('xy', 'ab', 'ab', 'ab', 'zt')]
    baseline = {w: F(i+1, sum(range(1, len(words)+1))) for i, w in enumerate(words)}
    family = {'xaaaz': F(1, 4), 'xabaz': F(1, 4), 'xbaaz': F(1, 4), 'xbbaz': F(1, 4)}
    stock = {'xaaaz', 'xabaz', 'ybbbt'}
    selected = ['xaaaz', 'xbbaz', 'yaaat', 'ybbbt']
    for flags in product((False, True), repeat=4):
        seen = {w for w, flag in zip(selected, flags) if flag}
        def cell(w):
            return len(w), w[0], w[-1], w in stock, w in seen
        for alpha in (F(1, 5), F(3, 5)):
            oracle = rational_oracle(baseline, family, cell, alpha)
            order, matrix = expert_densities({w: float(p) for w, p in baseline.items()},
                                             [{w: float(p) for w, p in family.items()}], cell, float(alpha))
            assert sum(oracle.values()) == 1
            assert np.max(abs(matrix[0]-[float(oracle[w]) for w in order])) < 1e-14
            for c in {cell(w) for w in words}:
                assert sum(oracle[w] for w in words if cell(w) == c) == sum(baseline[w] for w in words if cell(w) == c)


def test_same_initial_marginal_and_exact_latent_sequence_sum():
    baseline = {'xaaaz': .1, 'xabaz': .2, 'xbaaz': .3, 'xbbaz': .4}
    families = [{'xaaaz': .5, 'xabaz': .5}, {'xbaaz': .5, 'xbbaz': .5}]
    order, matrix = expert_densities(baseline, families, lambda w: 'onecell', .6)
    prior = np.array([.4, .6])
    probabilities = []
    for sequence in product(range(4), repeat=4):
        state, value = TemplateState(prior), 1.
        for index in sequence:
            value *= state.predict(matrix)[index]
            state.observe(matrix, index)
        independent = sum(prior[f]*np.prod([matrix[f, i] for i in sequence]) for f in range(2))
        assert abs(value-independent) < 1e-14
        probabilities.append(value)
    assert abs(sum(probabilities)-1.) < 1e-12


def test_missing_family_cannot_create_persistence_effect():
    baseline = {'a': .1, 'b': .2, 'c': .3, 'd': .4}
    order, matrix = expert_densities(baseline, [dict(baseline), dict(baseline)], lambda w: w in 'ab', .7)
    state = TemplateState([.3, .7])
    for index in (0, 3, 1, 1, 2):
        assert np.max(abs(state.predict(matrix)-[baseline[w] for w in order])) < 1e-15
        state.observe(matrix, index)
    state.reset()
    assert np.max(abs(state.weights-state.prior)) < 1e-15


def test_generated_cell_is_exactly_baseline_selected_without_target_edges():
    baseline = {'xaaz': .1, 'xabz': .2, 'ybaz': .3, 'ybbz': .4}
    family = {'xaaz': .5, 'xabz': .5}
    state = TemplateState([1.])
    def cell(w):
        return w[0], w[-1], w == 'xabz'
    for seed in range(200):
        control = Random(seed).choices(sorted(baseline), weights=[baseline[w] for w in sorted(baseline)], k=1)[0]
        generated = draw_preserving_cell(baseline, [family], state, cell, .8, Random(seed))
        assert cell(generated) == cell(control)
