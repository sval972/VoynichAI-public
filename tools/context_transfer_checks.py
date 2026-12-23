"""Known-answer controls for remote-context assignment."""

from collections import Counter
from dataclasses import replace
from fractions import Fraction
from math import fsum
from random import Random

from src.statistics import context_transfer as model


def key(word):
    return len(word), len(word), *model.marks(word)


def toy_site(anchor, target, group='g0', index=0):
    return model.Site(index, group+'r', group, 2, anchor, target, key(anchor), (2, 0, 2, 0, key(target)))


def qualify():
    assert model.remote('aaa', 'ddd') and model.remote('aaa', 'qqqqq')
    assert not any(model.remote('aaa', x) for x in ('aaa', 'aab', 'aaba', 'aa', 'qaaay'))
    assert model.remote('aab', 'baa')
    sites = list(model.sites(dict(source_index=1, page='g0r', group='g0'), ('aaa','zzz','ddd','eee'), key))
    assert [(s.target_index, s.cell[0]) for s in sites] == [(2,2), (3,3), (3,2)]
    assert sites[0].cell == (2, 0, 1, 0, key('ddd'))

    a, b = toy_site('aaa', 'ddd'), toy_site('bbb', 'eee', index=1)
    shifted_a, shifted_b = replace(a, target=b.target), replace(b, target=a.target)
    counts = Counter({('aaa', 'ddd'): 6, ('aaa', 'eee'): 2,
                      ('qaaa', 'ddd'): 2, ('qaaa', 'eee'): 2,
                      ('bbb', 'ddd'): 1, ('bbb', 'eee'): 7,
                      ('qbbb', 'ddd'): 1, ('qbbb', 'eee'): 2})
    donors = model.Donors(toy_site(*pair) for pair in counts.elements())
    values, matched, groups = model.assignment(donors, a, b)
    assert (matched, groups) == ((4,3), (1,1))
    assert values == model.assignment(donors, a, b, True)[0]
    swap = model.assignment(donors, shifted_a, shifted_b)[0]
    assert all(values[law]+swap[law] == 1 for law in model.LAWS)
    mass, n, _ = donors.matched(a.anchor, a.cell, ('ddd','eee','zzz'))
    assert n == 4 and all(sum(probs) == 1 for probs in mass.values())
    assert model.assignment(donors, replace(a,target='zzz'), replace(b,target='xxx')) is None
    unmatched = model.Donors([toy_site('aaa','ddd'), toy_site('qaaa','eee', 'g1')])
    assert set(model.assignment(unmatched, a, b)[0].values()) == {Fraction(1,2)}

    checks = {}
    for specific in (False, True):
        training = []
        rng = Random(157801 + specific)
        for g in range(60):
            for anchor in ('aaa', 'bbb', 'qaaa', 'qbbb'):
                d_preferred = model.interior(anchor) == 'aaa'
                if specific and anchor.startswith('q'):
                    d_preferred = not d_preferred
                probability = .8 if d_preferred else .2
                for _ in range(3):
                    training.append(toy_site(anchor, 'ddd' if rng.random() < probability else 'eee', f'g{g}'))
        donors = model.Donors(training)
        fit = model.assignment(donors, a, b)[0]
        assert fit == model.assignment(donors, a, b, True)[0]
        gains = {law: [] for law in model.LAWS}
        for _ in range(1200):
            target_a = 'ddd' if rng.random() < .8 else 'eee'
            target_b = 'ddd' if rng.random() < .2 else 'eee'
            if target_a != target_b:
                probabilities = fit if target_a == 'ddd' else {law: 1-p for law,p in fit.items()}
                for law, score in model.score(probabilities).items():
                    gains[law].append(score+1)
        means = {law: fsum(v)/len(v) for law, v in gains.items()}
        if specific:
            assert means['EXACT'] > .1 and means['TRANSFER'] < 0
        else:
            assert means['EXACT'] > .1 and means['TRANSFER'] > .1
            assert means['TRANSFER'] - means['EXACT'] > -.01
        checks['specific' if specific else 'invariant'] = dict(gains=means, swaps=len(gains['BASE']))
    # This donor signal is spelling proximity only and cannot enter a fit.
    donors = model.Donors(toy_site(x,y) for x,y in (('aaa','aab'), ('qaaa','qaab'), ('bbb','bbd'), ('qbbb','qbbd')))
    assert not donors.counts
    return dict(status='PASS', source_payload_reads=0, groups_and_donor_mass_matched=True,
                normalization_and_swap_symmetry=True, unknown_and_near_exclusions=True, known_answers=checks)
