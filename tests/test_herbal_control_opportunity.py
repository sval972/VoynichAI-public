from tools.herbal_control_opportunity import gerard, manfredi


def test_figure_titles_resolve_duplicate_printed_chapter_numbers():
    result = gerard()
    assert (result["d_eleoselinon"]["description"], result["d_glycyrrhiza"]["description"]) == (56, 122)
    assert result["d_andrakhne"]["description"] == 30
    assert result["d_erebinthos"]["remedy"] == 0


def test_unordered_control_pairs_preserve_the_physical_page():
    pages = manfredi()
    complete = [p for p in pages.values() if p["complete"]]
    assert len(complete) == 9
    assert sum(len(p["cards"]) for p in complete) == 14
    assert len(pages[140]["plants"]) == 3 and len(pages[140]["cards"]) == 2
