from collections import Counter
import numpy as np
from tools import second_sign_calibration as study


def test_fold_and_printed_exceptions():
    assert study.fold("J V W æ œ ó!")=="iuuaeoeo"
    assert study.print_check()==[(0,"y","linasach"),(3,"k","obriachym"),(4,"f","osaran")]


def test_windows_never_bridge_a_gap_or_line():
    assert list(study.windows([["a","b",None,"c"],["d","e","f"]],2))==[("a","b"),("d","e"),("e","f")]


def test_absent_key_counts_in_original_denominators(monkeypatch):
    u=np.full(study.N,-5.0)
    t=np.full((study.N,)*3,-3.0)
    monkeypatch.setattr(study,"reference",lambda:(u,None,t,{"aaaaaa"}))
    res=study.score([list("xxxxxxz")],["aaaaaab"],{"x":"a"})
    assert res["T"]==0 and res["L"]==.5 and res["correct"]==6
    assert res["coverage"]==6/7


def test_each_key_move_is_one_exchange():
    for perm,(i,j) in zip(study.MOVES,study.SWAPS,strict=True):
        assert list(np.flatnonzero(perm!=np.arange(study.N)))==[i,j]
        assert (perm[i],perm[j])==(j,i)
