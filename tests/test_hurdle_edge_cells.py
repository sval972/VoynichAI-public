from decimal import Decimal, localcontext
from itertools import product
from math import exp, log
from types import SimpleNamespace

import numpy as np

from src.statistics.factored_word_rows import FactoredPrior, FactoredWordRows, compile_stock
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory, MutationIndex, ReuseKernel
from src.statistics.return_hurdle import HurdleKernel
from src.statistics.hurdle_edge_cells import edge_exclusion_log_mass, hurdle_cell_log_mass
from src.statistics.stopped_word_stock import word_log_probability


def test_actual_hurdle_cells_by_exhaustive_complete_word_sums():
    alphabet = ('a', 'b', ' ')
    texts = ['aab aba baa ab ', 'bbb bab abb ba ']
    stock = frozenset(w for text in texts for w in text.split())
    prior = FactoredPrior(texts, alphabet)
    for row_type in (FactoredWordRows, CounterWordRows):
        rows, memory = row_type(prior), Memory()
        for history in ([], ['aa', 'aab', 'bb', 'aba']):
            for word in history:
                rows.observe_word(word); memory.observe(word, True)
            for width in range(1, 7):
                fresh = FactoredVocabularyKernel(rows, compile_stock(stock, alphabet), width)
                kernel = ReuseKernel(fresh, memory, MutationIndex(stock, alphabet), include_substitutions=False)
                law = HurdleKernel(kernel, .4, (.7, -.3), (.5, .25, .25))
                words = [''.join(x) for x in product('ab', repeat=width)]
                masses = {w: exp(law.log_probability(w)) for w in words}
                assert abs(sum(masses.values())-1.) < 1e-12
                def cell(w):
                    u = int(w not in stock)
                    return w[0], w[-1], u, w in law.parts(u)[0]
                for w in words:
                    exact = sum(p for v, p in masses.items() if cell(v) == cell(w))
                    assert abs(exp(hurdle_cell_log_mass(law, w))-exact) < 1e-12
                for first, last in product('ab', repeat=2):
                    excluded = set(words[::3])
                    actual = edge_exclusion_log_mass(rows, width, first, last, excluded)-fresh.normalizer
                    expected = sum(exp(word_log_probability(rows, w, fresh.normalizer)) for w in words
                                   if w[0] == first and w[-1] == last and w not in excluded)
                    assert abs(exp(actual)-expected) < 1e-12


def test_positive_complement_width512_when_subtraction_loses_mass():
    p = np.empty((4, 4, 3))
    p[:] = (1-1e-6, 1e-100, 1e-6)
    rows = SimpleNamespace(p=p, glyphs=2, a=3, b=3, space=2,
                           law=SimpleNamespace(index={'a': 0, 'b': 1, ' ': 2}))
    width = 512
    value = edge_exclusion_log_mass(rows, width, 'a', 'a', {'a'*width})
    with localcontext() as context:
        context.prec = 180
        a, b, stop = (Decimal.from_float(float(x)) for x in p[0, 0])
        exact = a*a*stop*((a+b)**(width-2)-a**(width-2))
        expected = float(exact.ln())
    assert abs(value-expected) < 1e-10
    assert exp(value) > 0
    # Ordinary total-minus-known subtraction cannot identify this complement.
    assert float(a*a*stop*(a+b)**(width-2)) == float(a*a*stop*a**(width-2))
