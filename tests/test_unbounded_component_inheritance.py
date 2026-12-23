from fractions import Fraction
from itertools import product
from src.statistics.unbounded_component_inheritance import pair, shared


def test_exact_one_block_deletion_on_repeated_ends():
    words=["".join(w) for i in range(1,5) for w in product("ab",repeat=i)]
    for x,y in product(words,repeat=2):
        a,b=sorted((x,y),key=len)
        possible=any(b[:i]+b[i+len(b)-len(a):]==a for i in range(len(a)+1))
        assert (shared(x,y,True)==len(a))==possible
    assert shared("axxxxxz","az",True)==2
    assert shared("xybz","xaaaaz",True)==2


def test_per_edge_choice_and_free_word():
    a={"v":["ab","xy"],"w":["zz","ut"]}
    b={"v":["pp","aLONGb","rr"],"w":["QQ","yy","uLONGt"]}
    row=pair(a,b,True)
    assert row["bounds"]["UNION_IND"]==(3,3)
    assert row["bounds"]["v_IND"][0]==row["bounds"]["w_IND"][0]==2
    assert Fraction(row["bounds"]["UNION_REP"][0],row["scale"])>=1
