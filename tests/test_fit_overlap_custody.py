"""Artificial-only check of the frozen eight-condition construction."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import fit_overlap_custody as custody
from historical_word_custody import Entry


def test_synthetic_contrasts(monkeypatch):
    rows={}
    fit={str(i) for i in range(11)}
    unused={str(i) for i in range(11,45)}
    held={str(i) for i in range(45,52)}
    for c in fit|unused|held:
        i=int(c)
        short=i in (0,1) or 11<=i<23
        for who in ("query","relative"):
            seq=tuple(([str(i%7),str(i%3),str(i%5),"a"][:3 if short else 4]))
            rows[who,c]=Entry(seq,c if who=="query" or i<41 or i>=45 else c+"other")
    b=custody.Block("Synthetic","query","relative",(),rows,{},None,fit,held)
    monkeypatch.setattr(custody,"candidates",lambda *unused_args:fit|unused)
    arms=custody.design(b,None)
    assert len(arms)==8 and arms==custody.design(b,None)
    q0,r0=arms["a_low"]
    assert q0==fit and not q0&r0
    assert custody.length_counts(b,b.r,r0)==custody.length_counts(b,b.r,fit)
    contexts=[]
    for n in range(1,4):
        q,h=arms[f"b{n}_high"]
        other,l=arms[f"b{n}_low"]
        assert q==other and len(q&fit)==7
        assert len(q&h)==len(q&l)==4 and (q&h)<=fit and (q&l).isdisjoint(fit)
        fillers=h&l
        assert len(fillers)==7 and fillers.isdisjoint(q)
        assert all(not fillers&p for p in contexts)
        contexts.append(fillers)
        assert custody.length_counts(b,b.r,h)==custody.length_counts(b,b.r,l)
