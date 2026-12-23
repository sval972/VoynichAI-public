from random import Random
from src.statistics import initial_shorthand as s


def test_lengths_and_center():
    words = ["abc"]*1024
    t = s.tapes(words)
    assert all(len(v)==1024 for v in t.values())
    assert t["FULL"] == ("abc"*1024)[1024:2048]
    assert set(t["INITIAL"])=={"a"} and set(t["FINAL"])=={"c"}


def test_independent_arithmetic_and_token_renaming():
    rng=Random(1235)
    for t in ["a"*1024, "abcdefghijklmnopqrstuvwxyz"*40, "".join(rng.choices("lnab435",k=1024))]:
        assert s.score(t, False)==s.score(t, True)
        assert s.score(t, False)==s.score(t.translate(str.maketrans("abc","ΩβΓ")), False)


def test_planted_word_structure_and_no_qualification_on_overlap():
    rng=Random(754)
    words=["".join([rng.choice("0123"),"abababab",rng.choice("0123")]) for _ in range(8192)]
    out=s.sample(words,False)
    assert out==s.sample(words,True)
    assert s.assess({"A":out,"B":out},["A"],["B"])["qualified"]
    monochrome=s.sample(["a"]*8192,False)
    assert not s.assess({"A":monochrome,"B":monochrome},["A"],["B"])["qualified"]
    assert not s.assess({"A":out,"B":monochrome},["A"],["B"])["qualified"]
