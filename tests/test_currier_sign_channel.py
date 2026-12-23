from itertools import permutations
import numpy as np
from src.statistics import currier_sign_channel as study


def test_simplex_and_exact_rational_rows():
    x = study.simplex_rows(np.array([[-1.,0.,2.],[.2,.2,.2]]))
    assert np.allclose(x, [[0,0,1],[1/3,1/3,1/3]])
    counts = study.rational_rows(x)
    assert np.all(counts.sum(axis=1)==study.GRID)
    assert np.max(abs(counts/study.GRID-x)) < 1/study.GRID


def test_split_and_merge_channel_achieves_the_prescribed_marginals():
    source = np.array([[1.,0,0],[0,1,0],[.4,.3,.3],[0,0,1.]])
    truth = np.array([[0,.5,.5],[1,0,0],[1,0,0]])
    target = source@truth
    w = np.full(4,.25)
    counts,lo,hi,_ = study.channel(source,target,w,True)
    known = study.utility(target,target,w)
    assert lo <= known+1e-10 and known <= hi and hi-lo<.00005
    assert np.max(abs(source@(counts/study.GRID)-target)) < .001


def test_one_source_distribution_cannot_produce_two_different_targets():
    p = np.full((2,2),.5)
    t = np.eye(2)
    w = np.array([.75,.25])
    _,lo,hi,_ = study.channel(p,t,w,True)
    assert abs(lo-.625)<1e-8 and .625<=hi and hi<.626


def test_global_tangent_and_permutation_against_enumeration():
    p = np.array([[.9,.1],[.4,.6],[.1,.9]])
    t = np.array([[.3,.7],[.2,.8],[.75,.25]])
    w = np.array([.2,.3,.5])
    _,lo,hi,_ = study.channel(p,t,w,True)
    grid = np.arange(51)/50
    best = max(study.utility(p@np.array([[a,1-a],[b,1-b]]),t,w) for a in grid for b in grid)
    assert best <= hi and lo > best-.0001
    key = study.permutation(p,t,w)
    scores = [study.utility(p[:,order],t,w) for order in permutations(range(2))]
    assert abs(study.utility(p@key,t,w)-max(scores))<1e-10
