from itertools import product
from collections import Counter
from src.statistics import native_rewrite_transfer as s


def test_recipes_and_ties():
    words=["".join(w) for n in (1,2,3,4) for w in product("ab",repeat=n)]
    for a,b in product(words,repeat=2):
        op=s.recipe(a,b)
        assert op==s.recipe(a,b,True)
        assert b in s.apply(a,op)
    assert s.vote("ab",Counter({s.recipe("ab","ax"):1,s.recipe("ab","az"):1})) is None
    assert s.apply("bcbb",("REPLACE","b","x",False,False))=={"bcxb"}
    assert s.majority(Counter({"a":2,"b":1,"c":1})) is None


def test_heard_and_unheard_words_separate():
    pages={("A","a"):[[("uax","uax","APA"),("uazz","uazz","APB")]],("B","b"):[[("vex","vex","BPA"),("vezz","vezz","BPB")]]}
    r=s.evaluate("B",pages,0)
    assert r==s.evaluate("B",pages,0,True)
    assert len(r["records"])==2
    assert all(x[4] and x[5] and x[8]==x[7] and x[11] is None for x in r["records"])
