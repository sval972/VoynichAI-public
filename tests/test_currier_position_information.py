from itertools import product
import numpy as np
from src.statistics import currier_position_information as study


def test_best_classifiers_against_every_sign_assignment():
    counts = np.array([[7,1,2],[3,4,3],[1,1,8]])
    got = study.games(counts,counts,counts,True)
    brute = max(sum(counts[a[c],c] for c in range(3))/30 for a in product(range(3),repeat=3))
    assert np.allclose(got[[2,3]],brute)
    assert abs(got[0]-got[1])<1e-12


def test_channel_cannot_improve_either_position_game():
    source = np.array([[8,1,1],[2,6,2],[2,4,4]])
    for t in product(range(3),repeat=3):
        channel = 10*np.eye(3,dtype=int)[list(t)]+np.array([[1,2,1],[2,1,1],[1,0,3]])
        target = source@channel
        pair,upper,full,all_upper = study.games(target,source,target,True)
        assert pair<=upper+1e-12 and full<=all_upper+1e-12


def test_tied_reader_and_opposite_direction():
    flat = np.array([[8,0],[8,0],[8,0]])
    distinct = np.array([[8,0],[0,8],[0,8]])
    assert np.allclose(study.games(flat,distinct,distinct,True)[[0,2]],[.5,1/3])
    d = study.games(distinct,flat,distinct,False)
    assert d[0]>d[1] and d[2]>d[3]
