import numpy as np
from src.statistics import currier_unit_information as study


def test_rotations_preserve_widths_and_restore_original_word():
    for w in ("chody","ckhych","shchsh","daiin","qokedy"):
        result=study.recodings(w,False)
        assert result==study.recodings(w,True)
        (length,n),movable,reps=result
        grouped=next(iter(reps[1]))
        assert length==len(w) and n==len(grouped)
        assert len(set(map(len,grouped)))>1 if movable else len(set(map(len,grouped)))==1
        assert sum(reps[2].values())==n
        for pieces in reps[2]:
            assert "".join(pieces)==w and sorted(map(len,pieces))==sorted(map(len,grouped))
    assert study.recodings("zch",True) is None


def test_fixed_boundaries_and_integer_mixture():
    _,m,reps=study.recodings("chsh",False)
    assert not m and reps[2]=={("ch","sh"):2}
    _,m,reps=study.recodings("shdy",True)
    assert m and reps[2]=={("sh","d","y"):1,("s","h","dy"):1,("s","hd","y"):1}
    from collections import Counter
    count,total,docs=study.vectors({("leaf","A",(4,3,False)):Counter(shdy=5)},False)
    assert np.all(total["A",(4,3,False)][2].sum(axis=1)==15)
    assert docs["A",(4,3,False)]==1


def test_invalid_group_and_short_word_stay_separate():
    assert study.segment("z",False) is None and study.segment("ch",False)==["ch"]
    assert study.recodings("z",False) is None and study.recodings("ch",False) is None
