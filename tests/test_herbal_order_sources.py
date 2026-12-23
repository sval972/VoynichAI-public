from tools.herbal_order_sources import gerard_neighboring_descriptions, mainz, mainz_panels, manfredi
from tools.mainz_herbal_headings import page_inventory


def test_independent_source_slots_and_common_reading_mask():
    rows = mainz()
    assert rows[120] == dict(latin_heading="r",german_heading="s",prose_opening="r")
    assert {n for n,r in rows.items() if r["german_heading"]=="?"} == {9,40,86}
    panels = mainz_panels()
    assert [len(p) for p in panels]==[11]*6
    slots = [n for panel in panels for pair in panel for n in pair]
    assert len(slots)==len(set(slots))==132
    assert len(page_inventory())==150


def test_herbal_rubrics_use_the_singular_annotated_pair_on_each_leaf():
    pairs = manfredi()
    assert set(pairs)=={6,8,9,12,42,109,163}
    assert all(len(p)==2 for p in pairs.values())


def test_gerard_false_cases_are_consecutive_and_spread_across_books():
    windows = gerard_neighboring_descriptions()
    assert set(windows)=={("1",1),("1",97),("2",18),("2",513),("3",6),("3",132)}
    assert all(len(v)==11 for v in windows.values())
