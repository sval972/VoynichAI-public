"""Generated controls only. None of these tests opens manuscript inputs."""
from fractions import Fraction
from hashlib import sha256

from tools.terminal_sign_audit import Observation, draw_index, observe, rank_panel, sheet_of, summarize, units


def test_unit_boundaries_are_not_reparsed_at_a_join():
    own, other = "1/1", "1/2"
    stock = {("c", "h"): {own, other}, ("ch",): {"1/3", "1/4"},
             ("a", "c", "h"): {own}, ("a", "c", "ckh", "h"): {other, own}}
    assert units("ackhcthcphcfhshch") == ("a", "ckh", "cth", "cph", "cfh", "sh", "ch")
    assert observe(own, units("c"), units("h"), stock) == Observation(own, "c", False, 1, 0)
    result = observe(own, units("acckh"), units("h"), stock)
    assert result == Observation(own, "ckh", True, 1, 0)
    stock[("a", "c", "h")].update({other, "1/5"})
    result = observe(own, units("acckh"), units("h"), stock)
    assert (result.literal, result.shortened, result.increment) == (1, 2, 0)
    assert sheet_of("f85r1") == sheet_of("f86v3")


def test_bounds_include_nonremovable_and_retain_ties():
    data = [Observation("A","x", True,0,2), Observation("A","s", True,0,1),
            Observation("B","x", True,2,2), Observation("C","s",False,0,0)]
    result = summarize(data)
    assert result["maximum"] == 2 and result["maximizers"] == ["s", "x"]
    assert result["counts"]["x"] == dict(total=4, bearing=2, removable=2, bearing_recoveries=2,
                                        literal=1, incremental=1, both=1, union=2)
    assert result["counts"]["s"]["bearing"] == 2
    assert result["counts"]["s"]["removable"] == 1


def test_joint_rank_means_weights_and_shared_selections():
    choices = {"p.2":[4,6], "p.7":[2,4], "q.2":[4]}
    def entry(sheet, sign, real, wrongs):
        actual = Observation(sheet, sign, True, 0, real)
        return actual, {k: Observation(sheet, sign, True, 0, bit) for k,bit in wrongs}
    it = {"p.2":entry("A","x",1,[(4,1),(6,0)]),
          "p.7":entry("A","x",1,[(2,0),(4,0)]),
          "q.2":entry("B","x",1,[(4,0)])}
    zl = {"p.2":entry("A","x",1,[(4,0),(6,1)]),
          "p.7":entry("A","x",1,[(2,0),(4,0)]),
          "q.2":entry("B","z",1,[(4,0)])}
    result = rank_panel(choices, {"IT":it, "ZL":zl})
    assert result["selected"] == "x"
    assert result["score"] == "3/8"
    assert result["gains"]["IT"]["x"] == "7/8"
    assert result["omissions"] == {"A":{"IT":"1","ZL":"0"}, "B":{"IT":"3/4","ZL":"3/4"}}
    assert result["positive"] is False
    assert result["q95"] == "0" and result["ge"] == result["eq"] == 0
    assert set(result["null_scores"]) == {"0"}
    single = rank_panel(choices, {"ZL":zl})
    independently_expected = []
    for panel in range(999):
        digest = sha256(f"E2387|{panel}|p.2|0".encode()).digest()
        idx = digest[-1] & 1
        assert draw_index(panel, "p.2", 2) == idx
        independently_expected.append(str(Fraction(1,8)) if idx else "0")
    assert single["null_scores"] == independently_expected


def test_flat_signal_includes_literal_first_and_every_null_tie():
    flat = Observation("A","x",True,1,1)
    result = rank_panel({"p.2":[7]}, {"IT":{"p.2":(flat, {7:flat})}})
    assert result["selected"] == "literal"
    assert result["score"] == "0"
    assert result["eq"] == result["ge"] == 999


def test_three_choice_offset_and_positive_in_all_omissions():
    # Every sheet gains independently. All 3 possible controls retain their
    # unit multiplicity, including the two equal negative results.
    locs = ["a.5", "b.8", "c.9"]
    candidates = {key: [11, 14, 19] for key in locs}
    table = {}
    for loc in locs:
        def make(bit):
            return Observation(loc[0], "ch", True, 0, bit)
        table[loc] = (make(1), {11: make(1), 14: make(0), 19: make(0)})
    result = rank_panel(candidates, {"IT": table, "ZL": table})
    null = []
    for panel in range(999):
        bits = []
        for loc in locs:
            integer = int(sha256(f"E2387|{panel}|{loc}|0".encode()).hexdigest(), 16)
            bits.append(int(integer % 3 == 0))
        null.append(max(Fraction(sum(bits), 3) - Fraction(1, 3), 0))
    assert result["null_scores"] == [str(x) for x in null]
    assert result["q95"] == str(sorted(null)[949])
    assert result["score"] == "2/3" and result["selected"] == "ch"
    assert result["eq"] == result["ge"] == null.count(Fraction(2,3))
    assert result["positive"] and all(set(v.values()) == {"2/3"} for v in result["omissions"].values())
