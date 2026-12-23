from tools.conjoint_calibration import contests, edge, evaluate


def test_local_repetition_and_penalties():
    source = (set(), set(), {"a", "b"}, {"b", "c"})
    destination = ({"b", "c"}, {"a"}, set(), set())
    assert edge(source, destination) == 4


def test_inventory_ties_choose_closest_foil_in_search_direction():
    blocks = {i: ["w"] * 48 for i in range(1, 9)}
    assert contests(blocks)[4] == [(4, 3), (6, 5)]


def test_unknown_slots_cannot_supply_a_match():
    words = {i: [None] * 24 + [str(i)] * 24 for i in (1, 2, 3, 8, 9, 10)}
    wrong = {1: [(1, 3)], 8: [(8, 10)]}
    result = evaluate(words, wrong)
    assert result["deltas"] == [[0], [0]]
    assert result["overall"] == "1/2"
    assert not result["passes_absolute"]
