from collections import Counter
from itertools import product
from math import exp, log
from random import Random
from types import SimpleNamespace

import numpy as np
import pytest

from src.statistics.template_state import fit_templates, expert_densities
from src.statistics.template_identity import (TemplateIndex, ConstructionBudget, ConstructionLimit,
    LogTemplateState, TemplateIdentityLaw, prior_proposal_log_mass, fit_alpha, variable_opportunity)
from src.statistics.factored_word_rows import FactoredPrior, FactoredWordRows, compile_stock
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory, MutationIndex, ReuseKernel
from src.statistics.return_hurdle import HurdleKernel


def test_integer_fitter_both_discoveries_match_literal_finite_prototype():
    words=['x'+''.join(x)+'z' for x in product('ab',repeat=3)]
    for flags in product((False,True),repeat=8):
        counts={w:1+i%3 for i,(w,yes) in enumerate(zip(words,flags)) if yes}
        if not counts:continue
        families,prior=fit_templates(counts)
        for audit in (False,True):
            index=TemplateIndex(counts,audit)
            assert len(index.families)==len(families)
            assert np.max(abs(index.prior-prior),initial=0.) < 1e-12
            for actual,expected in zip(index.families,families):
                assert actual['fitting_words']==expected['fitting_words']
                assert set(actual['numerators'])==set(expected['law'])
                assert max(abs(n/actual['denominator']-expected['law'][w]) for w,n in actual['numerators'].items())<1e-12
    assert not TemplateIndex({'x'+'a'*510+'z':1}).families
    assert not TemplateIndex({'x'+'a'*510+'z':1},True).families


def test_guard_refuses_whole_family_without_trimming():
    budget=ConstructionBudget();budget.LIMITS=dict(budget.LIMITS,assignments=3)
    with pytest.raises(ConstructionLimit):TemplateIndex({'xaaaz':1,'xabaz':1,'xbaaz':1},budget=budget)


def actual_fixture():
    counts=Counter({'aaaab':2,'aabab':3,'abaab':1,'aaabb':2,'baabb':2,'bbaab':1})
    alphabet=('a','b','c',' ')
    prior=FactoredPrior([' '.join(w for w,n in counts.items() for _ in range(n))+' '],alphabet)
    rows,memory=FactoredWordRows(prior),Memory()
    for w in ('aaaab','abbbb','abbab'):
        rows.observe_word(w);memory.observe(w,True)
    fresh=FactoredVocabularyKernel(rows,compile_stock(counts,alphabet),5)
    reuse=ReuseKernel(fresh,memory,MutationIndex(counts,alphabet),include_substitutions=False)
    baseline=HurdleKernel(reuse,.4,(.7,-.3),(.5,.25,.25))
    return counts,baseline


def test_actual_identity_law_against_independent_finite_experts_and_cells():
    counts,baseline=actual_fixture()
    words=[''.join(x) for x in product('abc',repeat=5)]
    b={w:exp(baseline.log_probability(w)) for w in words}
    def cell(w):
        u=int(w not in counts)
        return w[0],w[-1],u,w in baseline.parts(u)[0]
    for audit in (False,True):
        index=TemplateIndex(counts,audit)
        assert len(index.families) >= 3 and len(index.by_word['aaaab']) >= 3
        families=[{w:n/f['denominator'] for w,n in f['numerators'].items()} for f in index.families]
        order,matrix=expert_densities(b,families,cell,.6)
        state=LogTemplateState(index.prior)
        law=TemplateIdentityLaw(baseline,index,state,.6,audit)
        actual=np.array([exp(law.log_probability(w)) for w in order])
        assert np.max(abs(actual-index.prior@matrix)) < 1e-12
        assert abs(actual.sum()-1.)<1e-12
        for c in {cell(w) for w in words}:
            selected=[i for i,w in enumerate(order) if cell(w)==c]
            assert abs(actual[selected].sum()-sum(b[order[i]] for i in selected))<1e-12
        proposal={w:exp(prior_proposal_log_mass(baseline,index,w,audit)) for w in words}
        assert abs(sum(proposal.values())-1.)<1e-12
        assert max(abs(exp(law.log_probability(w))-((1-.6)*b[w]+.6*proposal[w])) for w in words)<1e-12
        word='aabab';wi=order.index(word)
        expected=index.prior*matrix[:,wi];expected/=expected.sum()
        law.observe(word)
        assert np.max(abs(np.exp(state.log_weights)-expected))<1e-12
        with pytest.raises(AssertionError):law.log_probability(word)


def test_generated_cell_matches_actual_hurdle_provisional_draw():
    counts,baseline=actual_fixture();index=TemplateIndex(counts)
    def cell(w):
        u=int(w not in counts)
        return w[0],w[-1],u,w in baseline.parts(u)[0]
    for seed in range(200):
        provisional=baseline.draw(Random(seed))
        law=TemplateIdentityLaw(baseline,index,LogTemplateState(index.prior),.7)
        word=law.draw(Random(seed))
        assert cell(word)==cell(provisional)


def test_log_state_preserves_extremely_small_family_posterior():
    counts={'xaaaz':1,'xabaz':1,'xbaaz':1,'yaaaz':1,'yabaz':1,'ybaaz':1}
    index=TemplateIndex(counts);state=LogTemplateState(index.prior)
    baseline=SimpleNamespace(kernel=SimpleNamespace(stock=frozenset(counts)),
        log_probability=lambda w:log(.05),parts=lambda u:(frozenset(),None,None))
    for _ in range(4000):
        law=TemplateIdentityLaw(baseline,index,state,.5)
        law.observe('xaccz')
    assert np.all(np.isfinite(state.log_weights))
    assert float(state.log_weights.min()) < -2000
    assert abs(np.exp(state.log_weights).sum()-1.)<1e-12
    state.reset();assert np.max(abs(np.exp(state.log_weights)-index.prior))<1e-12


def test_alpha_MAP_bracket_and_no_family_fallback():
    fitted=fit_alpha([(log(.1),-np.inf)]*10,[1.]*10)
    assert fitted['bracket'][0] <= 1/12 <= fitted['bracket'][1]
    equal=fit_alpha([(log(.2),log(.2))],[1.])
    assert equal['bracket'][0] <= .5 <= equal['bracket'][1]
    counts,baseline=actual_fixture()
    empty=TemplateIndex({'aaaab':1})
    # An incompatible stock is refused rather than silently changing familiarity.
    with pytest.raises(AssertionError):TemplateIdentityLaw(baseline,empty,LogTemplateState(empty.prior),.5)


def test_opportunity_can_be_present_when_the_actual_word_misses_every_family():
    counts={'xaaaz':1,'xabaz':1,'xbaaz':1,'yaaaz':1,'yabaz':1,'ybaaz':1}
    index=TemplateIndex(counts)
    baseline=SimpleNamespace(kernel=SimpleNamespace(stock=index.stock,
        fresh=SimpleNamespace(rows=SimpleNamespace(glyphs=3))),parts=lambda u:(frozenset(),None,None))
    assert 'xaccz' not in index.by_word
    assert variable_opportunity(baseline,index,'xaccz')
    assert variable_opportunity(baseline,index,'xaccz',True)


def test_sampler_skips_underflowed_weight_plateaus_at_numeric_endpoint():
    state=LogTemplateState([1.,1.,1.])
    state.log_weights=np.array([-2000.,0.,-2000.])
    assert state.draw(SimpleNamespace(random=lambda:0.))==1
    assert state.draw(SimpleNamespace(random=lambda:1.))==1
