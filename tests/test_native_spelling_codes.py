from itertools import product
from src.statistics.native_spelling_codes import solve,valid,equations


def status(pairs,space,bound,audit=False):
    return solve(pairs,space,bound,audit)["status"]


def test_multigraph_only_moved_space_only_and_inconsistent():
    for audit in (True,False):
        pairs=[(["AB","AC"],["shed","shey"])]
        assert status(pairs,True,None,audit)=="YES" and status(pairs,True,1,audit)=="NO"
        p=[(["AB","AB"],["x","yxy"])]
        assert status(p,True,None,audit)=="NO" and status(p,False,1,audit)=="YES"
        assert status([(["AA"],["ab"])],False,None,audit)=="NO"
        assert status([(["AB"],["xy"]),(["AB"],["xz"])],True,None,audit)=="NO"
        assert status([],True,None,audit)=="NO_CONTROL"


def test_exhaustive_short_word_equations():
    choices=["x","y","xx","xy","yx","yy","xxx","xxy","xyx","xyy","yxx","yxy","yyx","yyy"]
    for p in ("AA","AB","ABA","AAB","ABC"):
        names=sorted(set(p));known={"".join(dict(zip(names,values))[c] for c in p)
                                    for values in product(choices,repeat=len(names))}
        for n in (2,3,4):
            for chars in product("xy",repeat=n):
                q="".join(chars);items=[([p],[q])]
                for audit in (False,True):
                    r=solve(items,True,None,audit)
                    assert (r["status"]=="YES")==(q in known)
                    if r["status"]=="YES":assert valid(equations(items,True),r["mapping"],None)


def test_ambiguous_map_must_obey_context_and_cap():
    pair=(["AB"],["abc"]);ctrl=(["A"],["abc"])
    for audit in (False,True):
        assert status([pair],True,None,audit)=="YES"
        assert status([ctrl],True,None,audit)=="YES"
        assert status([pair,ctrl],True,None,audit)=="NO"
        assert solve([pair],True,None,audit,cap=1)["status"]=="CENSORED"
