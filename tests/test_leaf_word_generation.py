from fractions import Fraction as F
from itertools import product
from math import fsum,log2
from random import Random
from collections import Counter
from src.statistics import leaf_word_generation as s


def test_open_normalization_and_mixture():
    base=s.Background(["a","b","aa","aba","abb","aba","ababa","baab"],"ab")
    donor=s.Stock(["a","aba","abba","abb"])
    for n in range(1,8):
        shapes={}
        for chars in product("ab",repeat=n):
            w="".join(chars)
            ps,pi,ds,di,scale=s.components(base,donor,w)
            sh=s.SHAPE(w)
            a=shapes.setdefault(sh,[ps,0.,0.,ds])
            assert a[0]==ps and a[3]==ds
            a[1]+=pi;a[2]+=(1-.75*scale)*pi+.75*scale*di
        assert all(abs(a[1]-1)<1e-12 and abs(a[2]-1)<1e-12 for a in shapes.values())
        emp=base.lengths[n]
        open_len=(emp+len(base.lengths)*2**-n)/(base.n+len(base.lengths))
        theoretical=(emp+len(base.words_per_shape)*open_len)/(base.n+len(base.words_per_shape))
        assert abs(fsum(v[0] for v in shapes.values())-theoretical)<1e-12
    targets=["a","abba","ababa","bbb","a","aba"]*3
    bits=s.evidence(base,donor,targets,True)
    likelihood=0.
    for ls,li in product(s.STRENGTHS,repeat=2):
        prob=1.
        for w in targets:
            ps,pi,ds,di,k=s.components(base,donor,w)
            prob*=((1-ls)*ps+ls*ds)*((1-li*k)*pi+li*k*di)
        likelihood+=prob/len(s.STRENGTHS)**2
    assert abs(sum(bits)-log2(likelihood)/len(targets))<1e-11


def test_generator_and_pair_counts():
    base=s.Background(["axxxz","aa","a","z","xx","aaa","azza"],"axz")
    donor=s.Stock(["azaxz","aaz","axxxz","z","z","z"])
    target="axxxz"
    ps,pi,ds,di,k=s.components(base,donor,target)
    lam=sum(s.STRENGTHS)/len(s.STRENGTHS)
    expected=((1-lam)*ps+lam*ds)*((1-lam*k)*pi+lam*k*di)
    rng=Random(2271)
    ns=35000
    hits=sum(s.generate(base,donor,[1],"IDENTITY",rng)[0][0]==target for _ in range(ns))
    assert abs(hits/ns-expected)<.012
    rows=[["x","x","z","ax","xz"],["xa","xx","x","a"]]
    assert s.diagnostics(rows,base,donor)==s.diagnostics(rows,base,donor,True)
