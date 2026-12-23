from collections import Counter
from itertools import product
import numpy as np
from src.statistics.local_word_reinforcement import Generator, held, moments, third


def test_equal_full_pair_law_and_different_triples_by_direct_enumeration():
    p=[.2,.3,.5]
    rho=.18
    alpha=(1-rho)/rho
    def prob(seq,kind):
        if kind=="lock":
            return (1-rho)*np.prod([p[i] for i in seq])+rho*(p[seq[0]] if len(set(seq))==1 else 0)
        counts=Counter()
        value=1.
        for j,i in enumerate(seq):
            value*=(alpha*p[i]+counts[i])/(alpha+j)
            counts[i]+=1
        return value
    for seq in product(range(3),repeat=2):
        assert abs(prob(seq,"lock")-prob(seq,"diffuse"))<1e-12
    _,d,l=moments(sum(v*v for v in p),sum(v**3 for v in p),rho)
    assert l>d
    for label,x in [('lock',l),('diffuse',d)]:
        assert abs(sum(prob((i,i,i),label) for i in range(3))-x)<1e-12


def test_heterogeneous_condition_excludes_lock_and_cubic_mass_exact():
    gen=Generator({'a':(1,1),'b':(1,1)},Counter({'aa':8,'ab':4,'bb':2}))
    t=gen.layout('aa')
    mix=.4
    values=[gen.probability(''.join(w)) for w in product('ab',repeat=2)]
    assert abs(third(gen,t,mix,True)-sum(((1-mix)*q+mix*f)**3 for _,q,f in values))<1e-12
    assert held(gen,Counter({'aa':3}),mix,.5,True).get('heterogeneous_sites',0)==0
    r=held(gen,Counter({'aa':5,'ab':1}),mix,.5,True)
    assert r['heterogeneous_sites']==5 and r['actual_returns']==5
