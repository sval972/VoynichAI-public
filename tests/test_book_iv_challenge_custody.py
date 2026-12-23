import numpy as np
from tools.book_iv_challenge_custody import build
from tools.book_iv_source_pilot import ALPHABET, Passage


def test_synthetic_blocks_are_recoverable_and_phase_separated():
    def letters(n):
        return "".join(ALPHABET[(n//(23**j))%23] for j in range(4))
    rec=[]
    for i in range(580):
        book=("GEN","EXO","LEV")[i%3]
        ch=1 if i<391 else 18
        rec.append(Passage(book,f"{book}.{ch}.{i}",["aaaaaa"+letters(i)+"ddddddeeee"]))
    g=[dict(split="train",mask="11101")]*127
    prior=[dict(mask=dict(mask="111111",start=0,length=6),family="present_gen",address=f"old{i}") for i in range(24)]
    vals=build(bytes(range(32)),rec,prior,g,["known"],np.ones((23,23,23)))
    assert len(vals["train"])==2 and len(set(map(str,vals["oracle"].values())))==2
    used=set()
    for b,truth in vals["truth"].items():
        assert len(vals["train"][b])==127 and len(truth)==96
        assert all(line[3] is None for line in vals["train"][b])
        assert truth.keys()==vals["prefix"][b].keys()==vals["future"][b].keys()
        for offer,t in truth.items():
            assert set(vals["prefix"][b][offer])=={"prefix","future_slots"}
            assert len(vals["future"][b][offer])==len(t["truth"])==3
            if t["address"] is not None:
                assert t["address"] not in used
                used.add(t["address"])
