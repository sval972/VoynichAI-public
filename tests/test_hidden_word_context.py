from math import exp, log
from src.statistics import hidden_word_context as s


def test_edit_mask_support_and_external_leaf_exclusion():
    forms=["abc","axc","ac","abxc","acb","abbc","aaa","xabc","abcd","xyz"]
    books={("f1","r"):[forms],("f1","v"):[forms],("f2","r"):[forms],("held","r"):[["secret"]]}
    fit=s.Fit(books,"held")
    assert "secret" not in fit.words and fit.leaves["abc"]==2
    for w in forms:
        assert fit.excluded(w)=={v for v in forms if s.one_edit(w,v)}
        for side in (0,1):
            for mode in (0,1):
                assert abs(sum(fit.probability(w,z,side)[mode] for z in forms)-1)<1e-12


def test_opposite_assignments_are_complements_even_with_masks():
    books={(str(i),"r"):[["left","aaaa","right"],["right","abba","left"],["aaaa","aaaaa","near"]] for i in range(5)}
    fit=s.Fit(books,"held")
    a,b="aaaa","abba"
    blocked=fit.excluded(a)|fit.excluded(b)
    tracks=[[(0,"left"),(1,"right"),(0,"aaaaa")],[(0,"right"),(1,"left")]]
    row=s.question(fit,a,b,tracks,blocked,True)
    swap=s.question(fit,a,b,list(reversed(tracks)),blocked,True)
    assert row["exposures"]==[2,2] and row["odds"][1]>row["odds"][0]
    for i in (0,1):
        assert abs(row["odds"][i]+swap["odds"][i])<1e-9
        assert abs(2**(row["bits"][i]-1)+2**(swap["bits"][i]-1)-1)<1e-9
    assert s.question(fit,a,b,[[(0,"aaaa")],tracks[1]],blocked,True) is None
