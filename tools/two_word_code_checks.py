"""Owned controls for two-word collision coverage and grouped evidence."""

from itertools import combinations, product

from src.statistics import two_word_code as model


def qualify():
    universe = ('a','b','aa','ab','ba','bb','aba','bab')
    cases = 0
    for n in range(len(universe)+1):
        for seq in combinations(universe,n):
            words = set(seq)
            ordered = list(product(sorted(words),repeat=2))
            exact = {a+b for a,b in product(ordered,repeat=2)
                     if len(a[0])<len(b[0]) and ''.join(a)==''.join(b)}
            assert exact==model.residual_collisions(words)==model.direct_collisions(words)
            cases += 1
    target = ('a','ba','ab','a')
    assert target in model.residual_collisions(set(target))
    assert model.same_grouped(target,dict(a=(1,),ab=(1,2),ba=(2,1)))
    assert not model.same_grouped(target,dict(a=(1,),ab=(3,),ba=(4,)))
    assert not model.same_grouped(target,dict(a=(1,),ab=(1,),ba=(1,)))
    return dict(status='PASS',source_payload_reads=0,exhaustive_codebooks=cases,
                equal_count_and_different_cut=True,canonical_agreement_and_counterexample=True)
