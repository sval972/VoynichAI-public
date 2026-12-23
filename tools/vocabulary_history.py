"""Measure the frozen word law before observing each actual or replayed word."""
from math import fsum,log
import numpy as np
from src.statistics.stopped_extent_words import WordRows
from src.statistics.two_scale_reuse import Memory,log_mixture
from src.statistics import stopped_word_stock as stock_law


def trace(records,texts,prior,compiled,stock,mixture,audit=False,reference_scores=None):
    assert len(records)==len(texts)
    weights=mixture["weights"]
    assert weights[1]==0 and abs(sum(weights)-1)<1e-12 and 0<=weights[2]<1
    page=None
    probabilities=[]
    maximum_roundoff=0.
    maximum_score_delta=0.
    score_checks=0
    for record,text in zip(records,texts,strict=True):
        assert list(map(len,text.split(" ")))==list(map(len,record["text"].split(" ")))
        if record["page"]!=page:
            rows,cache=WordRows(prior,audit),Memory()
            page=record["page"]
        rows.reset_context()
        words=text.split(" ")
        for wi,word in enumerate(words):
            fresh,normalizer,roundoff=stock_law.unfamiliar_probability(rows,compiled,len(word),audit)
            maximum_roundoff=max(maximum_roundoff,roundoff)
            bank=cache.word_counts(len(word))
            cached=sum(count for value,count in bank.items() if value not in stock)/sum(bank.values()) if bank else fresh
            recalled=weights[0]*fresh+weights[2]*cached
            assert 0<=fresh<=1 and -1e-12<=recalled<=1+1e-12
            if reference_scores is not None:
                fresh_log=stock_law.word_log_probability(rows,word,normalizer)
                copy_log=fresh_log if not bank else log(bank[word]/sum(bank.values())) if bank[word] else -np.inf
                copy_log=log_mixture(np.array([fresh_log,fresh_log,copy_log]),weights)
                expected=reference_scores[len(probabilities)]
                scores=[fresh_log/log(2),copy_log/log(2)]
                delta=max(abs(p-q) for p,q in zip(scores,expected,strict=True))
                assert delta<1e-8,"Original spelling score changed"
                maximum_score_delta=max(maximum_score_delta,delta)
                score_checks+=1
            probabilities.append([fresh,recalled])
            rows.observe_word(word)
            cache.observe(word,wi+1<len(words))
    if reference_scores is not None:
        assert len(reference_scores)==score_checks
    return dict(probabilities=probabilities,maximum_roundoff=maximum_roundoff,
                maximum_score_delta=maximum_score_delta,score_checks=score_checks)


def components(observed,native_expected,generated_expected,generated_realized):
    allocation=observed-native_expected
    history=native_expected-generated_expected
    sampling=generated_expected-generated_realized
    assert abs(observed-generated_realized-allocation-history-sampling)<1e-12
    return dict(observed=observed,native_expected=native_expected,
                generated_expected=generated_expected,generated_realized=generated_realized,
                allocation=allocation,history=history,sampling=sampling,
                allocation_minus_history=allocation-history)
