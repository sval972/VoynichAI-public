from itertools import product
from src.statistics import rotating_phrase_code as study


def test_every_floor_valid_under_all_line_phases():
    lines=[(str(g),g*6,list("abcab"),[True]*4) for g in range(4)]
    tables,types,phrases=study.windows(lines)
    for k in (1,2,3):
        floor=study.phrase_floor(phrases,k)
        e=study.phase_edges(phrases,k)
        counts=[]
        for phases in product(range(k),repeat=len(lines)):
            counts.append(study.direct(lines,phases,k)[2][0])
            assert counts[-1]==sum((phases[i]-phases[j])%k==d for i,j,d in e)
            assert counts[-1]==study.measure(tables,types,phases,k)[2][0]
        assert floor<=min(counts)


def test_plain_repeated_words_can_be_distinct_after_encoding():
    lines=[("g",0,["a"]*3,[True,True]),("h",4,["a"]*3,[True,True])]
    t,v,p=study.windows(lines)
    assert [study.measure(t,v,[0,0],k)[2][0] for k in (1,2,3)]==[0,0,1]
    assert len(study.phase_edges(p,3))==1


def test_constructed_line_phases_and_normalized_margins():
    edges=[(0,1,0),(0,2,1),(1,2,0)]
    p=study.choose(3,4,edges)
    assert not any((p[i]-p[j])%4==d for i,j,d in edges)
    target=[[20,200],[10,100],[1,100]]
    assert study.compatible([[8,100],[5,50],[0,100]],target)==[True,True,True]
    assert study.compatible([[7,100],[7,50],[2,100]],target)==[False,False,False]

def test_no_finite_schedule_can_create_missing_source_word_reuse():
    repeated=[(str(g),g*4,list("abc"),[True,True]) for g in range(10)]
    distinct=[(g,pos,[g+w for w in ws],joins) for g,pos,ws,joins in repeated]
    target=study.direct(repeated,[0]*len(repeated),1)
    demo=study.sample(distinct,target,True)
    assert study.summarize([demo]*8)["status"]=="NO_TESTED_FIXED_SCHEDULE"
