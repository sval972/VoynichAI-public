from collections import Counter

from tools.gerard_paired_plate_intake import candidates


def test_chapter_pairs_have_distinct_page_anchors_and_complete_windows():
    rows = candidates()
    assert Counter(row["book"] for row in rows) == {"1": 8, "2": 72, "3": 33}
    assert len({row["printed"] for row in rows}) == len({row["leaf"] for row in rows}) == 113
    assert all(min(row["description"], row["remedy"]) >= 44 for row in rows)
    assert sum(row["page_confidence"] is None for row in rows) == 69
    sample = [rows[0], rows[len(rows) // 2], rows[-1]]
    assert [(row["printed"], row["leaf"]) for row in sample] == [(38, 85), (1006, 1049), (1558, 1601)]
