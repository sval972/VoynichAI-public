"""Independent exact examples. No manuscript calls or fits."""
from fractions import Fraction as F
from itertools import product,combinations
from math import log2,isclose,log
from collections import Counter

def gain(s,L,cut):
    boosts=[2**(int(s[:k] in L)+int(s[k:] in L)) for k in range(2,len(s)-1)]
    # Uniform p, e.g. all 25 singletons in prose, one of each, no other tokens.
    assert len(boosts)==2
    return log2(F(2*boosts[cut-2],sum(boosts)))

def examples():
    threshold=log2(F(3,2))
    shared=[gain('abcde',{'ab'},k) for k in (2,2,3)]
    assert isclose(sum(shared)/3,2/3-threshold) and sum(shared)>0
    assert gain('abcde',{'ab'},2)-gain('abcde',{'ab'},3)==1
    independent=[]
    for u,v in product('cdef',repeat=2):
        # Editorial cut rule after three, no communicated choice of internal character.
        s='a'+u+'bgh'
        L={'a'+v+'b'}
        independent.append(gain(s,L,3))
        assert (independent[-1]>0)==(u==v)
    assert isclose(sum(independent)/16,(1-threshold)/4)
    # A matched reassignment to another internal character has the identical average.
    alt=dict(zip('cdef','defc'))
    assert isclose(sum(independent),sum(gain('a'+u+'bgh',{'a'+alt[v]+'b'},3)
                                       for u,v in product('cdef',repeat=2)))
    # Each question has two distinct words competing for the only boostable slot.
    moves=[tuple(int(x in a) for x in range(4)) for a in combinations(range(4),1)]
    assert Counter((m[0]!=m[1],m[2]!=m[3]) for m in moves)==Counter({(True,False):2,(False,True):2})
    # Four types, two listed. One binary choice between two pairs of two words.
    ratios=[]
    for a in combinations(range(4),2):
        b=sum(x in a for x in (0,1))
        ratios.append(F(2*2**b,2**b+2**(2-b)))
    assert isclose(sum(map(log,ratios))/6,log(.64)/6)
    # Repetition of an identical problem. Independently drawn answers vs one copied answer.
    A=[gain('abcde',{'ab'},k) for k in (2,3)]
    for n in range(1,9):
        def var(v):
            mu=sum(v)/len(v)
            return sum((x-mu)**2 for x in v)/len(v)
        assert isclose(var([sum(x)/n for x in product(A,repeat=n)]),.25/n)
        assert isclose(var([sum([x]*n)/n for x in A]),.25)
    return dict(break_even=threshold,shared_stock=sum(shared)/3,edge_only=sum(independent)/16,
                equal_answers=sum(A)/2,variance_eight_independent=.25/8,variance_copies=.25,
                four_type_mean_nats=sum(map(log,ratios))/6)
if __name__=='__main__':print(examples())
