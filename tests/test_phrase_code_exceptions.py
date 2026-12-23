from itertools import combinations
from src.statistics import phrase_code_exceptions as study


def test_bounds_enclose_exact_partial_cover_for_every_target():
    windows=[(str(g),10*g+j,tuple("abcab"[j:j+3])) for g in range(3) for j in range(3)]
    events=study.collisions(windows)
    positions=sorted({p for edge in events for p in edge})
    for limit in range(len(events)+1):
        answer=study.assess(windows,limit,len(positions),True)
        exact=next(n for n in range(len(positions)+1) if any(study.count(windows,s)<=limit for s in combinations(positions,n)))
        cert=answer["certificate"]
        assert cert["lower"]<=exact<=cert["upper"] and answer["after"]<=limit


def test_sentence_filter_and_reflow_do_not_create_triplets():
    layout=[(("g","p","k"),6)]
    stream=[study.Token("w"+str(j),int(j>=4),j+int(j>=3)) for j in range(7)]
    result,end,drops=study.sample_windows(stream,0,layout)
    assert end==7 and drops==3 and [r[1] for r in result]==[4]


def test_unique_nonce_cannot_create_cross_group_observations():
    windows=[("a",0,("x","x","y")),("b",3,("x","z","y")),("c",6,("x","z","y"))]
    assert study.count(windows)==study.count(windows,{0},cipher=True)==1
    assert study.count(windows,{4},cipher=True)==0
