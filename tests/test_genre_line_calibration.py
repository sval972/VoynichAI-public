from collections import Counter
from itertools import product
from src.statistics import genre_line_calibration as study


def test_partition_and_bag_are_invariant_to_private_renaming():
    for w in product('abc',repeat=5):
        m=study.word_mask(w,False)
        assert m==study.word_mask(w,True)
        assert study.multiplicities(5,m,False)==study.multiplicities(5,m,True)==tuple(sorted(Counter(w).values()))


def test_order_distinguishes_equal_multiplicities():
    a=study.histograms([(4,study.word_mask('aabc',False))],False)
    b=study.histograms([(4,study.word_mask('abca',False))],True)
    assert study.distance(a['ORDERED'],b['ORDERED'],True)==1
    assert study.distance(a['BAG'],b['BAG'],False)==0


def test_biblical_queries_exclude_their_entire_own_book():
    labels=['MANUSCRIPT','MED','MED','GEN','GEN','EXO','EXO']
    dist=[[int(a!=b) for b in labels] for a in labels]
    r=study.matrix_result(labels,dist,10)
    assert r['correct']=={'MED':2,'GEN':0,'EXO':0}
    assert not r['work_recognizable']


def test_disjoint_sample_includes_missing_initial_position():
    words=['unused','a','b','a','unused','b','b','c']
    assert study.impose(words,0,[3,3],True)==[(3,study.word_mask('aba',False)),(3,study.word_mask('bbc',False))]
