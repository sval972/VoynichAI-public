import numpy as np
from src.statistics.calendar_angle_resemblance import clock_value, panel, assess


def test_clock_wrap_and_exclusion_of_identical_bearing():
    rows = [('a',715,'ab'),('b',4,'aa'),('c',4,'ac'),('d',120,'af')]
    d, _ = panel(rows,np.random.default_rng(2),True,63)
    assert d['near_pairs']==2 and not d['eligible']
    assert clock_value({'inline_annotations':['!12:05']})==5
    assert clock_value({'inline_annotations':['!12:05','!2:05']}) is None


def test_no_length_preserving_exchange_has_no_information():
    rows = [(str(i),i*30,'a'*(1+i)) for i in range(8)]
    d,_ = panel(rows,np.random.default_rng(2),True,63)
    assert d['near_pairs']>0 and not d['eligible'] and abs(d['observed']-d['expected'])<1e-12


def test_clustered_and_interleaved_dials_distinguishable():
    def run(adjacent):
        words = [('aa' if (i//5 if adjacent else i)%2 else 'bb') for i in range(20)]
        rows = [(str(i),i*36,w) for i,w in enumerate(words)]
        return assess({'f71r':rows,'f72v1':rows},True)
    assert run(True)['passes']
    r = run(False)
    assert not r['passes'] and r['effect']<0
