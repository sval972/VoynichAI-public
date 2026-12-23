"""Known-answer checks. No project data or corpus imports."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations

from sheet_coverage_measure import measure, hierarchy


def control():
    cases=[("abb",set(), "abc","abc"),("aab",set(),"aaa","bbb"),("aab",set(),"bbb","aaa"),
           ("aaxb",{"x"},"aaab","cx"),("aaaz",{"a"},"aaaa","zz"),("ab",set(),"","abc"),
           ("",set(),"abc","def")]
    expected=[0,F(100,3),F(-100,3),None,None,None,None]
    for (q,b,a,c),truth in zip(cases,expected,strict=True):
        r=measure(Counter(q),b,Counter(a),Counter(c))
        if truth is not None:
            assert r["delta_pp"]==truth
        for k,donor in (("restore_mate",a),("restore_foil",c)):
            samples=list(combinations(donor,min(len(a),len(c))))
            for name,items in (("tokens",list(q)),("types",set(q))):
                brute=F(sum(sum(item not in b.union(sample) for item in items) for sample in samples),len(samples))
                assert brute==r["missing"][k][name]
        if not q or not a or not c:
            assert r["delta_pp"] is None
    rows=[dict(quire=k,query=q,delta_pp=v) for k,q,v in [(1,1,F(2)),(1,1,F(6)),(1,2,F(8)),(2,3,F(2))]]
    assert hierarchy(rows)["panel"]["point"]==4
    rows[-1]["delta_pp"]=None
    assert hierarchy(rows)["panel"]["bounds"]==[F(-47),F(53)]
    print("Seven toy offers, 28 enumerated missing-count checks and both hierarchy checks passed.")

if __name__=="__main__":
    control()
