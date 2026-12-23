from itertools import product
from math import log2

import numpy as np
import unittest

from src.statistics.group_law_mixture import MARGINS, common_interval, geometry, group_forecasts


def check_group_choice(audit):
    # Complementary directions; a common fraction cannot serve both quantities.
    zeros=np.zeros((2,5))
    p=zeros.copy()
    p[0,0]=.12
    p[1,1]=.018
    target=np.array([p[0],zeros[1]])
    a=geometry(target,p,zeros,False,audit)
    b=geometry(target,p,zeros,True,audit)
    assert a["status"]=="EXCLUDED" and b["status"]=="ATTAINABLE"
    assert abs(a["upper"]-1.8)<1e-8 and b["upper"]<1e-9
    assert np.allclose(b["weights"],[1,0])
    target[:,2]=.01
    c=geometry(target,p,zeros,True,audit)
    assert c["lower"]>=2-1e-9
    u=np.array(c["support_direction"])
    for z in product([0,1],repeat=2):
        r=(np.array(z)[:,None]*p-target).mean(axis=0)/MARGINS
        assert u@r>=c["lower"]-1e-8


def check_common_interval():
    p=np.ones((4,5))*.1
    e=np.zeros_like(p)
    g=geometry(.37*p,p,e)
    assert g["status"]=="ATTAINABLE" and np.allclose(g["common_interval"],[.35,.39])
    y=p.copy()
    y[:,0]+=.02
    assert geometry(y,p,p)["status"]=="BOUNDARY"
    assert geometry(p,p,p,True)["upper"]==0
    assert common_interval([2,0],[0,0]) is None


def check_group_score():
    r=group_forecasts(log2(.02),log2(.12),3)
    assert abs(r["mixture_bits"]-log2(.07))<1e-13
    assert group_forecasts(-100001.,-23.,4)["mixture_bits"]==-24
    assert group_forecasts(-31.,-31.,3)["mixture_bits"]==-31


class TestGroupLawMixture(unittest.TestCase):
    def test_recount_distinct_relatives_and_adjacent_pages(self):
        from src.statistics.group_law_archive import counts
        lines=[["ab","a","ab","ac"],["a","ab"],["ab","ab"]]
        pages=["p","p","q"]
        expected=dict(num=[1,2,2,4,3,1],den=[8,8,8,8,8,3])
        for audit in (False,True):
            self.assertEqual(counts(lines,pages,{"a","ab"},audit),expected)

    def test_primal(self):
        check_group_choice(False)

    def test_dual(self):
        check_group_choice(True)

    def test_interval(self):
        check_common_interval()

    def test_group_forecast(self):
        check_group_score()
