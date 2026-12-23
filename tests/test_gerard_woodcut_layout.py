from tools.gerard_woodcut_layout import REFERENCE, index_layout, intersection_over_union
from tools.herbal_leaf_opportunity import width_counts


def test_physical_layout_opportunities_include_mislocalized_photos():
    boxes = dict(index_layout())
    assert len(boxes) == 113
    assert all(boxes.values())
    overlaps = [max(intersection_over_union(ref, b) for b in boxes[n]) for n, ref in REFERENCE.items()]
    assert [round(v, 2) for v in overlaps] == [.55, .94, .33]
    assert intersection_over_union((0, 0, 1, 1), (2, 2, 3, 3)) == 0


def test_first_44_historical_words_retain_wrong_passages():
    counts = width_counts()
    assert (counts["description_words","wide","leaf_context"],counts["description_words","narrow","leaf_context"]) == (14, 7)
    assert counts["remedy_words","narrow","any"] == 1
    assert counts["remedy_words","narrow","leaf_context"] == 0
