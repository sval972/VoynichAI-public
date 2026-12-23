from itertools import combinations,product
from src.statistics import spelling_list_transfer as study


def test_independent_enumeration_all_legal_subsets():
    words=["a","aa","aaa","aaaa"]
    edges=tuple((a,b,i+1) for i,(a,b) in enumerate(zip(words,words[1:])))
    legal=[[v for v in words if v==w or study.valid(v,w)] for w in words]
    subsets=[[list(c) for k in range(1,len(l)+1) for c in combinations(l,k)] for l in legal]
    for sets in product(*subsets):
        t=dict(zip(words,sets));domains=study.domains_for(edges,t)
        assert study.max_covered(edges,domains,True)==study.max_covered(edges,domains,False)
    assert study.max_covered(edges,study.domains_for(edges,{}),False)==0


def test_same_width_direction_and_self():
    t={"ab":["ab","aab"],"aab":["aab"],"abb":["abb"],"cab":["cab"]}
    models,mobile=study.alternatives(t)
    assert len(models)==200 and mobile==1
    assert {tuple(d["ab"]) for d in models}=={("aab","ab"),("ab","aab"),("ab","abb"),("ab","cab")}
    for m in models:
        for v,labels in m.items():
            assert v in labels and len(labels)==len(t[v])
            assert sorted(len(w)-len(v) for w in labels)==sorted(len(w)-len(v) for w in t[v])
