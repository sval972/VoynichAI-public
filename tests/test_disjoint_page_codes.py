from src.statistics import disjoint_page_codes as study
import numpy as np


def test_no_line_crosses_the_halves_and_size_is_matched():
    rows={('g','p',str(i)):['a'*i] for i in range(1,10)}
    split=study.halves(list(rows),rows)
    a,b=split['g','p']
    assert len(a)==len(b)==4 and not set(a)&set(b)
    assert len(set(rows)-set(a+b))==1
    assert max(abs(len(rows[x][0])-len(rows[y][0])) for x,y in zip(a,b))<=2


def test_wrong_page_length_exact_and_other_physical_group():
    p=[('a','r'),('a','v'),('b','r'),('b','v'),('c','r'),('c','v')]
    order=study.derange(p,[8,15,11,17,10,16])
    assert sorted(order)==list(range(6)) and all(p[i][0]!=p[j][0] for i,j in enumerate(order))
    assert study.rescale([2,2,2],4).tolist()==[2,1,1]
    assert study.rescale([0,5,0],7).tolist()==[0,7,0]


def test_monolingual_realization_matches_existing_orderer():
    letters={'A':'ab','B':'s','C':''}
    target=['babas','basbas']
    assert study.target_order(letters,target)==study.base.order_tables(['',''],target,letters,True)[0]
