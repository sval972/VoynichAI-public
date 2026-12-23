"""Known-answer controls for the new scaffold-preserving forecast package."""

from collections import Counter
from itertools import product
from math import exp, fsum, log
from pathlib import Path
from random import Random
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import scaffold_reuse as model


class FiniteWordLaw:
    def __init__(self, weights):
        total = sum(weights.values())
        self.probabilities = {word: count / total for word, count in weights.items()}
        self.initial = {'q': fsum(p for w, p in self.probabilities.items() if w.startswith('q'))}

    def word_log(self, word):
        return log(self.probabilities[word])


def draw_finite(component, q, rng):
    words = [word for word in component.probabilities if model.marks(word)[0] == q]
    weights = [component.probabilities[word] for word in words]
    return words[model.choose_index(weights, rng.random())]


def fixture():
    bodies = ('ab', 'ad', 'ef', 'eg', 'op', 'ot')
    words = tuple(left + body + right for body, left, right in product(bodies, ('', 'q'), ('', 'y')))
    def key(word):
        return (len(word), len(word) - int(word.startswith('qe')), *model.marks(word))
    # The first three interiors share both length conventions. The other ones
    # exercise a grouped-length distinction and keep open-stock probability.
    components = tuple(FiniteWordLaw({w: 1 + ((i + z * 3) % 7) for i, w in enumerate(words)})
                       for z in (0, 1))
    rates = tuple({(role, y): (3 + z + role + (y == 1)) / 10
                   for role, y in ((0, -1), (1, 0), (1, 1), (2, 0), (2, 1))}
                  for z in (0, 1))
    stock = model.Stock(words[:12], key, components, rates, (.48, .52))
    return words, stock


def exact_cells(words, stock):
    checked = 0
    for prefix in ((), ('ab',), ('qady', 'qady', 'ef'), ('ot', 'qot', 'oty')):
        state = model.Line(stock)
        posterior = stock.prior
        for i, word in enumerate(prefix):
            role = model.position(i, 8)
            _, _, posterior, _ = model.event(state, word, role, posterior)
            state.observe(word)
        role = model.position(len(prefix), 8)
        cells = {}
        for word in words:
            base, ratios, updated, _ = model.event(state, word, role, posterior)
            independent = model.event(state, word, role, posterior, audit=True)
            assert abs(base - independent[0]) < 1e-13
            assert all(abs(a-b) < 1e-12 for a, b in zip(ratios, independent[1], strict=True))
            assert abs(fsum(map(exp, updated)) - 1) < 1e-13
            cell = cells.setdefault(stock.key(word), [[], [], []])
            for values, probability in zip(cell, (base, base * ratios[0], base * ratios[1]), strict=True):
                values.append(probability)
            if not state.contains(word):
                assert ratios == (1., 1.)
            checked += 1
        assert abs(fsum(fsum(v[0]) for v in cells.values()) - 1) < 1e-12
        for cell in cells.values():
            assert max(map(fsum, cell)) - min(map(fsum, cell)) < 1e-12
    assert model.decorations('qy') == ('qy',)
    assert all(model.interior(w) == model.interior('qqady') for w in model.decorations('qqady'))
    return checked


def simulate(stock, law, seed, groups, lines_per_group, missing=False):
    rng = Random(seed)
    rows = []
    for group in range(groups):
        for first in range(0, lines_per_group, 3):
            posterior = stock.prior
            body = rng.choice(('ab', 'ad', 'ot'))
            for _ in range(min(3, lines_per_group - first)):
                state = model.Line(stock)
                words = []
                for i in range(8):
                    role = model.position(i, 8)
                    if missing:
                        # Missing family ties every interior on a page. A fit
                        # that only remembers words on its line cannot reproduce it.
                        word = ('q' if rng.random() < .4 else '') + body + ('y' if rng.random() < .3 else '')
                        state.observe(word)
                    else:
                        word, posterior = model.sample(state, role, posterior, law, .7, rng, draw_finite)
                    words.append(word)
                rows.append((group, first, words))
    return rows


def score(stock, rows, audit):
    previous_page = None
    scored = []
    for group, page, words in rows:
        if (group, page) != previous_page:
            posterior = stock.prior
            previous_page = group, page
        state = model.Line(stock)
        for i, word in enumerate(words):
            _, ratios, posterior, informative = model.event(state, word, model.position(i, len(words)), posterior, audit)
            scored.append((group, word, ratios, informative))
            state.observe(word)
    return scored


def predictive_control(stock, law, seed):
    training = score(stock, simulate(stock, law, seed, 10, 15), False)
    strengths = [model.strength_fit([row[2][i] for row in training]) for i in range(2)]
    rows = simulate(stock, law, seed + 1, 30, 21)
    primary = score(stock, rows, False)
    audit = score(stock, rows, True)
    for a, b in zip(primary, audit, strict=True):
        assert (a[0], a[1], a[3]) == (b[0], b[1], b[3])
        assert all(abs(x-y) < 1e-10 for x, y in zip(a[2], b[2], strict=True))
    means = {}
    for label, selected in [('all', primary), ('unfamiliar', [r for r in primary if r[1] not in stock.vocabulary])]:
        means[label] = [fsum(model.log_gain(row[2][i], strengths[i]) for row in selected) / (len(selected)*log(2))
                        for i in range(2)]
    true = model.LAWS.index(law) - 1
    assert means['all'][true] > max(0., means['all'][1-true]) + .01
    assert means['unfamiliar'][true] > -.01
    return dict(truth=law, fit_tokens=len(training), target_tokens=len(primary), strengths=strengths,
                word_and_core_gains=means, transferable_events=sum(r[3] for r in primary))


def cross_line_collision(rows):
    previous = {}
    numerator = denominator = 0
    for group, page, words in rows:
        counts = previous.setdefault((group, page), Counter())
        numerator += sum(counts[word] for word in words)
        denominator += counts.total() * len(words)
        counts.update(words)
    return 1000 * numerator / denominator


def qualify():
    words, stock = fixture()
    checked = exact_cells(words, stock)
    word = predictive_control(stock, 'WORD', 57001)
    core = predictive_control(stock, 'CORE', 57002)
    unknown = cross_line_collision(simulate(stock, 'BASE', 57003, 30, 21, missing=True))
    peers = [cross_line_collision(simulate(stock, law, 57004 + i, 30, 21))
             for i, law in enumerate(model.LAWS)]
    assert unknown > max(peers) + 20
    return dict(status='PASS', source_payload_reads=0, exact_scaffold_cells=checked,
                same_scaffold_mass_and_open_support=True, known_answers=[word, core],
                missing_family_cross_line_per1000=unknown, fitted_law_controls_per1000=peers,
                missing_family_refused_by_page_diagnostic=True)


if __name__ == '__main__':
    print(json.dumps(qualify(), indent=2))
