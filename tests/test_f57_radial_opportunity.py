from fractions import Fraction

from tools.f57_radial_opportunity import (
    compulsory_diagonals, compulsory_matches, localizable_counts, occupied_quarters, within_ring,
)


def test_equal_repeated_neighbors_can_have_no_compulsory_match():
    assert list(compulsory_matches("abbc", "abc")) == [(0, 0), (3, 2)]
    assert list(compulsory_matches("ab", "ba")) == []


def test_uncertain_gaps_and_wrap_endpoints_drop_both_readers():
    a = dict(segments=list("abbbbc"), boundaries=["certain"]*5)
    b = dict(segments=a["segments"], boundaries=["certain"]*3+["uncertain","certain"])
    stock, counts = within_ring([a,b])
    assert stock == {"b"}
    assert counts["upper"] == 4
    assert counts["compulsory_isolated"] == 2
    _, counts = within_ring([a,a], {"a","c"})
    assert counts["upper"] == 2
    assert counts["compulsory_isolated"] == 0


def test_ordinal_sector_count_is_invariant_to_absolute_origin():
    assert occupied_quarters([]) == [0,0]
    assert occupied_quarters([Fraction(i,4) for i in range(4)]) == [4,4]
    assert occupied_quarters([Fraction(1,16),Fraction(2,16)]) == [1,2]


def test_a_location_can_be_shared_without_a_shared_sign_reading():
    assert list(compulsory_diagonals("abc","axc")) == [(0,0),(1,1),(2,2)]
    assert list(compulsory_matches("abc","axc")) == [(0,0),(2,2)]


def test_local_locator_must_be_unique_in_both_witnesses():
    a = dict(segments=list("xababcy"),boundaries=["certain"]*6)
    assert localizable_counts([a,a],{"b"}) == {2:2}
    a["boundaries"][4]="uncertain"
    assert localizable_counts([a,a],{"b"}) == {2:1}
