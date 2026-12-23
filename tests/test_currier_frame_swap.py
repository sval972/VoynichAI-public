from collections import Counter
from fractions import Fraction
from itertools import product
from src.statistics import currier_frame_swap as s


def test_conditional_null_cancels_arbitrary_frame_and_sign_frequencies():
    for p,h_a,h_b in product((.1,.35,.8),(.2,.9),(.01,.75)):
        forward=h_a*p*h_b*(1-p)
        reverse=h_a*(1-p)*h_b*p
        assert abs(forward/(forward+reverse)-.5)<1e-12


def test_exclude_target_frame_and_entire_held_fold():
    cell=("",3,1,False)
    keys=[(cell,(ch,ch)) for ch in "xyz"]
    table={}
    folds={}
    for g,role,xvals in (("Atrain","A",(1,4,6)),("Btrain","B",(9,1,2)),("future","A",(200,0,0))):
        folds[g]=int(g=="future")
        table[g,role]={k:Counter({"a":n,"b":10-n}) for k,n in zip(keys,xvals) if 0<=n<=10}
    local,broad=s.fit_tables(table,folds,1)
    p,q=s.probabilities(keys[0],("a","b"),local,broad)
    # Count cross-style occurrence pairs explicitly on each of the two other frames.
    f=r=Fraction()
    for k in keys[1:]:
        a=list(table["Atrain","A"][k].elements());b=list(table["Btrain","B"][k].elements())
        f+=Fraction(sum(x=="a" and y=="b" for x,y in product(a,b)),len(a)+len(b))
        r+=Fraction(sum(x=="b" and y=="a" for x,y in product(a,b)),len(a)+len(b))
    assert p==(f+Fraction(1,2))/(1+f+r) and q<p
    row=s.group_pair(table["Atrain","A"],table["Btrain","B"],local,broad,False)
    assert row==s.group_pair(table["Atrain","A"],table["Btrain","B"],local,broad,True)
