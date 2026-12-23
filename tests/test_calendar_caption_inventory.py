from collections import Counter
from itertools import combinations_with_replacement
from random import Random
from src.statistics.calendar_caption_inventory import optimum, assess, PAGES


def test_exhaustive_lists_duplicate_names_and_missing_captions():
    rng = Random(2315)
    for _ in range(30):
        panels = [Counter(rng.choices("abc",k=rng.randrange(5))) for __ in range(4)]
        for n in (1,2,4):
            best = min(sum(sum((p-Counter(ws)).values()) for p in panels)
                       for ws in combinations_with_replacement("abc",n))
            assert optimum(panels,n,True)["exceptions"]==best


def test_multitoken_free_and_boundaries_ignored():
    pages = {p:[] for p in PAGES}
    pages['f71r'] = [('1',['a','b'])]
    pages['f71v'] = [('1',['ab'])]
    r = assess(pages,True)['three_15']['measurements']
    assert r['joined']['1']['required_entries']==1 and r['joined']['1']['observed']==2
    assert r['single']['1']['required_entries']==1 and r['single']['1']['observed']==1


def test_pooled_alias_budget_is_a_relaxation():
    panels = [Counter(ws) for ws in ['abc','ade','bde','cde']]
    assert optimum(panels,3,True)['exceptions']>0
    assert optimum(panels,6,True)['exceptions']==0
