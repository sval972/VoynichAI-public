from collections import Counter
from itertools import product
import numpy as np
from src.statistics.projected_word_generators import Generator, fit_mixture, held_group


def test_probabilities_and_two_moments_against_complete_dictionary():
    alphabet={'a':(1,1),'b':(1,1),'X':(2,1)}
    gen=Generator(alphabet,Counter({'aaa':7,'aba':3,'baa':2,'aXa':2,'aaX':5}))
    for w0 in ('aaa','aXa','XXb'):
        layout=gen.layout(w0)
        candidates=[''.join(w) for w in product(*(gen.allowed[t] for t in layout))]
        weight=.4
        probabilities=[]
        for w in candidates:
            p,q,f=gen.probability(w)
            probabilities.append([p,q,(1-weight)*q+weight*f])
        a=np.array(probabilities)
        assert np.allclose(a.sum(axis=0),1)
        h,r=gen.moment(layout,weight,True)
        assert np.allclose(h,a[[w in gen.words[layout] for w in candidates]].sum(axis=0))
        assert np.allclose(r,(a*a).sum(axis=0))


def test_fresh_word_and_template_mixture_never_lose_support():
    gen=Generator({'a':(1,1),'b':(1,1)},Counter({'aaa':4}))
    r=held_group(gen,Counter({'aba':3,'bb':2,'aaa':1}),.5,True)
    assert r['unknown']==5 and r['actual_pairs']==4 and r['opportunities']==7
    assert all(np.isfinite(r['cost']))


def test_full_word_memory_selected_on_repeated_nonlocal_lexicon():
    alphabet={s:(1,1) for s in 'axb'}
    groups={str(i):Counter({'axa':20,'bxb':20}) for i in range(6)}
    assert fit_mixture(alphabet,groups,list(groups))>.9
