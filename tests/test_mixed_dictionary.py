from collections import Counter
from fractions import Fraction
from itertools import product
import random

from src.statistics import mixed_dictionary as mixed


def test_ratio_all_masks_with_variable_denominators_and_zero_weight_option():
    for seed in range(9):
        rng=random.Random(seed)
        options=[]
        for i in range(6):
            pair=[]
            for _ in range(2):
                n=rng.randrange(int(i==0),8)
                pair.append((rng.randrange(n+1),n))
            options.append(pair)
        target=min(Fraction(sum(x for x,_ in selection),sum(n for _,n in selection)) for selection in product(*options))
        res=mixed.favorable(options)
        assert Fraction(res["loss"],res["total"])==target and res["minimum_signed_sum"]==0
        actual=[row[int(k)] for row,k in zip(options,res["mask"])]
        assert sum(n for _,n in actual)==res["total"] and sum(x for x,_ in actual)==res["loss"]


def test_bounds_enclose_truth_across_all_readings_and_dictionaries():
    e=[("a","aa"),("aa","aaa"),("aaa","aaaa")]
    rows=[("g",Counter({e[0]:2,e[1]:1}),Counter({e[0]:1})),
          ("h",Counter({e[1]:1,e[2]:1}),Counter({e[1]:2,e[2]:2})),
          ("i",Counter({e[2]:3}),Counter({e[2]:1,e[0]:2}))]
    core,s=mixed.quantities(rows)
    c=mixed.measure(rows,core,s,mixed.local.make_solver(False))
    c2=mixed.measure(rows,core,s,mixed.local.make_solver(True))
    assert c==c2
    values=[]
    for choices in product((1,2),repeat=len(rows)):
        graph=sum((r[j] for r,j in zip(rows,choices)),Counter())
        for assignment in product(*(range(i,i+3) for i in range(4))):
            loss=sum(graph[edge] for i,edge in enumerate(e) if assignment[i]!=assignment[i+1])
            values.append(Fraction(loss,sum(graph.values())))
    true=min(values)
    assert Fraction(c["lower_loss"],c["upper_denominator"])<=true<=Fraction(c["attainable_loss"],c["attainable_denominator"])
    assert c["support"]["common_weight"]==4


def test_strict_joint_threshold_and_unresolved_enclosure():
    def c(lo,hi):
        return dict(lower_loss=lo,upper_denominator=100,attainable_loss=hi,attainable_denominator=100)
    assert mixed.classify([c(11,20),c(12,12)])=="MIXED_READING_NINETY_EXCLUDED"
    assert mixed.classify([c(10,10),c(0,8)])=="MIXED_READING_NINETY_CONSTRUCTIBLE"
    assert mixed.classify([c(10,11)])=="OPEN_MIXED_READING_DICTIONARY"
    assert mixed.classify([c(12,12),c(8,8)])=="OPEN_MIXED_READING_DICTIONARY"
