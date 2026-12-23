"""Invented known answers for the hidden split comparison."""

from fractions import Fraction
from itertools import product
from math import exp, fsum, log
from random import Random

from src.statistics import linked_halves as model, scaffold_reuse as baseline


ALPHABET = tuple('abcdq')
COUNTS = {'ac': 3, 'bd': 1, 'qc': 2, 'qd': 1}


def key(word):
    return len(word), len(word), *baseline.marks(word)


class UniformComponent:
    initial = {'q': .2}

    def word_log(self, word):
        assert word in ALPHABET
        return log(.2)


class UniformStock:
    components = UniformComponent(), UniformComponent()
    prior = (log(.5), log(.5))
    q_rates = ({(0, -1): .2, (1, 0): .2, (2, 0): .2},) * 2

    def factor(self, z, role, previous_y, q):
        assert self.q_rates[z][role, previous_y] == .2
        return 1.


def uniform_draw(component, q, rng):
    return 'q' if q else rng.choice(ALPHABET[:-1])


def exact_mass(words, law):
    if len(words) <= 1:
        return Fraction(1, 5)**len(words)
    rate = Fraction(1, 5)
    joint = {
        ('q', 'c'): Fraction(2, 15), ('q', 'd'): Fraction(1, 15),
    }
    if law == 'LINK':
        joint.update({('a', 'c'): Fraction(3, 5), ('b', 'd'): Fraction(1, 5)})
    else:
        joint.update({('a', 'c'): Fraction(9, 20), ('a', 'd'): Fraction(3, 20),
                      ('b', 'c'): Fraction(3, 20), ('b', 'd'): Fraction(1, 20)})
    return ((1-rate)*Fraction(1, 5)*exact_mass(words[1:], law)
            + rate*joint.get(words[:2], 0)*exact_mass(words[2:], law))


def qualify():
    catalogue = model.Catalogue(COUNTS, key)
    assert catalogue.admitted and catalogue.distinguishes('a', 'c')
    assert catalogue.probabilities('a', 'd') == (.75, 0., .1875)
    for cell in catalogue.cells.values():
        for a, count in cell.left.items():
            assert sum(Fraction(count*n, cell.total) for n in cell.right.values()) == count
        for b, count in cell.right.items():
            assert sum(Fraction(count*n, cell.total) for n in cell.left.values()) == count
    assert not model.Catalogue({'ac': 3}, key).admitted
    partial = model.Catalogue({'ac': 3, 'qc': 1, 'bd': 1}, lambda w: None if w == 'b' else key(w))
    assert partial.admitted and partial.skipped_mass_integer == 1
    neutral = model.Emissions((0., 0.), (0.,), (0.,), (0.,))
    assert all(model.fit_rate([neutral], audit)[0] == 0 for audit in (False, True))
    stock = UniformStock()
    catalogues = catalogue, catalogue

    def emission(words):
        return model.line_emissions(words, stock, catalogues, stock.prior)[0]

    prefix_count = 0
    for law in ('LINK', 'UNLINK'):
        complete = {w: exact_mass(w, law) for w in product(ALPHABET, repeat=3)}
        assert sum(complete.values()) == 1
        for words in complete:
            emissions = emission(words)
            for audit in (False, True):
                for j, value in enumerate(model.prefixes(emissions, law, .2, audit)):
                    expected = sum(p for w, p in complete.items() if w[:j] == words[:j])
                    assert abs(exp(value) - float(expected)) < 1e-14
                    prefix_count += 1

    fitted = {}
    for law in ('LINK', 'UNLINK'):
        rival = 'UNLINK' if law == 'LINK' else 'LINK'
        rng = Random(157701 if law == 'LINK' else 157702)
        lines = [model.sample_line(7+i%4, stock, catalogues, stock.prior, law, .4,
                                   rng, uniform_draw)[0] for i in range(1_200)]
        training, test = [list(map(emission, rows)) for rows in (lines[:600], lines[600:])]
        rate, _ = model.fit_rate(training)
        assert rate == model.fit_rate(training, True)[0] and rate > 0
        gains = {}
        for comparison in ('BASE', rival):
            gains[comparison] = fsum(model.prefixes(row, law, rate, complete_only=True)
                                     - model.prefixes(row, comparison, rate, complete_only=True)
                                     for row in test) / (log(2)*sum(len(row.single) for row in test))
            assert gains[comparison] > .01
        # A page-wide constant word population has exact cross-line recurrence 1.
        # The fitted short-memory emission laws give a very different collision rate.
        first = [row[0] for row in lines[600:]]
        matches = sum(a == b for a, b in zip(first[::2], first[1::2], strict=True))
        assert matches < .5 * len(first[::2])
        fitted[law] = dict(rate=rate, test_words=sum(len(row.single) for row in test),
                           gains_bits_per_word=gains, page_collision=matches/len(first[::2]))
    return dict(status='PASS', prefix_comparisons=prefix_count, exact_cell_margins=True,
                zero_rate_tie=True, missing_q_refused=True, skipped_mass_retained=True,
                matched_scaffold_truth_and_rival=fitted, source_payload_reads=0)
