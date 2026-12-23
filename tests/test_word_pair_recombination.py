from fractions import Fraction
from itertools import permutations
import numpy as np
from src.statistics.within_word_pair_recombination import expected_hits, exchangeable, simulate, tally


def test_exact_external_hits_against_all_matchings():
    rows=['axa','bxb','bxa']
    known={'axa','bxb'}
    outcomes=[tally([w[:2]+c for w,c in zip(rows,perm)],known)[0]
              for perm in permutations([w[-1] for w in rows])]
    assert expected_hits(rows,known)==Fraction(sum(outcomes),len(outcomes))
    assert exchangeable(rows)
    simulated,_=simulate(rows,known,np.random.default_rng(4),True,127)
    assert set(simulated[:,0])==set(outcomes)


def test_nonlocal_switch_can_change_without_any_local_trigram_change():
    rows=['axxa','bxxb']
    assert exchangeable(rows)
    sim,_=simulate(rows,set(rows),np.random.default_rng(5),True,127)
    assert sim[:,0].min()==0 and sim[:,0].max()==2


def test_exchange_with_identical_stems_leaves_multiset_unchanged():
    rows=['axb','axc','axc']
    x,var=simulate(rows,{'axc'},np.random.default_rng(2),True,11)
    assert not var and (x==[2,1]).all()
