from collections import Counter
from itertools import product
from math import fsum
from random import Random

from src.statistics import causal_spelling_lists as m


def example():
    rows=[dict(page="p",words=("a","ab","abb")),dict(page="q",words=("b","ba","baa")),
          dict(page="z",words=("a","aba","aa"))]
    core=m.Fresh(rows,"ab")
    law=m.EditLaw(rows,core.counts,"ab")
    return core,law


def test_full_probability_and_return_invariance():
    core,law=example()
    page=m.Page(core);page.observe(["ab","ba","aba"])
    for prefix in ([],["a"],["a","ab","abb"],["aa","ab","ba","bb","a"]):
        for width in (1,2,3):
            namespace=["".join(k) for k in product("ab",repeat=width)]
            rows=[m.probabilities(m.components(core,law,page,prefix,w,"INTERIOR"),(.31,.73)) for w in namespace]
            assert all(abs(fsum(t)-1)<1e-12 for t in zip(*rows))
            for w,r in zip(namespace,rows):
                assert min(r)>0
                if w in prefix:assert max(r)==min(r)


def test_teacher_rate_and_pooled_fallback():
    assert m.mixture_rate([(1,0)]*50)<.03 and m.mixture_rate([(.001,1)]*60)>.95
    core,law=example()
    for donor in ("a","ab","abb"):
        for width in {len(donor)+1,len(donor)-1}-{0}:
            lex,edit=law.choices(donor,width)
            assert set(lex.keys)<=set(edit.keys)
            assert all(len(x)==width for x in edit.keys)
    other=m.Fresh([dict(page="u",words=("a","ba"))],"ab",True)
    assert abs(sum(other.base("".join(k),"INTERIOR") for k in product("ab",repeat=3))-1)<1e-12


def test_sampling_uses_generated_history_and_agrees_with_density():
    core,law=example();roles=("SECOND","LAST");page=m.Page(core);rng=Random(192)
    opts=[dict(page="p",words=("?", "??"))]
    for j in range(3):
        samples=Counter(m.generate(core,law,opts,j,(.25,.8),rng)[0] for i in range(12000))
        for x in "ab":
            first=core.base(x,roles[0])
            for y in ("aa","ab","ba","bb"):
                p=m.probabilities(m.components(core,law,page,[x],y,roles[1]),(.25,.8))[j]
                assert abs(samples[x,y]/12000-first*p)<.018


def test_generated_metrics_and_forced_abstention():
    from src.statistics import causal_generator_study as study
    lines=[("a","a","aa","aaa","aaa","aaaa"),("ba","ab","a","bab")]
    assert study.measure(lines,{"a"},False)==study.measure(lines,{"a"},True)
    core,law=example()
    # With no donor of adjacent length both channels fall through to the same fresh law.
    events=m.components(core,law,m.Page(core),["a","a"],"aaa","LAST")
    assert len(set(m.probabilities(events,(.4,.8))))==1
