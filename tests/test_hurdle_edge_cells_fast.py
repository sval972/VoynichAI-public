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
from src.statistics.hurdle_edge_cells_fast import fast_hurdle_cell_log_mass, raw_edge_complement, edge_total


def test_fast_cells_both_directions_against_complete_probability_sums():
    alphabet = ('a', 'b', ' ')
    texts = ['aab aba baa ab ', 'bbb bab abb ba ']
    stock = frozenset(w for t in texts for w in t.split())
    prior = FactoredPrior(texts, alphabet)
    for row_type in (FactoredWordRows, CounterWordRows):
        rows, memory = row_type(prior), Memory()
        for word in ('aa', 'aab', 'bb', 'aba'):
            rows.observe_word(word);memory.observe(word, True)
        for width in range(1, 8):
            fresh = FactoredVocabularyKernel(rows, compile_stock(stock, alphabet), width)
            kernel = ReuseKernel(fresh, memory, MutationIndex(stock, alphabet), include_substitutions=False)
            law = HurdleKernel(kernel, .4, (.7, -.3), (.5, .25, .25))
            words = [''.join(x) for x in product('ab', repeat=width)]
            masses = {w:exp(law.log_probability(w)) for w in words}
            def cell(w):
                u = int(w not in stock)
                return w[0], w[-1], u, w in law.parts(u)[0]
            for word in words:
                expected = sum(p for w, p in masses.items() if cell(w) == cell(word))
                for audit in (False, True):
                    result = fast_hurdle_cell_log_mass(law, word, audit)
                    assert abs(exp(result)-expected) < 1e-12
                    assert abs(result-hurdle_cell_log_mass(law, word)) < 2e-11


def test_fast_path_retains_positive_complement_fallback_at_width512():
    p = np.empty((4, 4, 3));p[:] = (1-1e-6, 1e-100, 1e-6)
    rows = SimpleNamespace(p=p,glyphs=2,a=3,b=3,space=2,
                           law=SimpleNamespace(index={'a':0,'b':1,' ':2}))
    word = 'a'*512
    fresh = SimpleNamespace(rows=rows,width=512,group={'words':[word]},
                            known_logs=np.array([512*log(p[0,0,0])+log(p[0,0,2])]))
    expected = edge_exclusion_log_mass(rows,512,'a','a',{word})
    for audit in (False,True):
        counters = {}
        actual = raw_edge_complement(fresh,'a','a',audit=audit,counters=counters)
        assert abs(actual-expected) < 1e-10
        assert counters['positive_complement_fallback'] == 1


def test_scaled_edge_underflow_uses_log_fallback_instead_of_zero():
    p=np.full((4,4,3),1/3)
    p[3,0,:]=(1e-310,2/3,1/3)
    p[0,0,:]=(1/3,2/3,1e-310)
    rows=SimpleNamespace(p=p,glyphs=2,a=3,b=3,space=2,
                         law=SimpleNamespace(index={'a':0,'b':1,' ':2}))
    counters={}
    expected=edge_exclusion_log_mass(rows,2,'a','a',())
    actual=edge_total(rows,2,'a','a',counters=counters)
    assert np.isfinite(actual) and abs(actual-expected) < 1e-11
    assert counters['scaled_underflow_fallback'] == 1
    assert abs(edge_total(rows,2,'a','a',audit=True)-expected) < 1e-11
