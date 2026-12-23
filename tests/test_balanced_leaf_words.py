from collections import Counter
from itertools import product
from fractions import Fraction
from src.statistics import balanced_leaf_words as s


def test_four_random_draws():
    faces=[["aab","aab","abb","x"],["abb","abb","axb"],["aab","axb"],["abb","aab","abb"]]
    for mode in s.MODES:
        pools=[s.cells(Counter(x),mode) for x in faces]
        results=s.compare(pools,False)
        assert results==s.compare(pools,True)
        total=0
        yes=no=Fraction()
        for k in set.intersection(*(set(p) for p in pools)):
            lists=[list(p[k].elements()) for p in pools]
            weight=min(map(len,lists))
            numer=wrong=den=0
            for a,b,c,d in product(*lists):
                numer+=int(a==c)+int(b==d)
                wrong+=int(a==d)+int(b==c)
                den+=2
            yes+=weight*Fraction(numer,den)
            no+=weight*Fraction(wrong,den)
            total+=weight
        assert list(map(Fraction,results[:2]))==[yes/total,no/total]
    assert s.compare([{},*pools[1:]],False)==["0","0",0,0]


def test_zero_effect_when_versos_identical():
    words={("a","r"):Counter(("aab","abb")),("b","r"):Counter({"aab":9}),("a","v"):Counter({"abb":2}),("b","v"):Counter({"abb":2})}
    res=s.stratum(["a","b"],words,"SHAPE_TOKEN","t",False,draws=7)
    assert all(int(n,16)==0 for n in res["draws"]) and s.assess([res])["delta_per_thousand"]==0
